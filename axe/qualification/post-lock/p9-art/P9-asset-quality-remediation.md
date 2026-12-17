# P9 — asset quality remediation, owner feedback 2026-12-17

Status: ARTISTIC_ACCEPTANCE_BLOCKED. The owner reports the motion is closer to
the reference, but rejects the visual quality of the perfume bottle, ocean
background and seashell. The motion/timing and camera framing are to be retained.
P7 frozen runtime and the original archives remain protected. P10 stays gated.

## Controlled offline study

The original internal diagnostic films are 384x216 landscape / 216x384 portrait,
12fps. Enlargement alone cannot repair reflected rectangles, flat nacre,
synthetic wave repetition or weak atmospheric depth.

The original scene exporter, geometry, choreography, label mask and renderer
were retrieved from the qualification commit 6db5cfc63f9a72b9928b2e0150fef57a8b437385.
The source exporter generated 8 meshes and 140 canonical poses. All test
images are 768x432 landscape stills at 64 Cycles samples with identical camera
and timing. Blender 4.3.2 was available; the build lacks OpenImageDenoise, so these
tests have visible Monte Carlo noise. A Blender-provided studio.exr environment
was used for all control and candidate images. It differs from the original
film's HDR input; comparisons between the newly rendered stills are controlled,
and the original movie frames are contextual only.

- Control: exact frozen renderer, hdr-art-dry-bowl variant.
- V1: original offline label attachment correction, sharper glass, graded nacre
  roughness and growth bands, finer ocean grid and ripple normal, rebalanced keys.
- V2: reduced artificial ridge contrast, warmer nacre, cloud and horizon detail,
  refined wave roughness. Compared at 8.0 s.
- V3: V2 plus finale-only studio receiver isolation (exclude liquid), moderate
  source handover and independent glass-edge, pearl and label lights. Compared
  at 11.5 s. Must verify continuity through the lighting handover before any film.

The patches are independent alternatives against the hash-verified frozen
renderer. Apply only to an isolated renderer copy, for example:

    cp axe/scripts/render-cinematic.py /tmp/render-cinematic.py
    patch /tmp/render-cinematic.py axe/qualification/post-lock/p9-art/p9-material-v3.patch

Export the unchanged scene with node axe/scripts/export-cinematic.js
and render using Blender, a verified environment image, the same brand,
fps, dimensions, sample count and shot times as the manifest. Never apply these
patches to the P7 locked renderer in place.

## Remaining production-quality criteria

1. Bottle: convincing transparent thick-walled glass, controlled rim reflections,
   physically credible liquid and meniscus, realistic pearl-cap luster and a
   sharp label without bright rectangular blocks.
2. Shell: realistic scallop silhouette, irregular ribs and growth layers,
   pearlescent inner nacre, differentiated exterior, subtle imperfections,
   material scale and lighting that avoid a flat plastic appearance.
3. Ocean: believable wave spectrum and capillary ripples, horizon/sky depth,
   natural displaced reflections and underwater volumetric lighting.
4. Visual review: inspect stills at display resolution for both orientations.
   Require a fully reviewed sequence with no blocking material/optical defects,
   motion continuity and exact owner-reviewed hashes before P9 is accepted.
5. Full HD production only after P8 (physical testing) and P9 have both passed.

The experimental stills do not demonstrate final cinematic realism.

## Findings from the study

V2 produces more legible growth ridges, finer water texture and some cloud
depth, but the horizon and scallop still look procedural and render noise is
obvious. V3 attenuates the bright rectangular hero reflection, but does not
eliminate it; the cap and glass still need further modelling/shading work.
No winner or approval is recorded. The comparison JPEG contains the controlled
same-resolution images and the manifest records the individual PNG hashes.
A denoising-capable renderer and materially stronger asset refinement remain
required before cinematic acceptance.
