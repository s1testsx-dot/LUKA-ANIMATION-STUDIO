# LUKA EP1 V1.21.20 — N8AO experimental candidate

Baseline: V1.21.19 blob 35565a80e1df1e8f179f1835a56d23c04ed07b85; repository checkpoint 12e83c26d2029a3810664b89cbe29bf508f37a87. Main index, EP2 and baseline preview remain unchanged.

## Dependency gate
- Three.js r160: official minified build, blob 9807b610d02fd0a1833fa7ceae44239652c78f3c. Same revision as baseline, single local module.
- N8AO 1.8.2: official dist at upstream commit b3c422526cdddf025851b49616065b063b32542a, source blob 2b0800973d0d48c73991de3e8af91875bae57910. Peer ranges three >=0.137 and postprocessing >=6.30.0. The historical pass explicitly maps legacy MRT texture arrays to .textures on <=r161. Newer 2.0.0 path does not do so in inspected source. Do not upgrade Three automatically.
- pmndrs/postprocessing 6.35.3 peer three >=0.152.0 <0.164.0; only official Pass base class used (blob 5039c9373c8cff729b9d1c58751c39f7b25e7a5c), not full package or a second composer. Official Three r160 Pass module included. Imports adapted to one local Three module; N8AO source map comment removed. Upstream license files retained. Existing encoder import unchanged.
- Registry DNS failed (EAI_AGAIN); sources retrieved directly from pinned official GitHub revisions instead of npm installation. No claim of npm dependency tree verification.

## Integration
Existing linear scene color/depth -> N8AOPostPass -> existing selective bloom and finish. WebGL2 + EXT_color_buffer_float required; framebuffer checks on first use. HalfRes true; preview 8 and ultra 16 AO samples; 8 denoise samples; intensity 1.5; gammaCorrection false; no accumulation; transparency-aware. Historical version has no neural denoising. Cover render suspends AO. Preview isolates AO errors and retains original composite; unexpected AO errors during export stop capture rather than mixing looks. N8AO toggle available; safe mode leaves AO off.

## QA
PASS (source-level): peer ranges, historical MRT branch/API inspection, episode/comparison JavaScript parse, nine protected source lines. NOT TESTED: GPU startup, framebuffer completeness on user device, shader compilation/linking, transparent character edges, visual improvement, actual FPS, playback, audio or MP4 export. Candidate is an experimental preview, not a verified production release.
Before/After page compares V1.21.19 vs V1.21.20 at matched times and rejects fallback frames. Baseline rollback: luka-ep01-v1.21.19.html; or disable N8AO in candidate. No AI media generation.
