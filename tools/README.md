# Video tools
- `python3 beat.py` makes m1.wav (lo-fi) and m2.wav (upbeat), original royalty-free beats.
- `python3 render.py spec.json out.mp4` renders a 1080x1920 Reel (navy/teal brand) with the beat mixed in. Edit the "music" path in the spec to point at m1.wav or m2.wav.
- Spec format: see example-spec.json (Instagram, comment-keyword ending) and example-spec-tiktok.json (TikTok, website ending).
- Needs ffmpeg, Pillow, Montserrat + Inter fonts.
