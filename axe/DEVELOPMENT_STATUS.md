# AXE production reconstruction — 1.0.0-dev.5

**Internal development only. Do not release or merge into the Love Portal.**

## Asset and renderer milestone

- Replaced the default SDF object rendering path with indexed mesh rasterization and depth-buffer occlusion. The background is still the procedural environment shader; the old SDF implementation is retained for regression testing, not rendered in the normal path.
- Six independent original assets: high-density scallop shell (reused for lid), hinge, rounded perfume body, neck, cap and label. The mesh geometry is generated from source, independent of timeline and product content. The lid and bottle use the dev.4 choreography with unchanged concealment and clearance timing.
- `npm run export:assets` generates glTF 2.0 plus binary buffer for external editing. Export independently loaded using trimesh (six geometries). The glTF contains basic metallic-roughness material factors; it does not contain the runtime label textures, the analytic lighting or animation. No claim of arbitrary glTF runtime import support.
- Runtime shading uses GGX microfacet distribution, Smith masking, Schlick Fresnel, analytic studio key/fill/reflection lighting, approximate glass transmission, underwater path attenuation, and separate high-resolution original typography masks for the two demonstration brands. These are not photographed HDRI maps, texture-authored PBR assets, physically traced refraction, or production-grade ocean simulation.
- WebGL resources cached/released; the renderer requests depth and multisample antialiasing, actual context capabilities remain device-dependent. Adaptive resolution and existing timeline retained. No measured hardware FPS claim.

## Verification

- Node: 31/31 tests. Includes indexed geometry and unit normals, closed shell topology, 581 sampled animation times, sampled mesh vertex distance against the shell clearance approximation, separate hinge-volume regression, label mask validation, renderer concealment/draw order and resource cleanup. The samples are not a continuous collision proof or a substitute for visual review.
- Native software GLES2: 20/20 Full HD render checks (10 moments in each orientation) without GL errors. Inspected the opening, overhead, horizon and underwater shots. These checks use the runtime shaders, meshes, label data and choreography with a native test driver. They do not exercise the browser GPU driver or physical phone.
- Chromium UI: 5/5 smoke scenarios passed in fallback mode; WebGL unavailable in local Chromium even with software-rendering flags.
- glTF export: six named meshes opened in independent loader. Generated files are not checked in; regenerate with the export script.

## Still rejected for production

Current graphics remain recognizably computer-generated. The shell contour/finish, glass appearance, ocean surface/underwater light, exact reference framing, professional texturing and physically accurate lighting need further work. Blender is unavailable locally. No actual HDRI assets, real-time ray-traced glass, authored photorealistic maps, premium UI sign-off or physical GPU performance validation. No preview submitted. Maintain internal development status.

Prior dev.4 reference evidence: 59 samples from `20 Facebook(1)(1).mp4`; shell at surface, overhead opening, water-level transition, underwater presentation. The world-space path is an independent approximation, not measured source geometry. No reference video pixels or proprietary branding used in assets.
