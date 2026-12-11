# agent-editor

A parallel multi-agent video editor. You give it a **voice-over** (and optionally the exact **script** and a **style**).
It returns a finished, rendered video. Built on [Hyperframes](https://hyperframes.heygen.com) (HTML + GSAP → MP4).

```
voice-over ──► transcript ──► scene plan ──► N agents in parallel ──► assemble ──► render
  (audio)      (timed text)   (1 scene = 1     (1 agent = 1 scene,       (one index.html,   (MP4)
                               unit of work)    no shared files)          sfx + mix)
```

## Why it is fast (what the reference video shows)

The reference reel ("20 agentes do Claude") is an editor where the whole project is **code + a timeline data model**
(scenes · characters · text · pieces · effects · mix), so agents can edit it the way developers edit a repo:

| In the reel | Here |
|---|---|
| one voice-over drives the whole cut | `transcribe.py` / `script.py` give word-level timing |
| the timeline is split into scenes | `plan.py` cuts at pauses and sentence ends (1–4 s each) |
| 20 coloured cursors editing at once | `workers.py`: a process pool, **one agent per scene**, nobody touches shared files |
| a shared "design system" panel (colours, font, easings) | `styles/*.json` — every agent reads the same tokens, so scenes always match |
| per-scene TSX/code | per-scene template functions (`ae/templates/`), or an LLM that fills the template slots |
| sound track lane | `sfx.py` synthesises pops/whooshes/booms and ducks them under the voice |
| live preview | `npx hyperframes preview` |

Speed comes from **parallelism + a closed set of templates + a shared style**, not from clever prompting.
Quality comes from **timing every element to the actual words** and from automatic checks (`hyperframes check`).

## Run

Requirements: Python 3.10+, `ffmpeg`, Node 22+, `numpy`. For transcription: `pip install faster-whisper`
(or sherpa-onnx whisper, see below). For LLM planning: the `claude` CLI on your PATH (optional).

```bash
python3 ae.py run my_voiceover.mp3 --dir work --render                # transcribe + plan + build + render
python3 ae.py run vo.wav --script script.txt --dir work --render      # you already have the text: perfect spelling, audio only for timing
python3 ae.py run vo.wav --aspect 16:9 --style styles/pop.json        # other formats / styles
python3 ae.py run vo.wav --planner claude --workers 20                # let Claude pick the template per scene (20 in parallel)
```

Outputs: `work/transcript.json`, `work/plan.json` (edit it by hand and re-run to re-cut), `work/project/` (a normal Hyperframes
project: `npx hyperframes preview`, tweak, `render`).

Hebrew/Arabic: scenes are set `dir="rtl"` automatically; Heebo covers Hebrew + Latin.

## Templates

`hit` (1–3 giant words) · `kinetic` (word-synced sentence + marker on the key word) · `stat` (count-up number) ·
`bubble` (chat bubbles for dialogue) · `question` (text + bouncing ?) · `list` (checklist reveal).
Add a file in `ae/templates/`, register it in `ae/templates/__init__.py`, and the planner can use it.

## Honest limits (v1)

* This edits a **code-based timeline** (Hyperframes). It does not remote-control Premiere / DaVinci / CapCut GUIs — that is
  possible with computer-use but 10–100× slower and far less reliable. For those editors the realistic route is generating
  an EDL/XML/FCPXML and importing it (not implemented here).
* The default planner is rule-based; `--planner claude` is wired to the `claude -p` CLI but has only been tested with a stub here.
* Word times in `sherpa` mode are interpolated inside each phrase; with `faster-whisper` they are real word timestamps.
* No stock footage / 3D characters are bundled: scenes are typography + stickers. Drop your own PNG/MP4 assets into a template to extend.
