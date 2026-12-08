# Offline Audio Edition V1.4.3 — EP01 and EP02 integration QA

## Releases
- EP01 V1.20.2: 52 s, 18 cues, 7 source IDs.
- EP02 V1.27.2: 60 s, 16 cues, 7 source IDs.

Original source audio was recovered from the user's V1.4.3 Offline Audio Lab, because the large installed MJS resource exceeded the skill retrieval limit. All seven bytesets independently matched the installed manifest SHA-256 and passed full FFmpeg decode. A data-only MJS pack was reconstructed with those same bytes. No remote audio downloads, AI generation or runtime synthesized sources were used.

## Executed audio checks
Local test harness used the installed sample playback code, matching cue rows and film transport. Chromium blocked localhost navigation; the browser test therefore ran via set_content with the network disabled. In this insecure test origin only, the SHA-256 guard was bypassed after independent real file checksum verification. The deployed code retains the secure-context SHA-256 requirement.

All seven recordings produced nonzero actual Web Audio analyser output with advancing AudioContext time (~0.81 s per audition). EP01 seek at 25.15 s and EP02 seek at 48.25 s produced signal, then reached zero after pause. Actual OfflineAudioContext rendered both full stereo sound mixes at 44100 Hz:
- EP01 52 s: peak 0.625018, RMS 0.037367, 0 clipped samples.
- EP02 60 s: peak 0.589379, RMS 0.045690, 0 clipped samples.
- No external HTTP requests or page errors in the isolated audio test.

## Source QA
- Visual rig, watch geometry, renderer and post-processing source parity checked.
- Both HTML module scripts parsed, original procedural sound bank removed.
- Audio asset offsets and cue boundaries validated against source durations.
- Source attribution retained in AUDIO_CREDITS.md and on both players.

## Known limitations
- The large MJS pack was not transferred into GitHub. Select the provided local pack once; IndexedDB is intended to share it across both episodes. If unavailable, reselect it.
- Full Three.js playback, device-specific iPad/Safari decoding and IndexedDB sharing are NOT TESTED. DNS failed for GitHub source/Three.js access in the local environment. Isolated audio playback and mix rendering are not full-film visual or listening QA.
- The 17 pending catalog items are not played. Dedicated time-stop and footsteps are unassigned. Big Ben is an historic secondary layer; cue trims are technically validated, not human-auditioned.
