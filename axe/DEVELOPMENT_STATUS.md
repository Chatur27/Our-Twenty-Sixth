# AXE production reconstruction — 1.0.0-dev.4

**Internal development only. Stable release rejected; not approved for customer preview.**

## Reference evidence and independent reconstruction

Reviewed `20 Facebook(1)(1).mp4` with FFmpeg/libdav1d at five samples per second (59 sampled images, 11.733s video stream). The on-screen website is filmed at an angle and does not reveal its geometry or implementation. The observed sequence is closed shell, gradual opening, overhead product reveal, camera move toward water level, and an underwater product presentation with the shell above. The precise world-space movement is an independent design choice, not a measured physical trajectory. No original video pixels or brand assets are included in the code.

## Changes

- `core/choreography.js`: deterministic, coordinated lid/bottle/camera poses, stationary shell, delayed visibility, flat-to-upright reveal, forward clearance path before descent, separate water level. Canonical 11.6-second choreography sampled by normalized progress (works at other project durations).
- `renderers/webgl.js`: transforms use the shared poses; plane-aware water and underwater attenuation; broader ray bounds; reframed desktop/portrait compositions; less uniform caustic/wave detail. The existing renderer is still an SDF/ray-marched procedural renderer, not a production mesh/PBR pipeline.
- `tests/choreography.test.js`: concealment, deterministic replay, exit-before-descent and sample-based collision regression. Bottle bounds are conservative enclosing boxes sampled at each point, not a continuous swept-volume proof. At 581 time samples, the minimum measured visible-bottle clearance is approximately 0.05135 world units; closed-pose sampled clearance is about 0.00635. This is evidence for this geometry only.
- `render_test.py`: reads the same JS choreography as runtime; renders 10 moments in each orientation when invoked with AXE_FULL_HD=1 (AXE_PORTRAIT=1 for portrait).

## Verification

- 24/24 Node unit tests passed.
- Native Mesa/EGL software GLES2: shader compiled/linked; 20/20 scene render checks passed without GL errors, 1920x1080 and 1080x1920. Visual inspections included opening, overhead, water level and final underwater separation. Adjusted framing after visual inspection.
- Chromium UI scenarios: 5/5 passed using fallback (WebGL unavailable in this browser environment). This does not establish browser GPU correctness, mobile FPS or physical-device performance.

## Release gates not passed

- Professional mesh assets, physically based textures and genuine HDRI assets: unavailable/unimplemented. Current visuals remain visibly procedural. Blender executable absent; npm registry DNS lookup failed. Do not relabel as production-grade or claim these items are implemented.
- Physically accurate glass/ocean, production lighting and realistic shadows: not approved.
- Final premium interface, hardware WebGL performance, real-device compatibility and reference-level visual fidelity: not approved.
- Keep the version in development; no public preview is requested. Do not merge the branch into the existing live Love Portal.
