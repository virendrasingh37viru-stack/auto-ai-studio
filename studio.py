import os
import subprocess
import urllib.request
import json
from datetime import date
from pathlib import Path

topics = [
    "Exploring the Mariana Trench",
    "How quantum computers work",
    "The secret life of trees",
    "Why octopuses are geniuses",
    "The mystery of dark matter"
]
topic = topics[date.today().toordinal() % len(topics)]

fallback = {
    "Exploring the Mariana Trench": "The Mariana Trench is the deepest place on Earth. It reaches nearly eleven thousand meters down. The pressure is immense, yet unique life forms thrive in total darkness.",
    "How quantum computers work": "Classical computers use bits, but quantum computers use qubits. Qubits can exist in multiple states at once, allowing them to solve complex problems exponentially faster.",
    "The secret life of trees": "Trees communicate and share nutrients through an underground fungal network. This system, often called the Wood Wide Web, helps older trees support younger saplings.",
    "Why octopuses are geniuses": "Octopuses have three hearts and blue blood. Two-thirds of their neurons are in their arms, enabling them to solve puzzles, use tools, and escape enclosures.",
    "The mystery of dark matter": "Dark matter makes up most of the universe's mass, yet it emits no light. Scientists detect it only through its gravitational pull on visible stars and galaxies."
}

narration = fallback[topic]
key = os.environ.get("GEMINI_API_KEY")

if key:
    try:
        model = "gemini-2.5-flash"
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        payload = {"contents": [{"parts": [{"text": f"Write one original, factual, engaging English YouTube Short narration about {topic}. 35 to 45 words, plain text only, no hashtags."}]}]}
        req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": key}, method="POST")
        with urllib.request.urlopen(req, timeout=35) as r:
            data = json.load(r)
        narration = data["candidates"][0]["content"]["parts"][0]["text"].strip()
    except Exception as e:
        print("Gemini fallback:", e)

Path("narration.txt").write_text(narration, encoding="utf-8")
Path("title.txt").write_text(topic, encoding="utf-8")

subprocess.run(["espeak-ng", "-v", "en", "-s", "145", "-f", "narration.txt", "-w", "voice.wav"], check=True)
subprocess.run(["ffmpeg", "-y", "-i", "voice.wav", "-af", "apad=pad_dur=1", "padded.wav"], check=True)
duration = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", "padded.wav"]))

font = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
import textwrap
lines = textwrap.wrap(narration, width=31)

filters = [f"drawtext=fontfile={font}:textfile=title.txt:fontcolor=white:fontsize=50:x=(w-text_w)/2:y=120"]
for i, line in enumerate(lines):
    p = Path(f"line{i}.txt")
    p.write_text(line, encoding="utf-8")
    filters.append(f"drawtext=fontfile={font}:textfile={p}:fontcolor=white:fontsize=32:x=(w-text_w)/2:y={480+i*55}")

subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", f"color=c=0x0a192f:s=720x1280:r=24:d={duration}", "-i", "padded.wav", "-vf", ",".join(filters), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", "-movflags", "+faststart", "output.mp4"], check=True)
print("SUCCESS: output.mp4 created")
