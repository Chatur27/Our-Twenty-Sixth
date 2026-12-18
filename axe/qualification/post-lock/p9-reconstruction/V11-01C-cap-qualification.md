# P9-V11.1C — bounded cap-only underwater lighting calibration

Status: candidate pending qualification. Stop repeated cap-only experiments after this bounded correction; unresolved artistic issues remain in P9 final gate. No approved cap candidate yet.

V11.1B run 50380680450 completed all 4 strict jobs; 8 PNG hashes and manifest inputs/denoiser verified. At 8.0s material-only added subtle sheen; cap-only rig improved distinct highlights. At 11.5s the material-only cap remained broadly white and the rig cap became dark grey, though reflection modelling improved. Same in both orientations. V11.1B layered-rig retained only as the preferred experimental starting point, not approved. All four archive SHA-256 values:
- layered landscape 17265205329: a5d7b50b6b5fa06d50e749987271f6641c372716d23e92982442d31a7cbc5ea3
- layered portrait 17264991995: ffd5e8bbeb2d1a95a39135af21cea0da2ec24bb34cdf2482667981378959d195
- rig landscape 17262879451: c06bcb2a9ddc5704d2a8c096fb94083c3ae28f9367785bc55c5a85aacb668ee1
- rig portrait 17264782184: dab118e86f56aff49a3f468ee586aaa1d6a119d5834015ae6826261e309fb2f1

This candidate retains the exact B shader and cap-only receiver rig. Underwater ramp 9.15–10.3s: broad warm cap fill 7→35W and size .78×.53→1.15×.85; warm strip 28→33.6W; cool rim 18→12.96W and more neutral color. Surface time 8.0s is unchanged. No geometry, runtime, general lighting, camera or other asset change authorized; cap reflections may indirectly affect glass and collar and must be inspected.

Compare four strict stills with B layered-rig at the same settings. Require 8.0s surface parity (no intended change), 11.5s improved ivory tone/luster without clipping or regression. Record acceptance or residual issues; proceed to liquid optical experiments independently. No merge/deployment/film.

Local smoke: Blender 4.3.2, 480×270, 12 samples, both still times completed; no denoising, technical diagnostic only. Strict workflow pending.
