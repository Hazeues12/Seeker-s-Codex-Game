---
name: aaa-game-development-toolchain
description: Select and validate open-source components for original browser and native game experiments.
---
# Source
User-supplied Experiments R&D — AAA Game Development Toolchain, December 8 2026. The supplied notes report prior research of ten repositories, not installation or benchmarking. Preserve proposed lab IDs. Primary licenses below are from supplied research; verify each pinned release, dependency and bundled asset before distribution.
# Research matrix
| Lab | Project | Source | Reported license | Proposed scope |
|---|---|---|---|---|
| 016 | Jolt Physics | https://github.com/jrouwe/JoltPhysics | MIT | Compare JoltPhysics.js and Rapier on contact, vehicles, ragdolls |
| 017 | FastNoise2 | https://github.com/Auburn/FastNoise2 | MIT | Offline/native procedural mountains; browser binding feasibility |
| 018 | Voxel Tools | https://github.com/Zylann/godot_voxel | MIT | Godot destructible terrain; test web limits |
| 019 | Recast Navigation | https://github.com/recastnavigation/recastnavigation | Zlib | Recast/Detour, browser navigation integration https://github.com/isaac-mason/recast-navigation-js |
| 020 | Effekseer | https://github.com/effekseer/Effekseer | MIT | Anime VFX authoring, runtime https://github.com/effekseer/EffekseerForWeb |
| 021 | Material Maker | https://github.com/RodZill4/material-maker | MIT | Procedural material graph/baked texture production |
| 022 | ozz-animation | https://github.com/guillaumeblanc/ozz-animation | MIT | Native skeletal animation and compression benchmark |
| 023 | Terrain3D | https://github.com/TokisanGames/Terrain3D | MIT | Godot landscape, verify export targets |
| 024 | meshoptimizer | https://github.com/zeux/meshoptimizer | MIT | GLB transfer compression, separate LOD/cache studies |
| 025 | The Forge | https://github.com/ConfettiFX/The-Forge | Apache-2.0 | Native rendering R&D, not drop-in Three.js plugin |
# Integration principles
Three.js primary browser renderer, Blender original art/animation, Godot targeted native experiments, custom C++ research separate. Use open-source components where suitable, retain original gameplay, art direction and assets. The proposed lab numbering is the user's supplied research organization, not a replacement for V0.xx visual iteration history. Test each pinned component alone before integrating systems; record license and attribution, source revision, platform, exact tests, reproducible failure, performance metrics and art review. No production changes without approval.
# Lab 024 first implementation
Official sources reviewed: https://threejs.org/docs/pages/GLTFLoader.html, https://github.com/zeux/meshoptimizer, https://github.com/KhronosGroup/glTF/tree/main/extensions/2.0/Vendor/EXT_meshopt_compression, https://gltf-transform.dev/modules/extensions/classes/EXTMeshoptCompression. Compression transfer size is separate from runtime triangle count, draw calls and GPU memory. The codec itself supports exact bytes; preprocessing quantization/filters may be lossy. Keep uncompressed source.
New meshopt_lab uses pinned meshoptimizer 0.22.0 encoder/decoder, Three.js r180 bundled decoder, no quantization, filters or simplification. Original GLB accessors, names, hierarchy, materials and animation data retained. Encode eligible numeric buffer views only when smaller, verify every compressed buffer byte-for-byte, use extension-required placeholder fallback buffer. Compare raw/gzip/Brotli sizes, decoded vertex/index/animation arrays and screenshots at fixed poses for hair-study character and three facade models. Tests pending. Not yet tested on hardware.
# Integration sequence
After isolated verification: combine optimized assets, baked materials, navigation, physics and effects in an original small street scene. Use collision and path boundaries, separate physics simulation and animation rendering, deterministic update loop, resource budgets, mobile-device tests and actual art review. Do not claim AAA visual quality from adopting AAA-used libraries.

# V0.45 results
Lab 024 verified run 48167277000, artifact 16220635878: four assets, 49.6% smaller raw combined GLBs, exact decoded data and six pixel comparisons with no significant change. Character Brotli slightly larger after codec compression. Lab 021 independent original map producer and Three.js material viewer committed; Material Maker native exporter remains a separate unverified integration. See visual production skill for detailed tests.

# V0.46 results
Lab 021 independent original map pipeline verified run 48209550672, artifact 16240275615. Integrated material street committed; combines verified compressed facade assets, culling and road map shader in one scene; integration pending. Material Maker CLI still untested. Lab 019 Recast JS official API research reviewed (init, solo/tiled navmesh, queries, crowd, fixed-step interpolation, worker serialization). No actual Recast build yet. See main production research skill for precise evidence and limits.
