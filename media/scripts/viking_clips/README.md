# Viking clips

Scripted clips of the Viking client for the docs. No VM, no manual steps: Viking records itself.

1. Specs: `clips/*.yaml`, format in `SPEC.md` (`Viking.exe --demo --record`, Viking 1.2.157 and later).
2. Run (any session, no admin): `D:\src\git\nornir\venv\pyre314\Scripts\python.exe media\scripts\viking_clips\runner.py`
3. Viking path: `--viking <path>` or `$env:VIKING_EXE`, else Viking Test, else Viking (installed builds only from
   1.2.157; see `SPEC.md`).
4. Output: `D:\Docker\Data\connectomes-docs\media\viking-clips\` (webm, mp4, still, vtt per clip). The frames stay in
   the `--work` folder so they can be checked.
5. The runner prints manifest entries; merge them into `media\manifest.json` and attach files to the release.
6. Anonymous RC1 access only. Viking is killed if it overruns its timeout (an old build waits at the login window).
