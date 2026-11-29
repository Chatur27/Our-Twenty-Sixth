# Original AXE assets

`geometry.js` creates indexed geometry in world units shared with the choreography. `labels.js` stores lossless 512×384 grayscale masks of original fictional product typography, drawn using DejaVu fonts, not font files. No third-party visual asset is required at runtime.

`npm run export:assets` produces `assets/export/product.gltf` and `product.bin` (generated; not committed). The export contains named editable meshes and approximate metallic-roughness material descriptors. Runtime custom lighting and label maps are separate. A glTF import and textured material pipeline for arbitrary projects is still a separate requirement.
