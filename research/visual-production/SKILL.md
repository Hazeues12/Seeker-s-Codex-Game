---
name: young-blood-visual-production
description: Use when building or refining Young Blood anime-style characters, environments, Blender scenes, Three.js rendering, visual effects or animations. Retain evidence from experiments and do not confuse build success with artistic approval.
---
# Young Blood visual production playbook

## Scope
Experimental visual R&D only. Preserve production game and established Seeker's Codex canon. User-supplied concept/reference art guides appearance, not unapproved lore changes. Aim for intentional anime presentation (Naruto Storm and Dragon Ball FighterZ are quality references, not asset sources). Do not represent procedural blockouts as finished art. Use original assets and free/open-source tools where practical; report infrastructure limits.

## Required iteration cycle
1. State the visual target, framing, mood, reference and runtime target (Blender still, browser or native).
2. Study relevant official documentation and named tutorials; record URLs and distinguish read descriptions from watched demonstrations.
3. Build composition and silhouettes first; render clay/blockout.
4. Set palette and material separation; render a color pass.
5. Add procedural texture, surface detail and wetness where relevant.
6. Establish focal lighting and readable shadows; then add fog, particles and finish.
7. Render a still at fixed camera/exposure. Compare against previous iteration and approved reference. Inspect actual output, not just successful process status.
8. Record specific defects and hypotheses; change limited variables where practical. Save comparison images and source revision.
9. Do not start long video renders until the still is reviewed and approved. For character motion, approve key poses before longer sequences.
10. Port to real-time with portable geometry/UVs/textures and engine-specific shaders. Test independently; do not assume Blender nodes export to GLB.

## Evidence and acceptance
Every experiment records: source commit, run ID, tool version, artifact link, render settings, tests and visual review, known defects, proposed next correction. Separate statuses:
- Written: code exists, not run.
- Build verified: process and outputs checked.
- Export verified: actual GLB structure checked.
- Browser verified: real rendered browser test (identify software WebGL versus hardware).
- Visual review: human/model inspected actual output; identify defects.
- Approved: user explicitly accepts visual quality. Never imply automatically.
- Device verified: actual target device tested, not merely mobile viewport emulation.

Review stills for composition, silhouette/anatomy, color/value hierarchy, texture scale, lighting focal points, depth, clutter, visual coherence, and noise. Use 0–3 per criterion only after inspection (0 unacceptable, 1 weak, 2 promising, 3 meets target); uninspected = not rated. Scores are diagnostic, not automatic approval.

## Technical lessons from builds
| Evidence | Lesson | Reuse |
|---|---|---|
| Runs 47943232618, 47950891552, 47951375124 | Ubuntu Blender 4.0.2 needed python3-numpy for GLB; build lacked OpenImageDenoiser | Install Blender+NumPy; smoke-test bpy and numpy; explicitly disable unavailable denoiser; use adaptive sampling and inspect noise |
| Run 47952328969 | Two-tone materials and custom facial normals rendered | Compare same angles; geometry remains a separate art problem |
| Run 47956241784 | Facial morph targets and animation weights exported | Inspect morph channels and actual expressions; surface eyes are not complete eyelid topology |
| Run 47958997300 | 21 bones, 75 weighted meshes, one skin and animation | Normalize weights; inspect joint distortion; procedural weights do not replace artist refinement |
| Run 47978222044 | Run_Held animation exported STEP; later GLBs included earlier actions | Verify action names and interpolation; deliberately isolate or bundle clips |
| Run 47978692992 | Sword animation and sampled blade positions exported | Bind weapon to hand; derive trail from actual blade movement; timing metadata alone is not runtime hit-stop |
| Run 47982890214 | Three.js r180 software-backed Chromium test passed: 80 calls, 23,762 triangles, 30 trail vertices | Pin dependencies, package local imports, test controls and actual draws, report target device untested |
| Run 47983759999 | Landscape reached pause/resume check then test threw ReferenceError: t is not defined | Browser callbacks cannot close over Node variables: pass explicit argument; do not label this a shader failure |
| Run 47984173037 | Five rain-alley stills and editable Blender scene generated | First review: excessive noise, repeating buildings, conspicuous rain, uniform windows; refine before video |
| Commit 4a6be72cd353684eec8e813b4b971b4cc0ec04f5 | Revised alley: lower fog, more samples, fine rain, darker lighting, mixed windows and puddles | Pending verification: do not claim visual improvement until compared |

## Three.js runtime rules
- Use GLTFLoader, AnimationMixer and OrbitControls from the same pinned revision; no mixed CDN versions.
- Use InstancedMesh for repeated vegetation/props. Partition large environments into spatial chunks before disabling culling; account for wind displacement in bounds.
- Cap device pixel ratio and pixel budget (prototype 1.5x, 1.4M pixels); measure FPS/frame time, draw calls and triangles on actual target hardware.
- Keep shader uniforms animated by elapsed time; no per-blade object updates. Test paused time, resume, density, lighting and shader errors.
- Build fallback previews for unsupported contexts; distinguish CPU and GPU API tests.
- GLB is asset interchange, not a promise that Blender custom materials or compositor effects survive.
- Mobile targets (proposed, not yet measured): aim for stable 30 fps on older phones and 60 fps on capable devices; tune density, shadows, render resolution and LOD from measurements.

## Research links
- Blender 4.0 Cycles sampling: https://docs.blender.org/manual/en/4.0/render/cycles/render_settings/sampling.html
- Blender Studio stylized character workflow: https://studio.blender.org/training/stylized-character-workflow/
- Arc System Works Academy: https://www.arcsystemworks.jp/academy/
- Three.js InstancedMesh: https://threejs.org/docs/pages/InstancedMesh.html
- Three.js optimize lots of objects: https://threejs.org/manual/pages/optimize-lots-of-objects.html
- Three.js responsive rendering: https://threejs.org/manual/pages/responsive.html
- Three.js toon material: https://threejs.org/docs/pages/MeshToonMaterial.html
- Playwright evaluation context: https://playwright.dev/docs/evaluating
- Playwright page API: https://playwright.dev/docs/api/class-page

## User reference workflow
From the supplied five screenshots: specify mood and Blender-only constraint; develop shapes, colors, procedural textures, wet shading, lights, fog, rain, film look; render one still before video; critique short rain streaks and faded ends; animate after visual acceptance. The example is realistic; the lab adapts the process to anime-style original assets.

## Next priorities
Inspect V0.20 still and compare with V0.19; finish landscape regression; improve geometry before expensive character animation; explore rain splashes and dynamic ripples only after still acceptance; profile actual phone; keep source and review notes versioned.

## V0.22 verified follow-up
- Run 47984843048, artifact 16134162359: revised rainy still passed. Actual V0.19 and V0.20 images inspected: V0.20 has less noise, narrower composition, more varied light, subtle rain and visible puddles; remaining grain, sharp puddle boundaries, repetitive facade modules and plain terminating building. Not artistically approved. Do not animate yet.
- Run 47985114757, artifact 16133374509: landscape regression passed including resumed time, density, dusk and wind. Logged paused snapshot: 9,600 blades, 90 trees, 5 draw calls, 156,472 triangles. Software WebGL, no physical phone FPS claim.
- Research: Blender 4.2 LTS includes OpenImageDenoise 2.3 (https://www.blender.org/download/releases/4-2/); official portable Linux installation https://docs.blender.org/manual/en/4.2/getting_started/installing/linux.html. Test official pinned 4.2.23 separately from known working distro build. Same saved scene, camera, seed and fixed 64 samples, raw versus OIDN. Compare detail retention (rain, brick edges, reflections) before enabling denoising in production. Comparison committed, not verified yet. No downloaded art assets; Blender software archive is an installation dependency.

## V0.25 — architecture and spell effects research
- Architecture run 47988089056, artifact 16134963205, passed bounds and equal triangle count checks: shop 332→10 primitives (4280 triangles), residence 201→8 (2560), workshop 182→8 (2428). Total 715→26; 96.36% fewer primitives. Runtime FPS and visual equivalence not yet tested. Keep unbatched editable sources.
- Source: Techartist, https://github.com/iamtechartist/spell-vfx-pack, live https://iamtechartist.com/spell-vfx-pack/. Inspected exact LICENSE (MIT, copyright 2026 Techartist), package.json (three 0.187.0), src/stage.js, src/spells/kit.js and src/cast.js. User-provided README describes GPU fluid/volume, shared pools, floor effects and synthesized audio; those implementations have not yet been inspected or run. Preserve copyright and MIT notice if copying substantial source; verify asset-specific provenance before importing. No external code or artwork imported into our prototype.
- Key lesson: drive effects, animation and audio from one spell clock and explicit release/impact cues. Seekable analytical effects must be independent of frame history. Stateful GPU fluids require reset/replay or checkpoints; do not imply arbitrary-time sampling without testing.
- Original implementation: research/visual-production/experiments/muti_fx/timeline.mjs and index.html; eight generic research effects, seeded analytical particles, shared instance pools, timeline scrubbing, light response, release/impact cue metadata. Pinned verified renderer r180 WebGL2; no WebGPU/TSL fluid solver, procedural audio, animated GLB caster or wet-floor reflections implemented in this iteration. Independent Muti VFX Lab workflow tests 968 samples and all eight browser effects; pending verification.
- Official research: https://threejs.org/docs/pages/TSL.html ; https://threejs.org/manual/pages/webgpurenderer ; https://threejs.org/docs/pages/StorageInstancedBufferAttribute.html ; https://threejs.org/examples/#webgpu_compute_particles_fluid . Test WebGPU in a separate compatibility tier rather than replacing working renderer. Next: inspect source sim/volume and audio, benchmark actual render output, add pooled ribbons with width/fade, synchronize our rigged character and sound from common cues.

## V0.26 — verified VFX and audio research
- Run 47988677134 passed 968 deterministic timeline evaluations and browser execution; 15–17 draw calls at tested snapshots. Important test defect: ice and blade samples were at time zero; require correct seek time plus effect-specific geometry in next test. Do not claim all attack snapshots verified yet.
- Run 47986540242 completed official Blender 4.2.23 LTS raw/OIDN comparison: 64 samples, seed 19, raw 205.60s, denoised 213.47s. OIDN works; approximately 3.8% extra time in this test; visual detail retention unreviewed.
- Inspected Techartist src/sim.js (e0416681a2d3031085aac2cff4fa944fbcd776ee), src/volume.js (32b4eea441854eba72909889239ef49beeffe990), src/sound.js (640d7d7ed1648262ab70485031dc5ef3a30e6c16), including entry points and relevant implementation excerpts. Fluid solver uses 96×112×96 voxels, advection, buoyancy, pressure projection, ping-pong storage textures and lower resolution lighting; volume uses up to 150 ray-march steps, adaptive strides and premultiplied coverage; audio builds deterministic 44.1kHz stereo tracks with layered noise, tones, cue timing and spatial panning. Source not executed. No upstream code copied.
- Original sound.mjs creates deterministic stereo tracks from existing release/impact cues, normalizes peak to .72, exports PCM WAV; browser uses AudioBufferSourceNode offset/rate and audio clock while sound is enabled, recreates source on seek/rate/play changes. No worker yet; synthesis on first playback. Tests committed (0c0a8b2f78a26e832dbfcc24fe1a7fdbff3721db), not verified. Research: https://developer.mozilla.org/en-US/docs/Web/API/AudioBufferSourceNode/start ; https://threejs.org/docs/pages/StorageTexture.html . Next verify audio, visual snapshots, and source clock behavior on real device; keep GPU fluid simulation separate from deterministic analytic effect tier.

## V0.27–V0.28 — verified audio, denoising review and volume rendering
- Run 47989994082, artifact 16135024697: 968 deterministic timeline samples, all eight effect snapshots at verified attack times (ice 7 shards, blades 6 shards and 84 trail vertices), 8 deterministic stereo WAV tracks at 44.1kHz, peak approximately .72. Browser audio activation, speed change, pause and mute passed. Listening quality and physical device sync not measured.
- Actual raw versus OIDN stills from run 47986540242 inspected: substantially reduced grain and preserved main architecture/reflections, softened some fine rain detail. Keep comparison stills and test fine-detail retention before final video.
- Ribbon implementation committed dd3f08a2f3c68644b83f72c12ebaa520b29fb927: camera-facing, tapered mesh ribbons with additive glow and fixed-capacity dynamic buffers. Run 47990363263 pending at initial check.
- V0.28 original volume lab: research/visual-production/experiments/volume_fx/index.html, commit 3063375d9b7085fdf817475bad931b1fc52ccfcb. WebGL shader samples analytical 3D density with animated layered noise, ray-box intersection, front-to-back transmittance and early termination; three modes and 24/48/80 step quality tiers. Not a fluid solver, no depth-aware compositing with intersecting geometry. Separate native WebGPU WGSL probe computes a 32^3 density grid and checks all values against CPU reference; not TSL compute or full simulation. Workflow commit 0d45b28da726b3d4ff114303c23a9dce8762e78c tests nine configurations and records compute availability separately. Pending verification. Sources: https://threejs.org/docs/pages/StorageBufferNode.html ; https://threejs.org/docs/pages/StorageInstancedBufferAttribute.html ; https://developer.mozilla.org/en-US/docs/Web/API/WebGPU_API ; https://salivity.github.io/three.js/article/three-js-volumetric-fog-with-data3dtexture-raymarching . Next: inspect volume stills, measure GPU frame time on target devices, introduce small fixed-step advection solver only after compute passes. Preserve analytical fallback and do not equate software WebGPU with hardware performance.

## V0.29 — native GPU compute and stateful advection
- Run 47990363263 passed ribbon/audio regressions: lightning 288 ribbon vertices, orb and blade 252 each; all eight attack snapshots passed. Actual art review still pending.
- Run 47990625723, artifact 16137331167, passed 9 volume configurations (3 modes × 3 sampling tiers) at fixed time 2.3s. Native WebGPU probe passed all 32768 cells, 15408 nonzero, max absolute CPU/GPU error 3.2320479e-7. Test environment software-backed Chromium; no physical device performance claim. Volume art remains analytical and screenshots require review.
- Research: GPU Gems 38 https://developer.nvidia.com/gpugems/gpugems/part-vi-beyond-triangles/chapter-38-fast-fluid-dynamics-simulation-gpu and GPU Gems 3 chapter 30 https://developer.nvidia.com/gpugems/gpugems3/part-v-physics-simulation/chapter-30-real-time-simulation-and-rendering-3d-fluids describe semi-Lagrangian advection, pressure projection and volumetric rendering. Native WebGPU API https://developer.mozilla.org/en-US/docs/Web/API/WebGPU_API .
- Original V0.29 advection prototype in research/visual-production/experiments/fluid_fx: fixed 1/30s steps, 32^3 cells with density/heat, trilinear backtracing in prescribed swirl and heat-dependent rise, source injection, cooling/dissipation, GPU ping-pong storage buffers, matching CPU implementation and reset/replay. Canvas projection and slice visualization reads GPU fields back for inspection; not real-time ray marching from GPU storage. No velocity integration, pressure projection or mass conservation; not full fluid dynamics. CPU fallback exists but its browser path is not tested yet. Workflow da61214ef983a3529ecdee39889a2da448f1e219 requires actual native compute and compares 40 steps against CPU, checks deterministic CPU replay, finite bounded density, upward movement, step controls and screenshots; pending. Next: verify parity and inspect images, investigate pressure projection and direct GPU rendering; do not scale grid before profiling.

## V0.30 — pressure projection component
- Run 47992697774, artifact 16137906409: advection lab passed. 40 fixed CPU/GPU steps over 32768 cells, maximum absolute difference 0.000026226; CPU center height 6.561836, GPU 6.561837. Browser reached 80 steps with density 460.474 and center height 8.384516. Reset, play, pause and three field views tested. Software WebGPU, not physical device performance. CPU browser fallback not tested.
- Read NVIDIA GPU Gems 3 ch.30 (https://developer.nvidia.com/gpugems/gpugems3/part-v-physics-simulation/chapter-30-real-time-simulation-and-rendering-3d-fluids): operator splitting and staggered grid finite differences. Original separate pressure component in research/visual-production/experiments/pressure_fx: packed face-centered velocities, unit cell scale, closed normal-velocity boundaries, divergence, ping-pong Jacobi pressure solve, subtract discrete pressure gradient, CPU reference and WebGPU three compute stages. Visual diagnostic compares center-slice divergence, not final fire. Tests compare 20/80/160 iterations, RMS reduction, parity and wall constraints. Workflow df96600b71e9f4f319393cdb2c6f26114d86995a pending verification. No coupling with density advection yet; no claim of completed Navier-Stokes solver. Next couple velocity advection, buoyancy and projection to scalar transport; then evaluate direct GPU volume rendering and device costs.

## V0.31 — coupled fluid components
- Run 47995395444, artifact 16138733461: pressure projection passed CPU and native WebGPU tests. Synthetic input RMS divergence 0.7890789604; GPU after 20 iterations 0.0029546163 (99.62556% reduction), 80 iterations 0.0001688629 (99.97860%), 160 iterations 0.0000711338 (99.99099%). Max CPU/GPU velocity component differences <=3.5763e-7; wall normal velocities checked on CPU. These are results for one synthetic field, not general accuracy or physical-device speed. Use iteration budgets based on residual and profiling.
- Original coupled solver: research/visual-production/experiments/coupled_fluid/solver.mjs. Reuses exported pressure kernels, adds velocity advection, swirl source, heat buoyancy, density weight, pressure projection on each step, heat/density advection, cooling, source cutoff and dissipation. Fixed 32^3 grid, dt=1/30, 20 pressure iterations, CPU reference and native WebGPU compute with storage buffers, GPU readback for diagnostic views. Approximate packed-face interpolation, closed box, no combustion chemistry, no vorticity confinement or mass-conservation guarantee. Not a production fluid solver. Workflow 855d5c38815fd881e317736c971aa87d582698f0 checks 12-step deterministic replay and GPU parity, 60-step browser state, reset/play/pause. Pending verification. Next inspect actual preview, measure divergence and scalar motion on varied sources, then direct GPU ray marching (avoid readback for production rendering). Preserve separate known-good labs and mobile fallback.

## V0.32 — direct GPU volume rendering
- Run 48015095156, artifact 16147627036: coupled solver passed CPU deterministic replay, 12-step parity (max scalar error 1.84774399e-6, velocity error 1.05202198e-5), and 60-step WebGPU test. Density center height 4.23754 at step 12 and 8.60103 at step 60; final RMS divergence .0222696. Software test only. Do not equate numerical success with cinematic visual quality.
- Direct volume experiment: research/visual-production/experiments/direct_volume/index.html, commit 35180d0830f3ec195e8bc0f02a76a79646fd7c76. Exposes current scalar GPU buffer and owning device from coupled solver; fullscreen WGSL raymarch reads that same buffer using trilinear interpolation. Camera orbit, 24/48/80 sample quality tiers, emission-like heat coloring, absorption, front-to-back compositing, reset, play and manual stepping. No routine scalar readback, though diagnostic solver retains readback API. Native WebGPU independent of Three.js, with link to CPU-capable diagnostic fallback. No scene-depth integration, shadow scattering, bloom, fluid combustion chemistry, or mobile benchmark yet.
- Test workflow 3af9e8bb1e0360eb57111135a261393a25303b9f tests actual canvas screenshot differences from empty baseline, warm pixels, both ping-pong buffers, three sampling tiers, orbit, reset and play/pause. This improves on checking draw submissions alone. Pending verification; screenshots still need art review. Next integrate simulated volume with character/environment rendering only after pixel validation, assess frame times and improve silhouette/noise/detail using controlled experiments.

## V0.33 — shader failure and actual volume art review
- Direct Volume run 48015810781 failed initialization before screenshots; assertion did not log underlying error. Source used WGSL reserved identifier target (confirmed W3C WGSL §16.2 https://www.w3.org/TR/WGSL/#reserved-words). Likely failure cause, not compiler-confirmed from original log. Commit 1868083424f97dda41b3f871db806437ddfd24b0 renames it and linear local variable, includes compiler line/column and browser error reporting. Commit 4ba434d88965eb5a1d3e08408877ab860ca1853c logs initialization result and resets camera/quality to baseline before screenshot comparison. Rebuild pending. Do not report direct volume as verified.
- Reviewed actual V0.28 analytical WebGL screenshots from artifact 16137331167 (mode-0.png, mode-1.png, mode-2.png, fixed time 2.3s, 48 ray samples). Fireball is soft, rounded and yellow with orange edge; pillar has narrow orange tip and broad pale yellow base, looks too smooth; smoke appears a gray widening cone with little internal lighting and a conspicuous flat upper edge. Ground has orange light pool in fire modes; grid is debug staging. Not artistically approved. Next visual targets: varied flame silhouette, distinct hot core and cooler rim, detail noise that follows flow, directional smoke scattering, soften upper volume bounds, contact lighting, controlled bloom, improved staging. Compare same viewpoint and simulation step before/after. Do not confuse these screenshots with the new coupled GPU volume path.

## V0.34 — device loss and reversible visual style experiment
- Direct volume retry 48016082495 passed initialization then failed advance with OperationError: A valid external Instance reference no longer exists. Four-byte completion fence/device-lost diagnostics (d7802f02968a5718c1c5170620b57f802c924ba9) did not fix it: run 48016304979 confirmed device loss immediately after initial render (reason unknown, same message). Dawn source https://dawn.googlesource.com/dawn/+/refs/heads/chromium/6795/src/dawn/native/Device.cpp associates this text with InstanceDropped during event shutdown. Does not establish our exact root cause. Next isolate canvas presentation with trivial render and offscreen texture tests; do not claim direct coupled GPU rendering works. Keep verified compute-only solver intact.
- Original analytical WebGL volume renderer now has reversible original/anime study style at commit bc3cac139f019f5c29d9c45ab27fb019d57b757e. Adds swirl-warped detail noise, angular animated flame contour, layered heat palette, contour attenuation, directional smoke shading and upper-bound fade. Still analytical, not simulated fire. Comparison workflow 436e13908fa455590110a3c3f89ecd3a10356b15 captures 6 paired screenshots at fixed time 2.3s and 48 samples and verifies meaningful pixel differences. Pixel difference does not establish artistic improvement. Pending verification and actual side-by-side art review. Keep original style selectable as baseline.
