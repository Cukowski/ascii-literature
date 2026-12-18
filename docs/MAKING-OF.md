# Making a short film with 7,200 characters

A five-minute recording plan for Dev with Sel. Open the project in VS Code and use a terminal beside the editor. The widescreen insert is ready to drop into the edit.

~~~bash
python studio.py render lab --silent -o inside-the-engine.mp4
python studio.py frame platform --time 12
python studio.py frame duty --time 9.5
~~~

## 0:00 to 0:25 | Start with the dragon

Show the knight shouting for the princess. Cut to the dragon's dry reply. Freeze at the word "left" and switch to the plain-text frame in VS Code.

Try opening with this line.

> "If I delete one character in this file, the dragon loses an eye. Let me show you where it is."

## 0:25 to 1:15 | What a cell stores

Open ink/grid.py and show put(). An at sign is the number 64. One array stores that number. The second stores its color. A portrait frame contains 90 times 80 cells. Open the TXT and PNG from the same timestamp side by side. Use the first five seconds of the lab clip to show ink being added.

## 1:15 to 2:05 | Change one expression live

Open stories/starter.py. At five seconds the traveler looks surprised. Render the frame once. Replace "surprise" with "worried" and save a second version.

~~~bash
python studio.py frame starter --time 5 -o before.png
python studio.py frame starter --time 5 -o after.png
~~~

Follow the expression into ink/actors.py. Show the eyebrow strings, then play the middle five seconds of the lab clip. For the opening payoff, find the at sign in head() inside ink/dragon.py. Temporarily replace it with a space and render the same dragon frame. Restore the original afterward.

## 2:05 to 3:00 | Why feet slide

Play the last six seconds of the lab clip. Point out the changing value of x. The leg pose uses sin(phase) with phase tied to distance. Try a constant phase and the traveler glides across the ground. Restore phase=x*0.4. This is a simple stylized gait, with room for better foot locking.

## 3:00 to 4:10 | Let a friend operate the face

Record one line as the Dragon. Ask your friend to pause halfway through. Download the role ZIP, put it in recordings/duty/ and render the short excerpt below. Show how the recording's volume opens and closes the jaw.

~~~bash
python studio.py render duty --start 4 --end 6.4 -o voice-test.mp4
~~~

## 4:10 to 5:00 | Show the export

Trace frame() to render() to the FFmpeg pipe. Each drawing lasts two frames. Finish with the flight over the sea. Invite viewers to contribute a new expression, a small scene or a different walk. Credit your performers and describe the AI assistance used for the initial code and example stories.
