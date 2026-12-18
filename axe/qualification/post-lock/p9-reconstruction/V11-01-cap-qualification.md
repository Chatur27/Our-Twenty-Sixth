# P9-V11.1 — controlled pearl-cap shader qualification

Status: IMPLEMENTED CANDIDATE; strict rendering and visual review pending. P9 remains NO-GO, P10 blocked.

## Baseline and intent

V10 commit e9cebb2cb0b6119c06ec35069706cfe9be7ae0b0 produced four successful technical renders, but the cap appeared stone-like. This experiment changes only the cap material; it does not modify geometry, lighting, camera, shell, water, liquid, label, runtime, or canonical motion. The exact V10 shader and render pipeline remain available as the control.

The nacre candidate replaces inherited layered noise networks with a dielectric base, coherent coat highlights, low-amplitude microtexture and broad thin-film thickness variation. This is an artistic hypothesis, not proof of physical nacre or photographic realism.

## Evidence and gate

- Local Blender 4.3.2 diagnostic: 320×180, 4 samples, 8.0s, nacre variant, exact reviewed scan and HDR input hashes; render completed, manifest says film=false. Local diagnostic was not denoised and cannot pass the strict gate.
- CI: matched V10 control and nacre candidate, 960×540 and 540×960, 128 samples, 8.0s and 11.5s; identical canonical input, seed, pose, approved scan and HDR hashes, official Blender 4.3.2/OIDN.
- Verify all eight images, logs, manifests, exact input hashes and no-film flag. Inspect cap crops at native pixels and full composition. Compare against V10 for coherent curved reflections, restrained iridescence, non-stone surface, no highlight clipping or deterioration to adjacent glass/collar. Reject if not visibly better in both orientations and scenes. No final P9 pass until every still meets full visual qualification.
- Subsequent isolated tests: liquid meniscus, shell/hinge geometry, ocean microdetail/contact, underwater light, composition, followed by validated integration. Do not automatically accept any individual experiment.
- Protected runtime and Love Portal branch heads checked before initiating: axe-engine 3f43376b1ab2eb2f3f2a103cb431f6cc925fed3b; master b526ab079f8c8171d2c8e224ed5053d95e2f5fde. No merges, deployment, animation or production render.
