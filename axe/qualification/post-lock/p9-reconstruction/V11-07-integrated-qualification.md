# P9-V11.7 integrated candidate — 2026-12-19

Disposition: PREPARED, not photorealism-qualified. Still-only; neither merge,
deployment nor P10/FHD production authorised by this record.

## Evidence reviewed
All 16 successful archives retrieved; CRC, path safety, 32 PNG hashes,
128 samples, orientation, 8.0/11.5s, official Blender 4.3.2 OIDN, pinned scanned
assets and HDR verified. The earlier failed 307-byte underwater portrait
artifact was excluded; its successful retry is included.
Actual 32 images compared against the four V10 controls in matched full-frame
and product-detail contact sheets. Review evidence JSON preserves hashes and
individual controlled-comparison manifests.

| Study | Landscape and portrait at 8.0s | Landscape and portrait at 11.5s | Decision |
|---|---|---|---|
| V11.1C | More coherent glossy highlights than V10 | Curved reflection strips, but grey ceramic-like appearance | Provisional cap selection |
| V11.2 lower-fill | Clear horizontal boundary above label | Visible headspace; broad dark rectangular reflection remains | Provisional lower fill, .32 absorption |
| V11.2 absorption | Near-indistinguishable against lower-fill | Additional density does not materially improve liquid colour | Reject stronger .90 setting |
| V11.3 ablation | Right shell fragment visibly persists | No relevant visible difference | Reject alone |
| V11.3 taper | Right protrusion substantially reduced; not fully eliminated, left dark fragment persists | No relevant difference | Select taper and ablation |
| V11.4 | Water microtexture and sunset reflection substantially more plausible in both orientations | No meaningful visible regression | Select |
| V11.5 | No meaningful visible regression | Subtly lighter atmospheric gradient; no clearly distinct shafts or validated caustics | Select provisionally |
| V11.6 | Stronger hero scale with complete shell inside actual frame | More readable product/label with safe margins | Select offline alternate camera only |

## Integration
Pinned V10 and exact selected study sources; composition applies to the offline
still camera only, canonical runtime camera remains unchanged. Cap C calibration
retained without its old per-pose manifest overwrite. All six component manifests
retained separately. No stronger absorption, no independent liquid disk. Shell
scans remain two separate specimens and not a biologically matched pair.

## Local diagnostics
Blender 4.3.2 local build, 4 samples, no denoising, 320x180 and 180x320 at both times.
All four completed; image decoding, dimensions, six integrated component records,
and camera safe-aperture assertions passed. These noisy previews are integration
smoke tests, not artistic evidence.

- landscape/shot_08.0.png: `397a792b6d31d7ef0a2b01f4cddc7c73989022c5ee91708074682009ef09694b`
- landscape/shot_11.5.png: `ae9a271e84826432d74bb8701d50f1ff0fb947fc91de479711ccfb920d39ab2d`
- portrait/shot_08.0.png: `cde9085da090cd29513b0b31b9b4725cc11874c7f98f6ad2f504bb49b92b79e7`
- portrait/shot_11.5.png: `9375c9a1ca7cf92445516f2a7d7742f5497006320b6c1937b93315a93e38289a`

## Pending qualification
Run official pinned OIDN Blender at 128 samples, 960x540 and 540x960; inspect all four new stills against V10 and individual winners. Check cap lustre, optical headspace and label, shell continuity, water texture, underwater volumetric realism, framing and interaction regressions. Camera continuity across the full timeline is untested. P8 real Chrome/Android device gates remain open. P9 visual gate and P10 production remain blocked.
