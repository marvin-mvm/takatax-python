// Photo preparation that runs in the user's browser before upload.
//
// For each photo: fix rotation, shrink to a sensible size, optionally boost
// contrast, re-encode as JPEG, and measure blur, darkness and glare so the app
// can ask for a retake before any upload or AI cost.
//
// No dependencies. The pixel math (everything above "Browser glue") is pure and
// unit-tested in Node; the rest needs a browser (createImageBitmap, canvas).
//
// Thresholds are starting points. Tune them on real Filipino receipts.

export const DEFAULTS = {
  maxEdge: 2000, // px on the long edge of the uploaded image
  quality: 0.85, // JPEG quality
  analysisWidth: 512, // px width of the grayscale copy used for checks
  contrast: true, // gentle 1%–99% brightness stretch
  minSharpness: 80, // below this, flag as blurry
  minBrightness: 70, // mean gray level 0–255; below this, flag as too dark
  maxGlare: 0.12, // share of near-white pixels; above this, flag as glare
};

// ---------------------------------------------------------------------------
// Pure pixel math
// ---------------------------------------------------------------------------

/** RGBA bytes -> grayscale bytes (ITU-R BT.601 luma). */
export function toGray(rgba, w, h) {
  const gray = new Uint8Array(w * h);
  for (let i = 0, p = 0; i < gray.length; i++, p += 4) {
    gray[i] = (rgba[p] * 299 + rgba[p + 1] * 587 + rgba[p + 2] * 114) / 1000;
  }
  return gray;
}

/** Variance of the Laplacian: high for sharp edges (text), low for blur. */
export function sharpness(gray, w, h) {
  let sum = 0, sumSq = 0, n = 0;
  for (let y = 1; y < h - 1; y++) {
    for (let x = 1; x < w - 1; x++) {
      const i = y * w + x;
      const lap = 4 * gray[i] - gray[i - 1] - gray[i + 1] - gray[i - w] - gray[i + w];
      sum += lap;
      sumSq += lap * lap;
      n++;
    }
  }
  if (n === 0) return 0;
  const mean = sum / n;
  return sumSq / n - mean * mean;
}

/** Mean gray level, 0 (black) to 255 (white). */
export function brightness(gray) {
  let sum = 0;
  for (let i = 0; i < gray.length; i++) sum += gray[i];
  return gray.length ? sum / gray.length : 0;
}

/** Share of pixels that are blown out (near pure white), 0–1. */
export function glareFraction(gray, cutoff = 250) {
  let n = 0;
  for (let i = 0; i < gray.length; i++) if (gray[i] >= cutoff) n++;
  return gray.length ? n / gray.length : 0;
}

/** Gray levels at the low and high percentiles (default 1% and 99%). */
export function contrastLevels(gray, lowPct = 0.01, highPct = 0.99) {
  const hist = new Uint32Array(256);
  for (let i = 0; i < gray.length; i++) hist[gray[i]]++;
  const lowCount = gray.length * lowPct;
  const highCount = gray.length * highPct;
  let acc = 0, lo = 0, hi = 255, foundLo = false;
  for (let v = 0; v < 256; v++) {
    acc += hist[v];
    if (!foundLo && acc > lowCount) { lo = v; foundLo = true; }
    if (acc >= highCount) { hi = v; break; }
  }
  return [lo, hi];
}

/**
 * Gentle contrast boost for dark text on light paper, in place: `hi` (the
 * paper) becomes white and everything darker is pulled down by at most
 * `maxGain`, so faded print darkens without turning backgrounds black.
 * Skipped when the range is already wide (nothing to gain) or too narrow
 * (a blank or uniform image would turn into noise).
 */
export function applyStretch(rgba, lo, hi, maxGain = 2.5) {
  const range = hi - lo;
  if (range >= 230 || range < 16) return false;
  const gain = Math.min(255 / range, maxGain);
  for (let p = 0; p < rgba.length; p += 4) {
    for (let c = 0; c < 3; c++) {
      const v = 255 - (hi - rgba[p + c]) * gain;
      rgba[p + c] = v < 0 ? 0 : v > 255 ? 255 : v;
    }
  }
  return true;
}

/** Turn measurements into the flags shown to the user. */
export function qualityFlags(m, opts = DEFAULTS) {
  const flags = [];
  if (m.sharpness < opts.minSharpness) flags.push("blurry");
  if (m.brightness < opts.minBrightness) flags.push("too_dark");
  if (m.glare > opts.maxGlare) flags.push("glare");
  return flags;
}

/** Scale (w, h) down so the long edge is at most maxEdge. Never scales up. */
export function fitWithin(w, h, maxEdge) {
  const s = Math.min(1, maxEdge / Math.max(w, h));
  return [Math.max(1, Math.round(w * s)), Math.max(1, Math.round(h * s))];
}

export const FLAG_TEXT = {
  blurry: "looks blurry",
  too_dark: "is too dark",
  glare: "has glare",
};

// ---------------------------------------------------------------------------
// Browser glue
// ---------------------------------------------------------------------------

function makeCanvas(w, h) {
  if (typeof OffscreenCanvas !== "undefined") return new OffscreenCanvas(w, h);
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  return c;
}

function encode(canvas, quality) {
  if (canvas.convertToBlob) return canvas.convertToBlob({ type: "image/jpeg", quality });
  return new Promise((resolve, reject) =>
    canvas.toBlob((b) => (b ? resolve(b) : reject(new Error("Could not encode image"))), "image/jpeg", quality),
  );
}

/**
 * Prepare one photo. Returns the upload-ready JPEG, its measurements and flags.
 * PDFs and non-images are passed through untouched with `skipped: true`.
 */
export async function preparePhoto(file, options = {}) {
  const opts = { ...DEFAULTS, ...options };
  if (!file.type.startsWith("image/")) {
    return { file, blob: file, skipped: true, flags: [], originalBytes: file.size, preparedBytes: file.size };
  }

  let bitmap;
  try {
    bitmap = await createImageBitmap(file, { imageOrientation: "from-image" });
  } catch {
    // e.g. HEIC on browsers that can't decode it
    return { file, blob: null, skipped: false, flags: ["unreadable"], originalBytes: file.size, preparedBytes: 0 };
  }

  // Measure on a small grayscale copy: fast, and enough for the checks.
  const [aw, ah] = fitWithin(bitmap.width, bitmap.height, opts.analysisWidth);
  const small = makeCanvas(aw, ah);
  const sctx = small.getContext("2d", { willReadFrequently: true });
  sctx.drawImage(bitmap, 0, 0, aw, ah);
  const gray = toGray(sctx.getImageData(0, 0, aw, ah).data, aw, ah);
  const measurements = {
    sharpness: sharpness(gray, aw, ah),
    brightness: brightness(gray),
    glare: glareFraction(gray),
  };

  // Build the upload image.
  const [w, h] = fitWithin(bitmap.width, bitmap.height, opts.maxEdge);
  const out = makeCanvas(w, h);
  const ctx = out.getContext("2d", { willReadFrequently: opts.contrast });
  ctx.drawImage(bitmap, 0, 0, w, h);
  bitmap.close?.();

  // Boost contrast only on usable photos; a flagged one may be retaken, and
  // boosting a blurry or glary photo can make it worse.
  const flags = qualityFlags(measurements, opts);
  let stretched = false;
  if (opts.contrast && flags.length === 0) {
    const [lo, hi] = contrastLevels(gray);
    const img = ctx.getImageData(0, 0, w, h);
    stretched = applyStretch(img.data, lo, hi);
    if (stretched) ctx.putImageData(img, 0, 0);
  }

  const blob = await encode(out, opts.quality);
  return {
    file,
    blob,
    skipped: false,
    width: w,
    height: h,
    stretched,
    measurements,
    flags,
    originalBytes: file.size,
    preparedBytes: blob.size,
  };
}

/**
 * Prepare photos one at a time so a phone stays responsive with 250 of them.
 * `onEach(result, index, total)` fires after each photo, e.g. to start its
 * upload right away and update a progress bar.
 */
export async function prepareAll(files, { onEach, ...options } = {}) {
  const list = Array.from(files);
  const results = [];
  for (let i = 0; i < list.length; i++) {
    const r = await preparePhoto(list[i], options);
    results.push(r);
    if (onEach) await onEach(r, i, list.length);
    await new Promise((resolve) => setTimeout(resolve, 0)); // let the page repaint
  }
  return results;
}
