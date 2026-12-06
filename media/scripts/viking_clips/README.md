# Viking clips

Scripted clips of the Viking client for the docs. No VM, no manual steps: Viking records itself.

1. Specs: `clips/*.yaml`, format in `SPEC.md` (draft for the Viking Client agent: `Viking.exe --demo --record`).
2. Run (any session, no admin): `D:\src\git\nornir\venv\pyre314\Scripts\python.exe media\scripts\viking_clips\runner.py`
3. Viking path: `$env:VIKING_EXE`, else `%LOCALAPPDATA%\Viking\current\Viking.exe`.
4. Output: `D:\Docker\Data\connectomes-docs\media\viking-clips\` (webm, mp4, still, vtt per clip).
5. The runner prints manifest entries; merge them into `media\manifest.json` and attach files to the release.
6. Anonymous RC1 access only. An old Viking without `--record` makes the runner stop with a clear message.
