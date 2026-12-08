# KADR Media Engine

## Implemented in Mini App
FFmpeg trim, aspect ratio, MP4 rendering, 8 color presets plus original, 10 effect presets plus none, 4 title modes, 3 title positions, 5 audio modes, 3 rule-based director presets, basic CSV analytics. The owner-only Telegram authentication remains required for server rendering. Individual new filters were tested on a separate FFmpeg 7.1.5 installation; deployed end-to-end validation is outstanding.

## Verified repositories — candidates, not installed
- https://github.com/SYSTRAN/faster-whisper — MIT; speech transcription, CPU int8 model, timestamped subtitles. Requires model weights, resource budget and language-quality tests.
- https://github.com/Breakthrough/PySceneDetect — BSD-3-Clause; scene boundaries, shot segmentation. Requires decoding and integration tests.
- https://github.com/AcademySoftwareFoundation/OpenTimelineIO — Apache-2.0; timeline interchange. Requires project schema and round-trip tests.
- https://github.com/FFmpeg/FFmpeg — existing rendering engine; review specific build configuration and LGPL/GPL obligations before redistribution.

## Next acceptance criteria
- Auto captions: real transcription with timestamps, editable SRT and burn-in.
- Auto director: scene detection and opt-in edit suggestions; no claim of AI until a model is actually connected.
- Dubbing: consent-based voice options, licensed model, translated captions and synchronization.
- Instagram: official Meta API OAuth and authorized professional-account insights only; no scraping, spam, or automated engagement. Content planning and analytics recommendations with user review. Current CSV analytics is independent of Meta.
- Photo/video restoration: exposure, color, noise and detail correction, without changing face identity or body proportions.
- Timeline: multi-clip transitions, audio layers, keyframes, preview, undo, project saving.
- Production: resource limits, temporary media deletion, tests, queue, observability and cost budget before enabling heavier models.

Open source licenses do not guarantee free hosting or free model weights. Do not copy proprietary packs or unlicensed LUTs/music.
