import assert from 'node:assert/strict';
import { Chess } from '../vendor/chess.js';
import { homography, rectify, squareDiffs, inferMove, SIZE, CELL, squareName } from '../vision.js';

// Synthetic top-down board: each piece is a disc, lighter for white, darker for black.
export function render(chess, light = 0) {
  const b = new Float32Array(SIZE * SIZE * 3);
  for (let y = 0; y < SIZE; y++) for (let x = 0; x < SIZE; x++) {
    const col = Math.floor(x / CELL), row = Math.floor(y / CELL);
    let c = (col + row) % 2 ? [60, 100, 70] : [225, 225, 205];
    const piece = chess.get(squareName(col, row));
    if (piece && Math.hypot(x % CELL - CELL / 2, y % CELL - CELL / 2) < CELL * 0.35)
      c = piece.color === 'w' ? [250, 240, 170] : [20, 20, 20];
    b.set(c.map(v => v + light), (y * SIZE + x) * 3);
  }
  return b;
}

// A full game, including capture, castling, en passant and check, recognized move by move.
const game = ['e4', 'Nf6', 'e5', 'd5', 'exd6', 'exd6', 'Nf3', 'Be7', 'Bc4', 'O-O', 'O-O', 'Nc6', 'd4', 'Bg4', 'h3', 'Bxf3', 'Qxf3', 'Nxd4', 'Qxb7', 'Nxc2', 'Bxf7+', 'Kh8'];
const chess = new Chess();
let ref = render(chess);
for (const [i, san] of game.entries()) {
  const next = new Chess(chess.fen());
  next.move(san);
  const board = render(next, i % 2 ? 8 : -8);          // lighting flicker
  const found = inferMove(squareDiffs(ref, board), chess.moves({ verbose: true }));
  assert.equal(found?.san, san, `move ${i + 1}`);
  chess.move(san);
  ref = board;
}
assert.equal(inferMove(squareDiffs(ref, ref), chess.moves({ verbose: true })), null);

// Homography maps the board corners onto the given image points and rectify samples through it.
const pts = [[100, 50], [500, 80], [560, 420], [40, 390]];
const project = homography(pts);
[[0, 0], [8, 0], [8, 8], [0, 8]].forEach(([u, v], i) =>
  project(u, v).forEach((n, k) => assert.ok(Math.abs(n - pts[i][k]) < 1e-6)));
assert.equal(rectify({ data: new Uint8ClampedArray(640 * 480 * 4).fill(7), width: 640, height: 480 }, project)[0], 7);
console.log(`ok: ${game.length} moves recognized`);
