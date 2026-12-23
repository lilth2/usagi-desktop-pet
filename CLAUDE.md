# Project guide

Existing PyQt5 Chiikawa pet. Preserve the application, local features, data compatibility and four verbatim core greetings. Do not restore retired AI chat or legacy art fallbacks.

- character_assets.py and resource/runtime/manifest.json: sole runtime identity and asset registry. Count is manifest driven.
- resource/originals and root JPG files: user originals, never overwrite or bundle.
- resource/cutouts: approved alpha extraction outputs; resource/animation_sources: current rigs.
- tools/prepare_resource_art.py and tools/bake_resource_animation.py: current registration and new-art mesh pipeline.
- assets/chiikawa/processed and costume.py: historical backups only. New pictures already wear hats; never overlay old hats or load old atlases.
- desktop_pet.py: native transparent/topmost pet, drag, bounded walking, independent image/text/bubble/scheduler state.
- care.py: offline idle clock and non-activating following bubble. schedule.py/settings_ui.py: local schedules and compatible settings.
- body_animation.py: new-source SHA validation, two-atlas LRU; body animation remains separate from whole-window effects.
- build.ps1 and packaging/: resource/runtime only; version1.0.2 outputs under deliverables/1.02-new-art; retain old installers.
- tests use isolated configuration. Never inspect or bundle personal settings, API keys or chat records.
- Run tests with .venv/Scripts/python -m unittest discover -s tests -v.
- Current verification is docs/resource-refresh/. Historical reports do not certify this version. macOS/hardware checks must be marked unverified if not actually executed.
