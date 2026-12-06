# Dreamz release compliance gate

Initial review of upstream LICENSE-MIT, LICENSE-APACHE and NOTICE, 2026-12-06. Not a complete legal or dependency audit.

Preserve upstream copyright, licence files and NOTICE. Record modifications and maintain attribution. Do not imply upstream endorsement. No public binary release until restricted assets are replaced or redistribution permission is documented.

| Path identified in upstream NOTICE | Release requirement |
|---|---|
| frontend/apps/artcraft/app/public/resources/sound/ | Replace Nintendo sound effects with original or licensed audio |
| frontend/apps/artcraft/app/public/resources/memes/ | Remove or replace third-party images |
| frontend/apps/artcraft/app/public/resources/skybox/gray/ and skybox/night/ | Replace with original or licensed textures |
| frontend/apps/artcraft/app/public/resources/pose/Lumine Idle cycle.vmd | Replace or obtain permission |
| frontend/apps/artcraft/app/public/resources/characters_gif/ | Verify redistribution rights or replace |
| ArtCraft branding and native bundle icons | Replace without removing required copyright attribution |

Before removing assets, inventory references and preserve functionality. Audit dependencies, fonts, provider trademarks and backend terms separately. Verify packaging excludes restricted assets, preserve notices in distributed packages, and test all affected workflows. Existing QA artifacts may contain restricted assets: do not promote them as public downloads. No production release until these gates are satisfied.
