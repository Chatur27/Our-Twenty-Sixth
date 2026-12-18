# P9-V11.1B — staged nacre shader and isolated reflection rig

Status: candidate implementation; strict technical and visual qualification pending. No P9 acceptance. P10 remains blocked.

## Predecessor decision

V11.1 run 50378183716: all four official Blender 4.3.2 OIDN jobs succeeded. Eight PNGs inspected and checked against individual recorded hashes. V10 control and nacre compared at 8.0 and 11.5 seconds landscape 960x540 and portrait 540x960, 128 samples. At 8 seconds both orientations show minor smoothing. At 11.5 seconds both orientations show smoother but overly white ceramic-like cap without convincing iridescence or distinct curved reflections. V11.1 is rejected for artistic quality, not a technical render failure. V10 remains the experimental control, not a qualified asset. The archive SHA-256 evidence:

| Artifact | GitHub id | SHA-256 |
|---|---|---|
| V10 landscape control | 17262228235 | bfbc71c2205bd54bcb9aa52f0ff18c31ceba441a4e3f57de99b99bfedcc32ce2 |
| V10 portrait control | 17262723201 | d926444df4b40c1055f4b00cbf3f048531a4cdc0b406407a25ec0d506313c7b2 |
| V11.1 landscape nacre | 17262503733 | c487135ce091e82a63c67e16524a78c698efef1a9be766d3cc03ae008f868735 |
| V11.1 portrait nacre | 17262772356 | 2c7339210ee5d07213e881aa407c1f154da577a15e87719300832ab0df4da7e6 |

## Controlled follow-up

Two nested variants: layered material only; identical layered material plus cap-only strip-light rig (not a separately altered overall lighting setup). This isolates material effect versus cap-local reflection lighting. Existing V10 rerendered controls are already verified; no duplicate control jobs. Pinned V10 script, canonical inputs, resolutions, samples, still times, render engine, denoiser and sampling seeds are maintained. The material is a nonmetallic dielectric with actual thin-film shader, lower diffuse body reflectance, coherent coat highlights, subtle art-directed angular tint and two restrained texture scales. The rig deliberately excludes the cap from existing linked direct receivers and adds three dedicated cap-only lamps; indirect reflection/transmission effects on surroundings are possible and must be visually checked. No changes to bottle geometry, shell, water, camera, motion, or protected source. No claim of physically calibrated pearl.

## Acceptance

Verify all eight new PNGs, logs, manifest and hashes. Compare material-only and cap-rig candidates with all four matched V10 controls and the rejected V11.1 candidate. Inspect native pixels and full composition. Require visible nacre-like luster, restrained variation, distinct and coherent curved highlights rather than blown white mass or grey stone, and no objectionable effect on collar/glass/label or scene in either orientation or time. Reject either candidate if these standards are not achieved. Do not prematurely integrate into P9 or change P10 gate. P8 physical testing remains separate. No merge, deployment, or film.

## Local execution evidence (prior to CI)

Both variants completed both still times in Blender 4.3.2 at 480×270, 12 samples, with the reviewed scans and HDR. The diagnostic build used no denoising and is not a visual qualification. The cap-only rig manifest recorded removal from seven linked original lights and three added cap-only receivers. Preliminary inspection shows stronger tonal modelling for the rig but no conclusion about nacre realism.
