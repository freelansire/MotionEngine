# MotionEngine / Sam x portfolio studies

Three original AI-generated independent concepts, December 2026. Not client commissions, commercial credits or manually authored work by the portfolio owner. All frames are procedurally rendered, with no stock footage, external assets or audio. Python, Pillow and NumPy generate RGB frames; FFmpeg encodes H.264 MP4 (1280×720, 30 fps, yuv420p, faststart). FORM/02 uses an orthographic 3D mesh projection, diffuse shading and painter sorting, not a physically based renderer.

## Projects
- TYPE/01 — SHIFT / STUDIO: 15-second kinetic typography concept, animated graphic overlays, three chapters and a 4.2-second CTA end card.
- FORM/02 — LUMA / 01: 12-second procedural desk-light product spot with orbit, exploded assembly, callouts and CTA.
- MotionEngine — Signal in Motion: 12-second data-driven animation with seeded particles, chart reveal and live interpolated numeric readout. Data are synthetic; edit `config.json` to change title, values, accent and seed.

## Reproduce
Install Python 3.10+ and FFmpeg/FFprobe (available on PATH). Install dependencies:

```sh
python -m pip install -r requirements.txt
python render.py type --out TYPE_01.mp4
python render.py form --out FORM_02.mp4
python render.py data --out MotionEngine.mp4
python render.py type --defective --out TYPE_01_defective.mp4
python motion_audit.py TYPE_01.mp4 TYPE_01_defective.mp4 --out audit_report.json
python -m unittest test_motion.py
```

Fonts: Inter Display is used when installed at the default Linux path or a directory specified by `MOTION_FONT_DIR`; otherwise the script tries DejaVu Sans, then Arial. Install a compatible font yourself; no font files are distributed. Output dimensions are fixed at 1280×720. TYPE and FORM use fixed scene timings (15 and 12 seconds); data animation duration can be adjusted. Set `fps` in config for export. No sound is included by design.

## MotionAudit
Controlled defective TYPE/01 version deliberately places CTA outside the viewport and inserts a 0.5-second blank interruption. Audit uses renderer-generated text bounding boxes and end-card timeline, plus actual decoded video timestamps via FFprobe. It is not OCR or arbitrary-video visual QA. The 5% safe margins and 3-second minimum uninterrupted hold are project-specific QA criteria, not universal standards. It only audits marked critical CTA text, not all text or typography. Both videos decoded to 450 frames at 30 fps; defective: 111 clipped CTA frames, longest continuous hold 2.3 seconds; corrected: zero clipped CTA frames, 4.2 seconds continuous hold. See report. Review original renders and add your own documented changes before representing your work to employers.
