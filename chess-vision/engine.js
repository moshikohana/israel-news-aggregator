// Thin UCI wrapper around the Stockfish WASM worker.
export class Engine {
  constructor() {
    this.worker = new Worker('vendor/stockfish.js');
    this.worker.onmessage = e => this.onLine(String(e.data));
    this.worker.onerror = e => this.failed?.(e.message || 'engine failed to load');
    this.queue = Promise.resolve();
    this.send('uci');
    this.send('isready');
  }
  send(cmd) { this.worker.postMessage(cmd); }
  onLine(line) {
    const score = line.match(/ score (cp|mate) (-?\d+)/);
    if (score) this.score = { type: score[1], value: Number(score[2]) };
    if (line.startsWith('bestmove')) this.done?.(line.split(' ')[1]);
  }
  // Searches run one at a time.
  best(fen, ms = 1200) {
    const run = () => new Promise((resolve, reject) => {
      this.score = null;
      this.done = uci => resolve({ uci, score: this.score });
      this.failed = msg => reject(new Error(msg));
      this.send('position fen ' + fen);
      this.send('go movetime ' + ms);
    });
    return (this.queue = this.queue.then(run, run));
  }
}
