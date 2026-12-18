# P9-V11.5 — Underwater volumetric lighting
Status: candidate only.
Tighten existing underwater shaft, raise directional volume scattering modestly, introduce two physical submerged spot lights targeting background volume/floor only. Ramp after camera crossing; no composited overlays. No claim of physically solved photon caustics; this specifically tests shafts/volumetric depth first. Compare V10 at two times and both orientations; require readable depth, non-artificial beams, legible product, no disruptive glare, surface-scene parity. Reject if light fails to interact with medium or environment appears synthetic. No film or runtime change.

Local smoke: both shot times rendered successfully in Blender 4.3.2, 320x180, 4 samples, no denoising. Technical diagnostic only; strict jobs pending.
