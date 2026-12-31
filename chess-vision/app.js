import { Chess } from './vendor/chess.js';
import { Engine } from './engine.js';
import { homography, rectify, squareDiffs, inferMove, maxDiff, touchedSquares, squareName } from './vision.js';

const $ = id => document.getElementById(id);
const video = $('video'), view = $('view'), ctx = view.getContext('2d');
const work = document.createElement('canvas'), wctx = work.getContext('2d', { willReadFrequently: true });
const NAMES = { p: 'רגלי', n: 'פרש', b: 'רץ', r: 'צריח', q: 'מלכה', k: 'מלך' };
const GLYPH = { p: '♟', n: '♞', b: '♝', r: '♜', q: '♛', k: '♚' };
const CORNERS = ['a8', 'h8', 'h1', 'a1'];

const chess = new Chess();
const engine = new Engine();
let corners = [], project = null, calibrating = false;
let reference = null;            // rectified board as of the last confirmed move
let previous = null;             // previous sample, for motion detection
let candidate = null, hits = 0;
let hint = null, selected = null;

function log(msg) {
  const t = new Date().toTimeString().slice(0, 8);
  $('log').textContent += `[${t}] ${msg}\n`;
  $('log').scrollTop = $('log').scrollHeight;
}
const status = msg => { $('status').textContent = msg; };

// ---- video sources ----
async function useStream(getStream) {
  try {
    const stream = await getStream();
    stopSource();
    video.srcObject = stream;
    await started();
  } catch (e) {
    status('לא הצלחתי לפתוח את המקור: ' + e.message);
  }
}
function stopSource() {
  video.srcObject?.getTracks().forEach(t => t.stop());
  video.srcObject = null;
  video.removeAttribute('src');
}
async function started() {
  await video.play();
  $('calibrate').disabled = false;
  startCalibration();
}
$('cam').onclick = () => useStream(() => navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment', width: { ideal: 1280 } } }));
$('screen').onclick = () => useStream(() => navigator.mediaDevices.getDisplayMedia({ video: true }));
$('file').onchange = async e => {
  const f = e.target.files[0];
  if (!f) return;
  stopSource();
  video.src = URL.createObjectURL(f);
  try { await started(); } catch (err) { status('הדפדפן לא מנגן את הקובץ: ' + err.message); }
};

// ---- calibration ----
function startCalibration() {
  corners = []; project = null; reference = null; calibrating = true;
  status(`לחץ על הפינה החיצונית ליד ${CORNERS[0]} (הצד של השחור)`);
}
$('calibrate').onclick = startCalibration;
view.onclick = e => {
  if (!calibrating) return;
  const r = view.getBoundingClientRect();
  corners.push([(e.clientX - r.left) * view.width / r.width, (e.clientY - r.top) * view.height / r.height]);
  if (corners.length < 4) return status(`עכשיו הפינה ליד ${CORNERS[corners.length]}`);
  try {
    project = homography(corners);
  } catch {
    return startCalibration();
  }
  calibrating = false;
  previous = null;
  status('מחכה ללוח יציב…');
  log('board calibrated');
  advise();
};

// ---- game ----
function speak(text) {
  if (!$('voice').checked || !window.speechSynthesis) return;
  speechSynthesis.cancel();
  const u = new SpeechSynthesisUtterance(text);
  u.lang = 'he-IL';
  speechSynthesis.speak(u);
}

async function advise() {
  hint = null;
  drawMini();
  if (chess.isGameOver()) {
    status(chess.isCheckmate() ? 'מט! המשחק נגמר' : 'תיקו. המשחק נגמר');
    return log('game over');
  }
  if (chess.turn() !== $('side').value) return status('תור היריב, ממתין למהלך…');
  const fen = chess.fen();
  status('Stockfish חושב…');
  log('query stockfish with board position');
  try {
    const { uci, score } = await engine.best(fen);
    if (fen !== chess.fen()) return;                       // position moved on meanwhile
    hint = chess.moves({ verbose: true }).find(m => m.from + m.to + (m.promotion || '') === uci);
    if (!hint) return;
    const mate = score?.type === 'mate' && score.value > 0 ? ` · מט ב-${score.value}` : '';
    const text = `${NAMES[hint.piece]} מ-${hint.from} ל-${hint.to}`;
    status(`המהלך המומלץ: ${text}${mate}`);
    log(`best move: ${hint.san} (${hint.from}->${hint.to})`);
    speak(text);
    drawMini();
  } catch (e) {
    status('המנוע נכשל: ' + e.message);
  }
}

function play(move, source) {
  const done = chess.move({ from: move.from, to: move.to, promotion: move.promotion || 'q' });
  log(`${source}: ${done.san} (${done.from}->${done.to})`);
  candidate = null; hits = 0;
  advise();
}

$('undo').onclick = () => {
  if (!chess.undo()) return;
  log('move undone');
  reference = null;              // re-read the board once it matches the position again
  advise();
};
$('reset').onclick = () => { chess.reset(); reference = null; candidate = null; log('new game'); advise(); };
$('side').onchange = advise;

// ---- manual board ----
function drawMini() {
  const mini = $('mini');
  mini.replaceChildren();
  const flip = $('side').value === 'b';
  for (let i = 0; i < 64; i++) {
    const j = flip ? 63 - i : i, col = j % 8, row = j >> 3, square = squareName(col, row);
    const cell = document.createElement('div');
    cell.dataset.square = square;
    const piece = chess.get(square);
    if (piece) {
      cell.textContent = GLYPH[piece.type];
      cell.style.color = piece.color === 'w' ? '#fff' : '#000';
      cell.style.textShadow = piece.color === 'w' ? '0 0 2px #000, 0 0 2px #000' : 'none';
    }
    if ((col + row) % 2) cell.classList.add('dark');
    if (square === selected) cell.classList.add('sel');
    if (hint && (square === hint.from || square === hint.to)) cell.classList.add('hint');
    cell.onclick = () => {
      const move = selected && chess.moves({ square: selected, verbose: true }).find(m => m.to === square);
      if (move) { selected = null; reference = null; return play(move, 'manual move'); }
      selected = square;
      drawMini();
    };
    mini.append(cell);
  }
}

// ---- recognition loop ----
function sample() {
  if (!project || video.readyState < 2) return;
  wctx.drawImage(video, 0, 0, work.width, work.height);
  const board = rectify(wctx.getImageData(0, 0, work.width, work.height), project);
  const moving = !previous || maxDiff(squareDiffs(previous, board)) > $('threshold').value * 0.7;
  previous = board;
  if (moving) { candidate = null; hits = 0; return; }      // a hand is over the board
  if (!reference) { reference = board; return log('reference position captured'); }
  const move = inferMove(squareDiffs(reference, board), chess.moves({ verbose: true }), Number($('threshold').value));
  const key = move && move.from + move.to;
  hits = key && key === candidate ? hits + 1 : key ? 1 : 0;
  candidate = key;
  if (hits >= 2) {                                          // same move on two stable samples
    reference = board;
    play(move, 'move confirmed');
  }
}
setInterval(sample, 350);

// ---- overlay ----
function quad(u, v, w = 1, h = 1) {
  ctx.beginPath();
  [[u, v], [u + w, v], [u + w, v + h], [u, v + h]].forEach(([a, b], i) => ctx[i ? 'lineTo' : 'moveTo'](...project(a, b)));
  ctx.closePath();
}
function draw() {
  requestAnimationFrame(draw);
  if (video.readyState < 2 || !video.videoWidth) return;
  const w = Math.min(960, video.videoWidth), h = Math.round(w * video.videoHeight / video.videoWidth);
  if (view.width !== w || view.height !== h) {
    view.width = work.width = w; view.height = work.height = h;
  }
  ctx.drawImage(video, 0, 0, w, h);
  ctx.lineWidth = 3;
  if (calibrating) {
    ctx.fillStyle = '#ffd400';
    corners.forEach(([x, y]) => { ctx.beginPath(); ctx.arc(x, y, 6, 0, 7); ctx.fill(); });
  }
  if (!project) return;
  ctx.strokeStyle = '#00e5ff';
  quad(0, 0, 8, 8); ctx.stroke();
  if (hint) {
    ctx.strokeStyle = '#00e676';
    ctx.fillStyle = 'rgba(0,230,118,.4)';
    for (const s of touchedSquares(hint).slice(0, 2)) {
      quad(s.charCodeAt(0) - 97, 8 - Number(s[1])); ctx.fill(); ctx.stroke();
    }
    const [x, y] = project(hint.to.charCodeAt(0) - 96.5, 8.5 - Number(hint.to[1]));
    const label = `${hint.from} → ${hint.to}`;
    ctx.font = 'bold 18px monospace';
    ctx.fillStyle = '#000';
    ctx.fillRect(x + 10, y - 34, ctx.measureText(label).width + 12, 26);
    ctx.fillStyle = '#00e676';
    ctx.fillText(label, x + 16, y - 15);
  }
}

drawMini();
draw();
