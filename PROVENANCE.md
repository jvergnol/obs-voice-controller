# Provenance

The prior `~/Proyectos/obs-voice-control` application predates this portfolio. Its files were inspected and its working code was adapted into this repository; the source project was not modified. The following behavior and code paths were carried forward:

- `server.py:normalize`: NFD Unicode decomposition and removal of combining marks were copied into `commands.normalize`; lowercasing was changed to case-folding.
- `server.py:command`: Spanish level words and digits, `nivel máximo`, `activar estrella`, `activando estrella`, `quitar estrella`, `reiniciar estrellas`, `misión completada`, clamping levels to 0–5 and clearing completion on a level change were moved into the YAML command map, parser and state processor. The original state keys `level`, `done`, and `seq` correspond to `level`, `done`, and `revision`.
- `server.py:voice`: the Vosk model and `KaldiRecognizer`, sounddevice `RawInputStream`, bounded queue, nonblocking callback and dispatch of final recognized text were adapted into `voice.listen`. Device selection is now explicit, the loop can stop, and capture failures are logged.

The FastAPI/WebSocket transport, command cooldown, configuration loader, English commands, diagnostics page, original CSS/text graphics, tests and packaging were developed for this portfolio. Unlike the old polling interface, the new browser receives state over WebSockets. The completion state displays a "Mission complete!" alert on the overlay.

Original models, recordings, graphics, HTML, environments and archives are not included. The original files contain machine-specific settings and are not retained as an executable snapshot; they remain available in the unchanged source project.
