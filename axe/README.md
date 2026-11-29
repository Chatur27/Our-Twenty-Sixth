# RC2 update — performance and visual polish

See [PERFORMANCE.md](PERFORMANCE.md) for the controlled native benchmark, rendering changes and release limitations. RC2 adds Auto/Smooth/High detail modes and four renderer regression tests. The historical RC1 notes are preserved below.

# AUREX Experience Engine (AXE) — 1.0.0-rc.1

Dependency-free cinematic WebGL release candidate, independently implemented with original procedural geometry and branding. Not a stable commercial release or exact NACRE copy. The reference video informed scene sequence, not source code. No customer information, original video, or third-party artwork is included in AXE.

## Run

Open `index.html` in a browser with WebGL enabled (self-contained build). Scroll, scrub, play, restart, or switch between Ocean and Ember. The demo includes a conceptual product save toggle, not a shop or transaction system.

For development with Node.js 20+: `npm test`, `npm run build`, `npm start` (http://127.0.0.1:4173). No installation or external CDN needed. `index.html` is generated; edit the source files instead.

- `core/timeline.js`: validates project definitions; deterministic interpolation.
- `core/engine.js`: clock, lifecycle, seek, chapters, replay, cancellation, renderer contract.
- `core/audio.js`: optional audio adapter from the foundation (not connected to demo).
- `renderers/webgl.js`: native WebGL ray-marched signed-distance geometry, shader lighting, procedural ocean/caustics and underwater scene. Shell and perfume geometry belong here; other project types will need their own scene adapter.
- `projects/`: two configuration examples, with theme, narrative, product and timeline tracks.
- `main.js`, `template.html`, `style.css`: browser integration, responsive interface, scroll, controls and fallback.
- `scripts/build-preview.js`: creates the portable single-file preview.
- `tests/`: unit suite and browser smoke tests, plus local test records. `render_test.py`: independent EGL/GLES shader test (Linux with Mesa EGL, Pillow).

## Test status and limitations

14/14 unit tests; 5/5 Chromium UI scenarios, with WebGL unavailable inside the test browser. Native EGL/GLES compiled both shaders and rendered 4 desktop and 4 portrait frames with zero GL errors. These tests do not establish frame rate, WebGL compatibility, mobile thermal behavior, shader precision across drivers, or visual parity with the video. Set `AXE_REQUIRE_WEBGL=1` when running `python tests/browser_smoke.py` on a WebGL-capable machine to fail if the renderer cannot initialize. The independent shader render is not a browser screenshot. Procedural water and glass are stylized approximations; true transmission/refraction, high-quality authored models, shadows, fish, continuous reflections, and real-device optimization are outstanding. A new renderer will be needed for fundamentally different objects; project configurations currently reuse the same shell/perfume geometry. The static fallback is explicitly labeled unavailable rather than disguised as 3D.

Release gate: WebGL browser success, physical Android and iOS checks, measured frame times, pixel-level visual comparison and regression tests, original/licensed assets, accessibility audit, and user approval. No stable 1.0.0 certification yet. No changes to the existing Love Portal are required.
