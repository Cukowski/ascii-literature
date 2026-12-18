# From a line of Python to a frame

## Drawing

Grid.ch is a NumPy byte array with shape (rows, columns). Grid.ink has an extra dimension for three RGB channels. The space byte is empty paper. Drawings use character codes 32 to 126. Ink moves with each character.

~~~python
g.text(3, 5, "waiting...", "ffd99b")
g.stamp(10, 10, [r"(\_/)", "(o.o)", '(")(")'], "ffbb6d")
g.stroke((4, 17), (56, 17), "83b8bb", "=")
~~~

The origin is the upper left. One row is twice the height of one column. Later strokes cover earlier ones. Spaces in stamp() are transparent by default. Pass solid=True when the background would otherwise show through the face or object. Use label() for larger printable captions.

The renderer caches one font mask per character. It looks up the mask using the cell's integer code, blends foreground ink with the page color and streams the frame to FFmpeg. It never needs a photograph. A frame at time t is independent of all earlier frames. This makes seeking and partial exports repeatable.

## Acting

Look at stories/starter.py first. The expression names are calm, worried, sad, angry, surprise, wry, smile, laugh and eyes_closed. Use gaze -1 for left, 0 for straight ahead and 1 for right. On close-ups, the face, hair, glasses, brows, eyes and mouth are separate layers. A mouth argument from 0 to 3 selects the opening. The smaller wide-shot faces simplify these to closed or speaking.

~~~python
from ink.actors import TRAVELER, portrait
from ink.grid import step


def reaction(g, u, ctx):
    mood = "worried" if u < 1.6 else "smile"
    portrait(
        g,
        42,
        27,
        TRAVELER,
        ctx.t,
        expression=mood,
        gaze=1,
        mouth=ctx.mouth("Traveler"),
        nod=step(u, 0.3, 0.9),
        hand=u > 2,
    )
~~~

The full-body poses include rest, wave, point, offer, case and sword. The phase parameter drives alternating legs and arm swing. Pass a multiple of the traveled distance. With direction=-1 the actor faces left. Set walk to zero as the actor comes to rest. The dragon rig has a hinged jaw, nose vapor, eye, tail and two articulated wings. See ink/dragon.py.

## Timing

A cue stores a unique ID, start and end times in seconds, a role, the exact dialogue and one performance note. Start is inclusive. End is exclusive. One speaking role is supported at a time. Shots can change in the middle of a line. The final 2.85 seconds are reserved for the series credit unless accent is None. Use the plain ASCII apostrophe in dialogue.

For a new portrait story, keep important action inside the central area of the first 54 rows. The title occupies the top for roughly three seconds. The speaker and captions appear below the scene. The remaining space helps keep captions clear of player controls. Always inspect the result in your intended player.

## Sound and export

Use --voices PATH to read one ZIP or another take folder. Use --no-foley for dialogue alone, --silent to remove the audio stream, and --no-captions to hide the dialogue text. The latter keeps the title and end credit. Excerpts snap to the nearest 1/12 second. A width must be even and divisible by the number of columns. Try 540 for fast portrait drafts and 960 for a lab draft.

The recorder stores short takes in the active page and creates WAV files and ZIPs locally. Use a recent desktop Chromium browser for the tested path. The Python side reads entries from the archive without extracting them. The current detector follows loudness. A cough or a fan can open a character's mouth, so use a quiet room and listen before exporting.

## Where to make changes

| File | Responsibility |
| --- | --- |
| ink/grid.py | Text cells, ink, clipping, geometric strokes and easing |
| ink/actors.py | Human features, costumes, gait and gestures |
| ink/dragon.py | Profile and flight poses |
| ink/timeline.py | Dialogue, shot selection, caption layout and performance |
| ink/raster.py | Glyph masks and RGB image output |
| ink/sound.py | Clip import, level detection and stereo mix |
| ink/booth.html and ink/booth.py | Browser microphone recorder and export |
| stories/noises.py | Optional sound effects |
| studio.py | Command line, scripts, frame capture and FFmpeg |

To refresh the combined recording sheet after changes, run the following from the repository root.

~~~bash
python -c "from studio import story; from ink.booth import build; build([story('platform'),story('duty')], 'ASCII-Literature-Recorder.html')"
~~~
