# LUKA V3 Hybrid Engine — Alpha 1–13 experimental archive

Development archive, not a released master. Start with [Knowledge Base](knowledge/INDEX.md) and [Version history](versions/HISTORY.md).

- `runtime/`: recovered historical engine and actual hybrid browser source, with relative imports preserved.
- `animation/baked/`: three exact baked pose datasets.
- `blender/`: new Alpha 5 diagnostic scripts.
- `qa/`: recorded browser, solver, video and Blender evidence, including four metadata-stripped rendered review sheets.
- `skills/`: reusable instructions derived from observed production work.

The historical Three.js r160 dependency is not vendored here. Obtain `three@0.160.0/build/three.module.js` from the official package and place it in runtime. Run `python serve-preview-v4.py` inside runtime for a loopback-only preview. The browser QA pages that POST evidence need a separate local test handler, not the simple preview server. No public server is configured.

Original binary Blender checkpoints, MP4s, other render images and machine-specific launchers remain on the production PC. See the manifest for original SHA-256 values, and Alpha5_Actual_QA.json for the new checkpoint. The repo is public; no credentials, tunnel IDs or local absolute paths are intentionally published. Main is untouched. No AI media generation or Codex.

Alpha 6 visual diagnostic and 6-second walk preview metadata are in `qa/Alpha6_Actual_QA.json`. Browser remains Alpha 4; local Blender checkpoint is Alpha 6.

Alpha 7–8 evidence: `qa/Alpha7_8_Release_QA.json`. Python refinement scripts require the corresponding prior Blender checkpoint and baked pose data. Browser stays Alpha 4.

Alpha 9–11 environment scripts, CC0 source manifests and render evidence are archived. The 16 texture/HDRI files are packed in local checkpoints, not uploaded here. Powered by Poly Haven. Reconstruct dependencies from the manifests. Browser preview remains Alpha 4.

Alpha 12–13: mountain scripts and PBR asset provenance; 41-second short-form draft, mobile review copy and native 60fps walk test in `qa/videos/`. Original full-resolution draft remains local. Both review MP4s have undergone metadata-pattern screening, not a comprehensive privacy audit. No final master or audio mix. Powered by Poly Haven.
