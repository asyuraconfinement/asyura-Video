"""Cut the behind-the-scenes B-roll into short, muted 1080x1920 / 24 fps clips.

Sources are the files in the Drive folder "Behind the scenes" (phone 4K 60 fps,
DJI 1080x1920 24 fps, DJI Mimo 10-bit 60 fps). Each is trimmed to the window
used in the edit, scaled to cover 9:16, and encoded with a keyframe every
second so HyperFrames seeks cleanly.

Usage: python3 tools/prep_broll.py <behind-the-scenes dir> <out dir>
"""
import os
import subprocess
import sys

# name: (source file, in seconds, length seconds, what it shows)
CLIPS = {
    "hug": ("IMG_9512.MOV", 12.4, 2.8, "Puan Edlin hugs the CL at the door, in tears"),
    "cl-walk": ("dji_192233.MOV", 0.0, 3.2, "Puan Edlin walking with the CL"),
    "products": ("mimo_112628.mp4", 6.3, 2.8, "Asyura confinement set: herbs, Rempah Tangas, bengkung"),
    "husband": ("dji_192206.MOV", 22.4, 3.4, "Puan Edlin with her husband"),
    "herbs": ("mimo_135222.mp4", 0.8, 3.0, "Herbal bath water boiling"),
    "treatment": ("mimo_121912.mp4", 2.8, 3.0, "CL's hands doing the treatment"),
    "chat": ("IMG_9479.MOV", 13.8, 3.2, "Puan Edlin chatting with the CL and Asyura staff"),
}
PHOTOS = {"photo-hug": ("IMG_9504.HEIC", "Puan Edlin cheek to cheek with the CL")}


def main(src_dir, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    for name, (f, start, dur, _) in CLIPS.items():
        subprocess.run([
            "ffmpeg", "-v", "error", "-y", "-ss", str(start), "-t", str(dur), "-i", os.path.join(src_dir, f),
            "-an", "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=24,format=yuv420p",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-g", "24",
            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
            "-movflags", "+faststart", os.path.join(out_dir, f"{name}.mp4"),
        ], check=True)
        print("clip", name)
    # Photos are HEIC: decode with pillow-heif.
    from PIL import Image, ImageOps
    import pillow_heif
    pillow_heif.register_heif_opener()
    for name, (f, _) in PHOTOS.items():
        im = ImageOps.exif_transpose(Image.open(os.path.join(src_dir, f))).convert("RGB")
        im.thumbnail((1440, 1920 * 2))
        im.save(os.path.join(out_dir, f"{name}.jpg"), quality=90)
        print("photo", name, im.size)


if __name__ == "__main__":
    main(*sys.argv[1:3])
