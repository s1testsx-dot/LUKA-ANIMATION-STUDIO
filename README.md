# LUKA Animation Studio

Code-built 2D characters in 3D worlds. Three.js r160.

## Pages
- [EP.01 — The Time Shop (V1.20.1)](https://s1testsx-dot.github.io/LUKA-ANIMATION-STUDIO/index.html?v=1.20.1)
- [Approved V1.19.9 recovery page](https://s1testsx-dot.github.io/LUKA-ANIMATION-STUDIO/luka-v1.19.9.html)
- [Studio V1.26 — EP.02 The Missing Minute draft](https://s1testsx-dot.github.io/LUKA-ANIMATION-STUDIO/studio.html)

The Studio is separate from EP.01. The approved EP.01 source and archived baseline have not changed during this expansion.

## Studio workflow
1. Open Studio, select a shot, edit the environment, cast, movement, camera, duration and bilingual subtitles.
2. Apply changes, reorder or duplicate shots, preview with Play or frame stepping.
3. Save locally or export a project JSON. Import the JSON to restore the editable shot plan.
4. Optional: attach authorized local recordings to cue categories. Audio files remain in the browser tab and are not embedded in project JSON.
5. Export audio cue JSON, Thai/English SRT, a rendered canvas PNG, or diagnostics. The new episode is a draft, not a verified video export.

## Source files
- `studio-core.mjs`: validated integer-frame shot plan and reusable catalogs; EP.02 = 60 s / 10 shots / 3600 reference frames at 60 fps.
- `studio-assets.mjs`: approved character drawing and walk solvers reused from V1.19.9; four new procedural sets; wrist-attached pocket watch.
- `studio.html`: independent editor, transport, 3D preview, local audio assignment and exports.
- `studio-tests.mjs`: reproducible source-level regression tests.

Run `node studio-tests.mjs` in the repository. Test doubles exercise scene/pose functions without creating a WebGL context.

## Release checkpoint
- PASS (executed in a JavaScript sandbox): 3600 frame samples, 20 shot boundary checks, 1200 mocked pose/scene updates, validation and basic edit/reorder tests, module/inline-script syntax, DOM ID references.
- PASS: EP.01 blob remains `31eb978818bf8087f4c01806412446031322da2f`; approved archive remains `e5d965e4f1b99531b570ca4965602128396493b6`.
- NOT TESTED: actual WebGL rendering, mobile responsiveness, user-visible media playback, browser audio synchronization, capture/export file validity and actual render frame rate. The available local environment could not resolve the Three.js CDN.
- EP.02 has cue markers but no bundled source recordings. No new AI media generation or paid media service was used.
- V2.0 final release remains pending real browser, visual and audio QA. Next: validate on the user's device, refine the draft, then verify actual export.

## EP.02 cinematic heritage rebuild V1.27.1
- [EP.02 screening page](https://s1testsx-dot.github.io/LUKA-ANIMATION-STUDIO/ep02.html?v=1.27.1)
- Separate 60-second film built on the EP.01 player, original watch geometry, character rig, post-processing shader pipeline and approved Classic SFX bank. New station and chamber use existing PBR material kit and reflection environments. New shot timing and audio cues are authored separately. The old Studio remains an independent draft editor and does not edit the cinematic screening page.
- PASS: JavaScript syntax; 3600 timeline numeric samples; original rig, watch, post shader and SFX bank source parity; EP.01 file unchanged. NOT TESTED: actual GPU playback and browser audio/export. Local DNS resolution for Three.js CDN and GitHub Pages failed.

## Offline Audio V1.4.3
- [EP01 V1.20.2](https://s1testsx-dot.github.io/LUKA-ANIMATION-STUDIO/index.html?v=1.20.2) and [EP02 V1.27.2](https://s1testsx-dot.github.io/LUKA-ANIMATION-STUDIO/ep02.html?v=1.27.2).
- Select the local `luka-offline-pack.mjs` from V1.4.3 in either film, then press Sound. Both pages verify seven SHA-256 digests and decode the approved original recordings. Verified bytes are cached locally in IndexedDB when available; no audio network requests or synthesis.
- [Audio credits](AUDIO_CREDITS.md), [audio QA](OFFLINE_AUDIO_QA.md). Original film visual sections retained.
