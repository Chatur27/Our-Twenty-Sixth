# AXE 1.0.0-rc.3 — Full HD graphics

- New Full HD · 1080p option requests a true 1920×1080 or 1080×1920 drawing buffer for 16:9/9:16 viewports, independent of device pixel ratio. Other viewport ratios fit within those bounds, without distortion.
- Auto and adaptive detail retain lower moving resolutions. Full HD is deliberately not adaptive and may run slowly on lower-end GPUs.
- Finer surface ribs, smaller normal sampling distance, more ray-march iterations in sharp renders, updated silhouette coverage, pearlescent highlights and approximate glass transmission. These are procedural materials, not physically accurate glass or photorealistic production assets.
- Read the actual buffer dimensions on document.querySelector('#scene').dataset.resolution after rendering.
- Local checks: 20/20 unit tests; 8/8 native software OpenGL rendering checks (four scenes each at 1920×1080 and 1080×1920); 5/5 browser UI checks. Chromium could not initialise WebGL in the test environment. Actual device frame rate and GPU compatibility are unverified.
