// Run with: node --test web/
import assert from "node:assert/strict";
import { test } from "node:test";

import {
  DEFAULTS,
  applyStretch,
  brightness,
  contrastLevels,
  fitWithin,
  glareFraction,
  qualityFlags,
  sharpness,
  toGray,
} from "./photo-prep.js";

const W = 200, H = 200;

function image(fn) {
  const g = new Uint8Array(W * H);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) g[y * W + x] = fn(x, y);
  return g;
}

// Dark "text strokes" on paper: sharp 2px lines every 8px.
const sharpText = image((x, y) => (y % 8 < 2 && x % 40 < 30 ? 30 : 220));

function boxBlur(src, r) {
  const out = new Uint8Array(src.length);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    let s = 0, n = 0;
    for (let dy = -r; dy <= r; dy++) for (let dx = -r; dx <= r; dx++) {
      const yy = y + dy, xx = x + dx;
      if (yy >= 0 && yy < H && xx >= 0 && xx < W) { s += src[yy * W + xx]; n++; }
    }
    out[y * W + x] = s / n;
  }
  return out;
}

test("toGray uses luma weights", () => {
  const rgba = new Uint8Array([255, 0, 0, 255, 0, 255, 0, 255, 0, 0, 255, 255, 255, 255, 255, 255]);
  assert.deepEqual(Array.from(toGray(rgba, 4, 1)), [76, 149, 29, 255]);
});

test("sharp text scores far higher than the same text blurred", () => {
  const sharp = sharpness(sharpText, W, H);
  const blurred = sharpness(boxBlur(sharpText, 8), W, H); // heavy blur: text unreadable
  assert.ok(sharp > DEFAULTS.minSharpness, `sharp=${sharp}`);
  assert.ok(blurred < DEFAULTS.minSharpness, `blurred=${blurred}`);
  assert.ok(sharp > blurred * 10);
});

test("uniform image has zero sharpness", () => {
  assert.equal(sharpness(image(() => 128), W, H), 0);
});

test("brightness and glare", () => {
  assert.equal(brightness(image(() => 40)), 40);
  assert.equal(glareFraction(image(() => 200)), 0);
  const glare = glareFraction(image((x) => (x < 50 ? 255 : 200)));
  assert.equal(glare, 0.25);
});

test("quality flags", () => {
  assert.deepEqual(qualityFlags({ sharpness: 500, brightness: 180, glare: 0.01 }), []);
  assert.deepEqual(qualityFlags({ sharpness: 10, brightness: 40, glare: 0.3 }), ["blurry", "too_dark", "glare"]);
});

test("contrast stretch widens a faded receipt and leaves good images alone", () => {
  // Faded thermal print: gray text (150) on light gray paper (210).
  const faded = image((x, y) => (y % 8 < 2 ? 150 : 210));
  const [lo, hi] = contrastLevels(faded);
  assert.deepEqual([lo, hi], [150, 210]);
  const rgba = new Uint8Array([150, 150, 150, 255, 210, 210, 210, 255, 180, 180, 180, 255]);
  assert.equal(applyStretch(rgba, lo, hi), true);
  // Paper (210) becomes white; text (150) darkens by at most 2.5x the gap.
  assert.deepEqual(Array.from(rgba), [105, 105, 105, 255, 255, 255, 255, 255, 180, 180, 180, 255]);

  // A mostly-paper photo (dark table edge 214, paper 255) only greys the edge.
  const edge = new Uint8Array([214, 214, 214, 255]);
  applyStretch(edge, 214, 255);
  assert.ok(edge[0] > 140, `edge went to ${edge[0]}`);

  // Already full range: untouched. Uniform: untouched.
  assert.equal(applyStretch(new Uint8Array(4), 0, 255), false);
  assert.equal(applyStretch(new Uint8Array(4), 128, 130), false);
});

test("fitWithin shrinks the long edge and never enlarges", () => {
  assert.deepEqual(fitWithin(4000, 3000, 2000), [2000, 1500]);
  assert.deepEqual(fitWithin(3000, 4000, 2000), [1500, 2000]);
  assert.deepEqual(fitWithin(800, 600, 2000), [800, 600]);
});
