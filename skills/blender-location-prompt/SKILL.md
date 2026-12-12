---
name: blender-location-prompt
description: Turn a place into a photoreal Blender walkthrough brief or a viewpoints-shot camera plan. Use for location prompts, Blender 換景、無人漫遊、分鏡計畫, or a bare place name in an ongoing scene change. Skip travel advice and ordinary geography questions.
---

# viewpoints-shot · Blender location prompt

Write a brief a crew can use without the chat. Start with the shape of the place. Bring the camera close enough to see how one part was made. Leave a trace of something that happened seconds ago.

## Read the request

- `$blender-location-prompt Bologna, just before the shutters go up` asks for the **brief alone**. Write in the user's language and script. Open directly with the location, limits of the set and visual intent. In Traditional Chinese, begin with 「使用 Blender，以照片級真實的質感，將……」 and complete the sentence.
- `$blender-location-prompt 九份老街，雨剛停，給我 30 秒的 viewpoints-shot 分鏡計畫` asks for a **plan**. For a plan or JSON, read [references/plan.md](references/plan.md) and produce one importable `shotplan.json`. Give both outputs if requested.
- A brief describes work for a future crew. Only start modelling or rendering on an explicit production request. Keep the user's latest creative constraints across revisions. On a change of place, rebuild the route and choose new details. Leave past music and unrelated delivery instructions behind.

## Find a route the camera can take

For a city, pick one recognisable stretch. For a building, include the approach. Follow a real threshold, change of grade or bend that hides and then reveals the subject. Mark a cut across disconnected sites. Ask a short question only if the place or a critical conflict cannot be resolved from context.

Start with supplied material. For real places, where research is available and allowed, use local names to compare maps or plans with dated photographs from different directions. Prefer the operator, local authority or designer. Match the requested era. Check what still stands, which face receives light and what blocks the view. Link the sources actually consulted beside the relevant claims in the brief.

Distinguish **observed facts**, **directorial choices** and **details to verify**. If working offline, identify the missing evidence and say how the crew can check it. Use visible exterior details when interiors are undocumented. Treat camera coordinates as staging estimates unless measured.

## Direct the walk

Write connected production instructions and a timed shot list. Use these defaults wherever the user left a choice open.

1. **Build in metres.** Connect the skyline or ridge to the ground under the lens. Model the subject, surroundings and important distant forms in true 3D. A street must hold up from a second angle. Give the close-up a scale reference, a joint or layer, wear, contact shadow and a foreground edge that moves against the background.
2. **Keep people out of frame**, including reflections, windows, vehicles, screens and posters. Let the site suggest a small event. In a staged fish market, a hose valve clicks shut. A last thread of water runs through a chipped tile joint and breaks at the drain. In wild terrain, follow a receding wave or grass recovering after a gust. Carry that timing, direction and sound across cuts.
3. **Name what catches the light.** Where plausible, let low warm light after rain skim a rough edge against cool shade. Identify the source, obstruction and reflected surface. Let puddles collect in low spots, vary lit windows by occupancy and build haze with distance. Preserve texture in highlights and shadow.
4. **Cover 60 seconds at 3840 × 2160 and 24 fps** (1,440 frames). Recalculate for other formats. Move from orientation through approach and close observation to a wider view with new meaning. For each uninterrupted time range, give camera height, lens, direction, parallax and the final reveal. Account for every frame once. Let local sound bridge cuts.

## Give the crew a test

Name one place-specific error that would reject the shot. Specify an unused reverse or side angle to expose false depth, missing surfaces or broken reflections. Ask for a reopenable Blender project, opening and detail frames, then a short motion test for collisions, flicker and continuity. Where independent reviewers are available, have them check geography, lighting and movement separately. Compare fixes from the same camera before the full render.

Request a packed editable project, finished film and change record with pending checks. Verify assets, frame count, dimensions, duration and sound at delivery.

Remove the place name mentally. If the walk could happen anywhere, replace a generic detail with a local relationship the crew can check. Report only work actually performed.
