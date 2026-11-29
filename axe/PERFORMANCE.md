# AXE 1.0.0-rc.2 — performance and polish

Changes: object bounds skip irrelevant ray marching; four-sample normals; cheaper analytic water pattern; smoother bevels and edge coverage; coalesced rendering; adaptive render cap; GPU timer query when available; static higher-detail render; three quality presets; less DOM churn and no expensive backdrop filters. No new external dependencies. Original stylized geometry is not a photorealistic reference clone.

## Controlled native shader comparison
640 × 400, same four scene parameters, software EGL/OpenGL ES, four measured draws per scene after one warm-up; glFinish before stopping timer. No browser compositing included. Single local session; not a physical phone or GPU FPS benchmark.

| Scene | RC1 median ms | RC2 median ms |
|---|---:|---:|
| Closed shell | 44.95 | 21.42 |
| Reveal | 48.86 | 18.50 |
| Horizon | 48.04 | 19.56 |
| Underwater | 51.28 | 17.74 |

Mean of four scene medians: 48.28 → 19.31 ms (60.0% reduction). Browser Chromium UI passed five scenarios; WebGL context unavailable in that browser. Native shader compiled and rendered 4 desktop and 4 portrait frames without GL errors. Physical A52/WebGL browser testing and photorealism remain release blockers. Smooth is recommended for slower phones; Auto default is adaptive; High detail can cost performance.
