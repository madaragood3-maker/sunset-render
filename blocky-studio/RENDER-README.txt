THE 3 AM KNOCK - ready to render (9:16, 720x960, 30 fps, 88.6 s, 41 shots, Arabic captions)

You need: Node.js 18+ (https://nodejs.org) and a computer with a normal graphics card.

1. Unzip this folder anywhere (a path without spaces is safest).
2. Open a terminal inside the folder and run:
       npm install
3. Render:
   Windows: double-click render.bat      Mac/Linux: bash render.sh
   (first run downloads a headless browser, about 130 MB; let it finish)
   The video appears at out/knock.mp4. Expected time on a PC with a GPU: roughly 7-15 minutes.
   If it is slow or the picture is black, change --gl=angle to --gl=swangle in the script.

Don't let the computer sleep while it renders.

What is inside: projects/knock/ (script, cast, story, words.json), public/audio/knock.wav (voice + sound effects, already mixed),
public/fonts/Cairo-ExtraBold.woff2 (Arabic captions, SIL OFL).
Caption timing note: words.json was built from the pauses in the recording (the speech model could not be downloaded in the
environment that prepared this), so a caption can be off by a fraction of a second. If you want it exact, run on your computer:
   python -m venv .venv ; .venv/bin/python -m pip install -r requirements.txt
   (then edit scripts/align.py: language="en" -> language="ar" and run it, then build-video.ts and mix_audio.py again)
