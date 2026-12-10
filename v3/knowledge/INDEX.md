# Knowledge Base

## Resume order
1. Read versions/HISTORY.md (relative to v3/), QA reports, and ARTIFACT_MANIFEST.json.
2. Inspect the live Blender scene and confirm the active production version. A connection is not proof of a successful render.
3. Read runtime/contact-pose-v4.mjs and animation/baked/contact-pose-v4.json before modifying animation.
4. Apply skills/character-motion/SKILL.md, skills/cinematic-production/SKILL.md and skills/evidence-qa/SKILL.md.
5. Preserve prior checkpoints and branch main; work in a new scene and save a unique copy.

## Evidence-backed lessons
- Historical V1.19.9 solver and current IK solver are distinct. Preserve provenance.
- Foot lock and fixed bone length alone do not guarantee readable silhouettes.
- Alpha 4: 7,200 numeric pose samples; 72 sampled stance contacts; maximum sampled x drift 6.225374e-7 Blender units. Preview is 540x960, 20 FPS, 1,200 frames, 60 seconds.
- Alpha 5: 120 sampled walking frames; projected lower-leg centerline proximity below 12 px changed from 24 to 19 after reversing depth lanes. Larger positive separation performed worse. This is not a full silhouette or motion-quality pass.
- Browser and Blender share pose data, not identical rendered visuals.
- Review pictures are actual renders with application metadata removed; original image hashes are retained in the manifest.
- Full native 1080x1920/60 FPS, audio, full-motion review and iPad playback remain unverified.

- Alpha 6: dark limb ink blended into the background, and captions obscured walking feet. Adjusted limb ink and caption positions without modifying the pose solver. Six stills and twelve decoded video samples confirm the changes; stiffness remains.

- Alpha 7: the previous wrist swing was mirrored, causing both arms to open and close together. Corrected opposite-phase world-direction swing and halved swing-foot lift. Sampled stance drift unchanged (72 contacts, 6.225374e-7 Blender units).
- Alpha 8: local feature pivots improve facial acting; ten mood settings, not ten independently validated emotion classes. No speech sync. Six rendered samples show distinct expressions, but arm staging remains imperfect.

- Alpha 9–11: use actual PBR diffuse (sRGB), roughness and OpenGL normals (Non-Color), meter-scaled UVs and packed assets. Source: Poly Haven CC0, Powered by Poly Haven. Texture and HDRI manifests include source URLs and SHA-256. EEVEE ray tracing is enabled, not a claim of Cycles path tracing. Three matching Alpha 8/11 frames plus one unpaired Alpha 11 frame show improved surface detail, but the landscape, light integration and foliage still require refinement. No new full video.

- Alpha 12–13: three layered mountains with ridged multiscale terrain, 49,825 vertices, photographic slope-blended rock/grass materials and six 2K maps. Initial peaks blocked the sky; Alpha 13 reduced elevations and added directional moonlight. Existing character geometry is preserved. Short-form draft retains ten beats in 41 seconds vs 60, with trim and moderate retiming. Actual draft edit differs from proposed EDL for clock proof and workshop search; use Alpha13_Actual_Edit_QA.json. A 2-second 60fps clip verifies native frame export, not natural-motion approval. Full draft is 20fps and silent; mobile proxy 240x426. No retention or audience data exists.
