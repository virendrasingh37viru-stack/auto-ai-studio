import subprocess
import datetime

topics = [
    ("Amazing Space Facts",
     "Space is full of amazing mysteries. The Sun is a giant star. Light from the Sun takes about eight minutes to reach Earth."),
    ("Amazing Ocean Facts",
     "The ocean covers most of our planet. Scientists are still discovering new creatures in the deep sea."),
    ("Amazing Human Body",
     "The human brain controls many important functions. It helps us think, remember and move."),
    ("Amazing Earth Facts",
     "Earth is our home planet. It has liquid water and an atmosphere that supports life."),
    ("Amazing Moon Facts",
     "The Moon is Earth's natural satellite. It reflects sunlight and influences ocean tides.")
]

day = datetime.date.today().toordinal()
title, narration = topics[day % len(topics)]

open("title.txt", "w").write(title)
open("narration.txt", "w").write(narration)

print("Generating voice...")

subprocess.run([
    "espeak-ng",
    "-v", "en",
    "-s", "135",
    "-f", "narration.txt",
    "-w", "voice.wav"
], check=True)

print("Creating vertical video...")

subprocess.run([
    "ffmpeg",
    "-y",
    "-f", "lavfi",
    "-i", "color=c=0x142D4E:s=720x1280:r=24",
    "-i", "voice.wav",
    "-vf",
    "drawtext=textfile=title.txt:fontcolor=white:fontsize=45:x=(w-text_w)/2:y=(h-text_h)/2",
    "-c:v", "libx264",
    "-pix_fmt", "yuv420p",
    "-c:a", "aac",
"-shortest",
"output.mp4"
], check=True)
