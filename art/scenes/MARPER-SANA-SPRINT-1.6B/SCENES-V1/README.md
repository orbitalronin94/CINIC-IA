# MarperWorld — Sana Sprint 1.6B — Four Canon Scenes

- Status: success
- Images: 4/4
- Resolution: 512x768 (portrait 2:3)
- Steps: 2
- Guidance: 4.5
- Runtime: 243.9s

## Human visual audit

Reviewed by the project owner on 2026-12-04.

| Scene | Decision | Dataset handling |
|---|---|---|
| `scene_01_four_testimonies.png` — The Abbey of Four Testimonies | APPROVED | Positive candidate; eligible for curated training after normal dataset checks |
| `scene_02_hades_burned_kingdom.png` — Hades, the King Who Burned His Own Kingdom | REJECTED | Exclude from positive training set; retain only in the rejected/audit archive |
| `scene_03_corrupted_saints.png` — The Procession of the Corrupted Saints | APPROVED | Positive candidate; eligible for curated training after normal dataset checks |
| `scene_04_hunter_wooden_child.png` — The Hunter and the Wooden Child | REJECTED | Exclude from positive training set; retain only in the rejected/audit archive |

Approval is a visual-curation decision, not an automatic addition to the training manifest. Rejected images are not to be used as positive examples or automatically treated as hard-negative training data.
