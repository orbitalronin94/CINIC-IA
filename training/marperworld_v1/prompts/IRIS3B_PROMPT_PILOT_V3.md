# Iris 3B — Prompt Pilot v3 (MarperWorld)

## Why this revision exists

The second 500-image campaign is still running. Its first 150 outputs repeatedly drifted toward character lineups, faction posters and pseudo-typography. This pilot is a corrective test specification for a *new* run; it does not alter or cancel the active campaign.

## Prompt construction rules

1. **Start with one visible physical event.** The first sentence must describe what is happening now, not the project, lore, faction description or image genre.
2. **One location only.** Choose one coherent place and keep all architecture, props and action inside it. Do not combine unrelated scene types.
3. **Three action roles maximum.** Give each a position, action and trajectory: attacker, defender, and an environmental/third-party complication. Avoid cast lists and character-focus labels.
4. **Describe a decisive instant.** Prefer a readable collision, rescue, interruption, escape, collapse or counterattack. State what each body is doing and what is moving.
5. **Camera serves the event.** Specify viewpoint, distance and direction of motion. The event should occupy most of the frame; architecture supports it rather than competing.
6. **Faction identity through visible evidence.** Use clothing construction, weapons, insignia and behavior. Name only the selected faction(s); avoid broad faction encyclopedias.
7. **Palette is local and motivated.** Tie emissive color to visible sources (vitrals, warning lamps, toxic plants, heated metal, flooded signs). Describe colored bounce on nearby materials. No global neon wash.
8. **Keep the prompt short and hierarchical.** Target 90–150 words before exclusions. Do not append long inventories of materials, lore, anatomy or ornamental details.
9. **No project metadata in the image prompt.** Never include “MARPERWORLD”, scene numbers, card language, title, logo or typography instructions that could become visible text.
10. **Style is explicit but compact.** Japanese seinen 2D anime illustration, confident ink linework, adult expressive faces, strong multi-level cel shading, painterly environmental detail, deep ink blacks, high chroma, hard directional light. No CGI or photorealism.

## Prompt skeleton

```text
At the instant [specific physical event], [attacker] [precise action and trajectory] while [defender] [precise counteraction]; [third role] [complication] in the same moment. The fight takes place entirely inside [one specific location], where [two or three environmental features] shape the movement and show visible damage. Viewpoint: [camera angle and distance]; the action crosses the frame [direction], with clear foreground, middle-ground and background separation. The [faction] identity is visible in [specific clothing/weapon/insignia details]. [Palette] light comes from [physical emissive sources] and reflects onto [nearby materials]. Japanese seinen 2D anime illustration, expressive adult anatomy, dynamic readable choreography, strong ink linework, layered cel shading, detailed painterly background, deep blacks and saturated color.
```

## Exclusion tail

Use a short negative prompt only: text, letters, logo, watermark, poster layout, lineup, character sheet, static portrait, passive posing, duplicated people, malformed anatomy, extra limbs, fused fingers, chibi, moe, CGI, 3D render, photorealism, washed-out color, global neon filter, excessive bloom.

## Pilot matrix (12 prompts)

Generate 12 images, not 500:
- 4 close/medium action frames with a single decisive clash.
- 4 wide action frames where environment changes the choreography.
- 4 scenes with a rescue, escape, interruption or collapsing structure rather than a duel.
- Cover at least 4 faction palettes and 6 distinct locations.
- Do not repeat the same camera angle more than twice.

## Acceptance gate

Review every image at full resolution. Score 0–5 independently for:
- Marper 2D seinen style fidelity
- legibility of the physical event
- composition and spatial continuity
- faction identity
- contrast and chroma
- believable integration of emissive light

A pilot passes only if at least 8/12 images clearly depict a specific event (not a poster/lineup), at least 6/12 meet the visual style standard, and no repeated pseudo-text/layout failure dominates. No image enters positive training data without individual full-resolution approval. If the pilot fails, revise the prompt structure or generation setup before scaling.
