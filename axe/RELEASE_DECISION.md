# AXE Release Decision — 2026-11-30

**Decision: HOLD RC4 and Full HD master production. Freeze runtime at 7018b7ae111e6df373de12c211b3bfdbd82acb09 (dev.39).** No release candidate assigned, no approval, no publication. This is an internal decision record, not a detached sign-off. Personal master remains b526ab079f8c8171d2c8e224ed5053d95e2f5fde.

## Verified evidence

| Evidence | Exact scope | Result |
|---|---|---|
| [46484442091](https://github.com/Chatur27/Our-Twenty-Sixth/actions/runs/46484442091) | Runtime 7018b7a | Complete automated regression, reproducible build, cross-engine functional QA passed |
| [46484442100](https://github.com/Chatur27/Our-Twenty-Sixth/actions/runs/46484442100) | Runtime 7018b7a, historical dev.27 actual films | Full playback passed both orientations; 1/136 (0.7353%) landscape, 0/136 portrait; p95 callbacks 17.2 and 16.8 ms |
| [46482259227](https://github.com/Chatur27/Our-Twenty-Sixth/actions/runs/46482259227) | Lighting correction 2ed85b4, actual 960x540 / 540x960 stills and one native 1920x1080 finale | Bright reflected patch substantially reduced; bottle enlarged and shell clear at finale; severe refractive distortion at 8.4s remains in this pre-optics render |
| [46483259270](https://github.com/Chatur27/Our-Twenty-Sixth/actions/runs/46483259270) | Optical correction 0219c9d, dense 8.2–8.7s samples | Running at review; no artifact, no visual conclusion |

Inspected all available lighting stills. Artifact 15407758364 archive SHA-256 e0f111917db599910b562bd314636dae73c886ae47f70ab575d3e26aeefa9c3d. Playback artifact 15407824723 archive SHA-256 318fcd23ae81ab4b5301bc1fc076442b7e6b1b8720440d610dfb713486526b24. Historical source commit 9f4edfeeb9e98d213278b8035a637e4a9be10361; the 12fps low-res playback test is not Full HD or physical-device certification. Repeatability is not established by one run. No independent reference comparison was possible because the original reference video was unavailable.

## Execution gates (not a new feature roadmap)

1. Inspect actual 0219c9d optical frames at all sampled times and both orientations; judge distortion, brightness jumps, shell concealment, coherent bottle geometry and material realism. If the crossing looks credible, render **one** dual-orientation draft from the frozen source and inspect full motion, including decoded continuity flags. Do not infer approval from stills or a green workflow.
2. Lock art only after actual motion and visual acceptance. Resolve only demonstrated critical defects. A full master run (279 frames per orientation, 24fps, native Full HD) is conditional on that review; do not dispatch while unresolved.
3. Audit and decode actual master films, bind independent art/motion/asset review to exact bytes and render commit, use existing staging gate and test-only playback before any commercial registration.
4. Complete device validation per DEVICE_VALIDATION.md with actual hardware and reviewed films; <=1% dropped frames after warm-up, live cadence targets as documented. Obtain reference video for direct comparison or obtain an explicit change of acceptance target from the owner; do not silently substitute the standard.
5. Assess RC4 with detached exact-candidate review manifest. Stable v1.0.0 only after every gate is satisfied.

No new engine feature, art change or motion run was initiated in this release-decision checkpoint. No intermediate preview delivered. The runtime source remains unchanged; this commit updates only decision documentation.

## Final Motion Qualification
Optical render 46483259270 completed, 23 stills verified and actually inspected through internal contact sheets from artifact 15409792607, review run 46489545065. Bottle reads clearly at 8.4s, but a bright elongated optical reflection around cap persists at 8.5–8.7s in both orientations. The 1920×1080 finale is cleanly framed with legible label, but materials and ocean remain stylized. Authorized one internal low-resolution diagnostic motion draft, not artistic acceptance, to evaluate the reflection in motion and measure continuity. Push trigger limited to exact explicit QA request file, uses draft default; Full HD remains manual and withheld. Motion review sheets generated internally, no public preview. Runtime and artistic source unchanged.

## Artistic Quality Lock review — 2026-12-01
See ARTISTIC_LOCK_DECISION.md. New isolated HDR diagnostic removes cap halo, reduces measured discontinuities, but latest software dropped-frame target missed and artistic materials remain below target. Hold Full HD and RC4; retain optical candidate separately. No runtime or artistic source modification.
