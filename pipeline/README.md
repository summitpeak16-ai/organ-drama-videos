# Organ Drama pipeline

Daily 35-40s vertical health Shorts. Two characters talk: a gentle male organ (ElevenLabs "Chris Lue", voice_id dMAZaYG6mMYKX8gr3V9M) and a young female visitor character (ElevenLabs "Candy", voice_id Nggzl2QAXh3OijoXD116).

Setup in a fresh workspace (run from a working folder, e.g. /home/claude/od):
- `pip install --break-system-packages pycairo faster-whisper opencv-python-headless scipy soundfile kokoro-onnx`
- copy `pipeline/*.py` and the episode JSON into the working folder; copy `pipeline/sfx/*.wav` to `hf/` (render_bf.py reads `hf/sfx_<name>.wav`).

Per episode:
1. Write `ep_<slug>.json` (same shape as ep_brainfreeze.json: lines with id/scene/who/text, fix, keywords). who = "stomach" for the male voice, "acid" for the female voice. Scenes for render_bf.py: head / person / tips (adapt the scene functions to the new body part).
2. Generate one ElevenLabs take per voice (eleven_v4, generations_count 1, lines as paragraphs), download both via creative_get_generations full_res_url (elevenlabsusercontent.com is allow-listed).
3. `OD_BUILD=<dir> OD_GAP=0.2 OD_SGAP=0.3 OD_TAIL=1.5 OD_MAXP=0.25 python3 audio2.py ep_<slug>.json ext female.mp3 male.mp3 auto` (OD_SPEED=1.1 if it runs over 40 s).
4. `OD_BUILD=<dir> python3 render_bf.py still 1 5 10` to check frames, then `OD_BUILD=<dir> python3 render_bf.py all out.mp4`.
5. Commit the MP4 to `episodes/epNN-<slug>.mp4`, push, import into vidIQ with the raw.githubusercontent.com URL, draft the YouTube post (SummitPeak, UC-k6-ey_jcCt2hKH0tfqYqA, category 27, public, publishAt 12:00 PM America/Los_Angeles).

Rules: max 40 s; sound effects only for on-screen movement, never on cuts; few cuts; accurate, standard health advice with an "education only, not medical advice" line in the description.
