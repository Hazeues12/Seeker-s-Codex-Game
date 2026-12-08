---
name: build-japanese-driving-towns
description: Design readable driveable Japanese-inspired 3D towns; adapt the route-first method to original fantasy cities without copying their cultures or canon.
---
# Source and scope
Source: user-provided build-japanese-driving-towns text describing Tideworks. No upstream repository or helper source was provided or independently inspected. This is a research interpretation; do not claim Tideworks assets or exact recreation. No external art imported.
# Route before façades
- Establish a memorable sequence of districts, local industry, transit and gathering place. The provided example is port → tram-side shopping → cinema/arcade → hillside temple.
- At 40 km/h, 3 seconds of reading time is 33.33 m; scale lead distance to approach speed, including slower pedestrian routes. Treat calculated lead distance as a starting point, not proof of readability.
- Use densely sampled metric centerline; shared distance, side, grade, curb and road-height queries. Positive side is +X for +Z travel. Align façades toward road based on model's local front. At junctions preserve tangent and grade, match surfaces without overlap.
- Verify sightlines against parked vans, pull-ins and traffic reentry. Keep shop doors, queues and audiences behind curb. Reverse direction needs its own legible signs.
# District function and detail
- Port: cranes, numbered gates, steel paint wear, drains, tracks.
- Tram frontage: crossing/track silhouette, station sign, supports, wire and platform edges, sheltered food counter.
- Cinema and arcade: recognizable landmark sign, warmer cabinet lighting, coin slots, cabinet gaskets, claw mechanism and prizes.
- Temple ascent: break in roofs, trees, gateway, lanterns, stonework, overlapping tile edges, rafters and bell pavilion. Distinguish actual Buddhist and Shinto reference architecture; verify signage and shop terminology. Do not transpose Japanese religious traditions into Margerina canon without approval.
- Façades: recess entrances, wall returns, sills, underside of eaves, parapet coping, distinctive eave/ridge profiles; repeated roof material instead of every tile.
- Materials: stains beneath downpipes, varied roughness, timber grain, normal maps at player scale, broken reflections and dry patches. Sign emission plus separate frame, local threshold illumination, varied lit windows.
- One visible owner per overlapping floor. Avoid z-fighting at door thresholds and cabinet plinths. Instance repeat fixtures, invest unique geometry in memorable profiles. Frame full storefronts and transit context in cinematic shots.
# Validation
Run both directions at normal speed, slow approach to each stop and wet-night pass. Check turn anticipation, readable signage, district identity, clearance, tire contact, camera clipping, shallow-angle flashing and texture shimmer. Record exact camera and speed and repeat after correction. Distinguish automated path checkpoints from actual full-lap driving, physics, traffic and human visual inspection.
# Independent V0.36 implementation
research/visual-production/experiments/street_lab/street-frame.mjs: 3D arc length, horizontal yaw and right vector, grade, crossfall, nearest road query, sampled closed loop. Original code, not upstream street-frame.mjs. index.html: generic metric route, road/sidewalk strips, hillside shoulders, existing batched Chun architecture, four color-coded placeholder landmarks, calculated sign lead, simplified vehicle on centerline offset, day/wet-night material approximation, chase/overview and reverse/scrubbing controls. No manual steering, traffic, wheel collision, branch junctions, authentic port/tram/cinema/temple assets, physically based wet reflections or verified sightlines. Test browser snapshots and numerical grade/height alignment before art pass; note asset artifact dependency and expiration.
