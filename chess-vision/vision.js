// Pure image logic: board homography, per-square change detection, move inference.
export const CELL = 24;                 // pixels per square in the rectified board
export const SIZE = CELL * 8;
const FILES = 'abcdefgh';

// Homography mapping board coords (u,v in 0..8; u = file from a, v = rank from 8) to image pixels.
// corners: image points of the board's outer corners in the order a8, h8, h1, a1.
export function homography(corners) {
  const src = [[0, 0], [8, 0], [8, 8], [0, 8]];
  const m = [];
  src.forEach(([u, v], i) => {
    const [x, y] = corners[i];
    m.push([u, v, 1, 0, 0, 0, -u * x, -v * x, x]);
    m.push([0, 0, 0, u, v, 1, -u * y, -v * y, y]);
  });
  for (let c = 0; c < 8; c++) {
    let p = c;
    for (let r = c + 1; r < 8; r++) if (Math.abs(m[r][c]) > Math.abs(m[p][c])) p = r;
    [m[c], m[p]] = [m[p], m[c]];
    if (Math.abs(m[c][c]) < 1e-9) throw new Error('degenerate corners');
    for (let r = 0; r < 8; r++) {
      if (r === c) continue;
      const f = m[r][c] / m[c][c];
      for (let k = c; k < 9; k++) m[r][k] -= f * m[c][k];
    }
  }
  const h = m.map((row, i) => row[8] / row[i]);
  return (u, v) => {
    const w = h[6] * u + h[7] * v + 1;
    return [(h[0] * u + h[1] * v + h[2]) / w, (h[3] * u + h[4] * v + h[5]) / w];
  };
}

// Warp an RGBA frame into a top-down SIZE×SIZE RGB board (a8 at top-left).
export function rectify(frame, project) {
  const out = new Float32Array(SIZE * SIZE * 3);
  const { data, width, height } = frame;
  for (let y = 0; y < SIZE; y++) {
    for (let x = 0; x < SIZE; x++) {
      const [ix, iy] = project((x + 0.5) / CELL, (y + 0.5) / CELL);
      const px = Math.min(width - 1, Math.max(0, Math.round(ix)));
      const py = Math.min(height - 1, Math.max(0, Math.round(iy)));
      const s = (py * width + px) * 4, d = (y * SIZE + x) * 3;
      out[d] = data[s]; out[d + 1] = data[s + 1]; out[d + 2] = data[s + 2];
    }
  }
  return out;
}

export const squareName = (col, row) => FILES[col] + (8 - row);

// Change score per square: mean absolute difference of the central area,
// after removing the board-wide brightness shift (median over squares).
export function squareDiffs(a, b) {
  const margin = Math.round(CELL * 0.2);
  const stats = [];
  for (let row = 0; row < 8; row++) {
    for (let col = 0; col < 8; col++) {
      const delta = [];
      for (let y = row * CELL + margin; y < (row + 1) * CELL - margin; y++) {
        for (let x = col * CELL + margin; x < (col + 1) * CELL - margin; x++) {
          const i = (y * SIZE + x) * 3;
          delta.push([b[i] - a[i], b[i + 1] - a[i + 1], b[i + 2] - a[i + 2]]);
        }
      }
      const mean = [0, 1, 2].map(c => delta.reduce((s, p) => s + p[c], 0) / delta.length);
      stats.push({ square: squareName(col, row), delta, mean });
    }
  }
  const shift = [0, 1, 2].map(c => stats.map(s => s.mean[c]).sort((x, y) => x - y)[32]);
  const diffs = {};
  for (const { square, delta } of stats) {
    let sum = 0;
    for (const p of delta) for (let c = 0; c < 3; c++) sum += Math.abs(p[c] - shift[c]);
    diffs[square] = sum / (delta.length * 3);
  }
  return diffs;
}

export function touchedSquares(move) {
  const squares = [move.from, move.to];
  const rank = move.from[1];
  if (move.flags.includes('k')) squares.push('h' + rank, 'f' + rank);
  if (move.flags.includes('q')) squares.push('a' + rank, 'd' + rank);
  if (move.flags.includes('e')) squares.push(move.to[0] + move.from[1]);
  return squares;
}

// Pick the legal move that best explains the changed squares, or null.
export function inferMove(diffs, legalMoves, threshold = 9) {
  let best = null;
  for (const move of legalMoves) {
    if (move.promotion && move.promotion !== 'q') continue;
    const squares = touchedSquares(move);
    const weakest = Math.min(...squares.map(s => diffs[s]));
    if (weakest < threshold) continue;
    const total = squares.reduce((s, q) => s + diffs[q], 0);
    const others = Object.keys(diffs).filter(s => !squares.includes(s)).map(s => diffs[s]).sort((a, b) => b - a);
    // Squares the move does not explain count against it (a tall piece may spill into one or two).
    const unexplained = others.reduce((s, d) => s + Math.max(0, d - threshold), 0);
    const score = total - unexplained * 1.5;
    if (score > threshold && (!best || score > best.score)) best = { move, score };
  }
  return best?.move ?? null;
}

export const maxDiff = diffs => Math.max(...Object.values(diffs));
