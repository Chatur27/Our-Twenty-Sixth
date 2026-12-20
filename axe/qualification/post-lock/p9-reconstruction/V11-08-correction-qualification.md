# P9-V11.8 correction studies — 2026-12-20
Disposition: experimental stills only; P9 visual lock and P10 remain blocked.
Baseline P9-V11.7 commit 4685b93c744c3218710932af4aa9fff475a26dfe;
review commit 0d3619ace2f0a7a381d171d0b45a65312fb12082, run 50513508245.
The integrated wrapper is pinned; all upstream source pins and the workflow
runtime/asset/scene SHA gates remain exactly as before.

## Controlled variants
- label-ray-diagnostic: disable glossy/transmission visibility of the printed
  label only, to test the dark rectangle's origin. NOT eligible for acceptance.
- optical-correction: neutral low-reflectance adhesive backing, reduced
  meniscus curvature, moderately greater warmer absorption; unchanged fill,
  outer glass and printed face. No ray-dependent visibility trick.
- integrated-correction: same optics plus bounded near-hinge taper on both
  scanned valves (no face deletion), ivory pearl body and softer coating,
  additional underwater volumetric illumination. Same ocean and hero framing.
- integrated-midfill: integrated corrections plus intermediate fill .295
  (versus .245) and .055 dry inner-wall roughness to reduce the broad headspace
  band. Coupled cavity/meniscus/volume geometry preserved; no duplicate walls.
  This alternative changes two related optical parameters and does not isolate
  their individual effects.

## Initial local evidence
Local Blender 4.3.2, non-denoised diagnostic previews. The 16-sample portrait
8.0s integrated-correction shows no obvious residual side ear fragments at
270x480, but noise and resolution prevent definitive visual acceptance. The
16-sample portrait 11.5s label-ray-diagnostic retains the broad dark rectangular
band: the label visibility intervention alone is insufficient, not a proof of
the ultimate optical cause. Final high-quality render comparison is required.

## Gates
8 strict matrix jobs, each with 8.0/11.5s stills at 128 samples at 960x540
or 540x960, official Blender 4.3.2 OIDN, verified scan/HDR and canonical scene.
Inspect the actual PNGs against V11.7 at matching orientation/time, select only
eligible physical candidate(s), reject any regression. Do not claim solved
photon caustics, matched biological shell pair, dynamic fluid simulation or
continuous-camera qualification. P8 physical device qualification partial.
No production film/FHD/merge/deploy. Frozen AXE runtime and Love Portal untouched.
3bb052e473ac194fe852a42782c8aa2cef973f140e3676592be3b008a4712f56  p9-v11/probe-v118-integrated-correction-portrait/shot_08.0.png
39f976b58d55469cb7bf66c98f5c65fcce71fbfb756e8cdb368ea541ec818944  p9-v11/probe-v118-label-ray-diagnostic-portrait/shot_11.5.png
