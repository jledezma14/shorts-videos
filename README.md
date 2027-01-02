# 3D kit for the Shorts channels
Approved look (January 2, 2027): realistic 3D cutaways with studio lighting, like speaker.html.

Files: studio.js (toolkit, don't edit), speaker.html (worked example, read it fully and copy it), mix.py (voice + music + sound effects -> a.wav and lines.json), render.mjs (stills and final video).

## Steps
1. `npm i` in this folder. Needs Google Chrome (set CHROME=/path if it isn't /usr/bin/google-chrome).
2. Make the voice clips vo/00.wav, 01.wav ... then captions.json (the same lines, digits allowed) and run `python3 mix.py captions.json vo 116`. It prints every line's start and end time. Optional sfx.json adds sounds: [[3.2,"click"],[9.5,"ding"]].
3. `cp speaker.html scene.html`, then replace the objects, motion, camera keys and labels with your topic.
4. `node render.mjs scene.html stills` and LOOK at stills/sheet.png. Fix, repeat. Pass times to check moments: `stills 3.1 4.0 5.2`.
5. `node render.mjs scene.html full Name.mp4` in the background. About 1.5 s per frame on 2 cores, so 40 s of video takes about 35 minutes. It is resumable: if it stops, run the same command again. After any change to the scene or the audio, delete segs/ first.

## Building objects
- `new Part([[r,y],...], material, parent)` is a solid spun around the Y axis that can be sliced open: call `.set(angle)` each frame (0 closed, about 2.1 open). Profile points go around the closed cross-section. `.smooth=1` for curved shapes. Opening faces `C0`. Use it for anything round: motors, bulbs, valves, pots, tires.
- Everything else: RoundedBoxGeometry (never sharp boxes), ExtrudeGeometry with a bevel, TubeGeometry along a curve for wires, hoses and pipes, LatheGeometry, InstancedMesh for anything repeated (particles, threads, bristles). To open a box, slide or fade a panel away.
- Materials: `M(color, metalness, roughness, extras)`. Give every surface a real material: bumpMap paper or grain, clearcoat for paint and plastic, sheen for fabric, transmission only for small glass parts (slow). Plain metal: metalness .85, roughness .36.
- Every mesh: castShadow = receiveShadow = true. Parts that touch must look touching; nothing floats unless it's an exploded view.
- Main object about 4 units wide, centred near the origin, floor at floorY.

## Look rules
- Clean, colour-coded parts: one saturated colour per part, kept for the whole video. Bright enough to read on a phone; the main object is well lit in frame 1.
- The camera never stops: 1 key at each line start (arrive within about 1.3 s), a slow push during the line. Mix wide, close-up and side views. Never cut to black.
- Something must move in every shot and show the real mechanism: force arrows, glowing current, flowing particles, parts turning.
- Glow (bloom) only on things that really emit or carry energy. Emissive or MeshBasicMaterial colours above 1 glow.
- At most 2 label pills at once, at y 1150-1550, not covering the thing they name. Captions sit at y 250-500: keep the key action below y 550 and above y 1600.
- No people or hands in 3D. Show the object and the motion.

## Mistakes already made once
- Strong brushed bump on metal looks like wood. A shiny floor looks like a swimming pool. A dark first shot hides the object.
- Open profiles that reach r=0 need a point at about r=.004 first, or a dark dot shows in the centre.
- Use only time t for motion (no Date or Math.random; use rnd() at setup), or the chunks won't match.
