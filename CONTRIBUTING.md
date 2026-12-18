# Contributing to ASCII Literature

Small changes are welcome. A single eyebrow can change the meaning of a scene.

## Try a change

1. Follow [First render](README.md#first-render), then create a branch.
2. Start a story with `python studio.py new my_story`, or pick a drawing function in [ink/actors.py](ink/actors.py). Keep the engine independent of any one story.
3. Render a still and a short excerpt around the change. Check the text version with wrapping turned off. Verify the expressions and captions at phone size.
4. Test engine changes with the starter template or a small synthetic example. For recorder changes, run `python studio.py booth starter` and open `export/starter-booth.html`.
5. In your pull request, describe the change and include a command with the exact timestamp a reviewer should try.

## Check the work

~~~bash
python -m unittest discover -s tests -v
git diff --check
git status --short
~~~

Install FFmpeg to run the ZIP import test. The tests use short synthetic tones and do not require a microphone. For animation, use the film clock and a seeded random generator so the same frame can be rendered twice. Keep on-screen characters in the printable ASCII range.

## Before sharing

Use original material or assets you have permission to share. Keep story projects, scripts, generated recorders, recordings and exports local. Avoid force-adding ignored files. Confirm the staged file list with `git diff --cached --name-only`. The two bundled fonts have their own notices in [fonts](fonts/).
