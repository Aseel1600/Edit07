#!/usr/bin/env python3
"""
Build a cinematic product advert from Image 727.

Key rule respected: the T-shirt (product) is completely static.
This script never modifies/deforms the product pixels relative to the frame.
The only motion applied is a simulated camera dolly-out (crop + zoom) and a
subtle lighting/vignette shift on the whole frame.
"""
import os
import numpy as np
from PIL import Image, ImageFilter
import subprocess

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "Image727_source.png")
OUT = os.path.join(ROOT, "RAXE_NOTHING_Premium_Ad.mp4")

W, H = 1080, 1350            # 4:5 premium vertical, matches source ratio
FPS = 30
DUR = 8.0
NFRAMES = int(DUR * FPS)

# Source image
src_img = Image.open(SRC).convert("RGB")
SW, SH = src_img.size

# Focus point (logo area) and final framing centre, in relative coords
focus = np.array([0.548, 0.518])   # RAXE / NOTHING logo
center = np.array([0.500, 0.500])

Z_START = 2.35
Z_END = 1.00


def ease_in_out_sine(t):
    return -(np.cos(np.pi * t) - 1.0) / 2.0


def ease_in_out_cubic(t):
    if t < 0.5:
        return 4 * t * t * t
    return 1 - ((-2 * t + 2) ** 3) / 2.0


# Precompute vignette coordinate grid once (relative to output frame)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
nx = (xx / (W - 1)) * 2.0 - 1.0
ny = (yy / (H - 1)) * 2.0 - 1.0

# Light-point position path (relative coords) -> "moving lighting"
light_start = np.array([0.44, 0.60])
light_end = np.array([0.50, 0.44])


def build_frame(f):
    """f in [0,1], returns finished RGB frame as HxWx3 uint8."""
    # Hold briefly on the logo, then dolly out.
    held = np.clip((f - 0.045) / 0.955, 0.0, 1.0)
    p = ease_in_out_cubic(held)

    zoom = Z_START + (Z_END - Z_START) * p

    crop_w = SW / zoom
    crop_h = SH / zoom

    # Camera aim smoothly from logo toward the full product centre.
    fx = focus[0] + (center[0] - focus[0]) * p
    fy = focus[1] + (center[1] - focus[1]) * p

    x0 = fx * SW - crop_w / 2.0
    y0 = fy * SH - crop_h / 2.0
    x0 = np.clip(x0, 0, SW - crop_w)
    y0 = np.clip(y0, 0, SH - crop_h)
    box = (int(round(x0)), int(round(y0)),
           int(round(x0 + crop_w)), int(round(y0 + crop_h)))

    # Crop the ORIGINAL image (product pixels untouched) then resize.
    frame = src_img.crop(box).resize((W, H), Image.LANCZOS)
    frame = frame.filter(ImageFilter.UnsharpMask(radius=1.6, percent=68, threshold=3))
    arr = np.asarray(frame).astype(np.float32)

    # ---- Cinematic "lighting moves" (whole-frame, does not deform product) ----
    # Moving soft light + vignette.
    lx = (light_start[0] + (light_end[0] - light_start[0]) * p) * 2.0 - 1.0
    ly = (light_start[1] + (light_end[1] - light_start[1]) * p) * 2.0 - 1.0
    d = np.sqrt(((nx - lx) / 0.92) ** 2 + ((ny - ly) / 0.92) ** 2)
    glow = np.clip(1.0 - d, 0.0, 1.0) ** 2
    light_gain = 1.0 + 0.055 * glow          # gentle moving highlight

    # Subtle vignette deepening slightly as we pull back.
    dv = np.sqrt(nx * nx + (ny * 1.12) ** 2)
    vig_strength = 0.10 + 0.05 * p
    vig = 1.0 - vig_strength * np.clip((dv - 0.55) / 0.45, 0.0, 1.0) ** 1.7

    lum = light_gain * vig

    # Slow exposure ramp (very subtle).
    exposure = 0.985 + 0.015 * p
    arr = arr * lum[..., None] * exposure

    # Quick fade-in from black only (product stays fully visible at the end).
    fade_in = np.clip(f / 0.055, 0.0, 1.0)
    arr = arr * fade_in

    arr = np.clip(arr, 0, 255).astype(np.uint8)
    return arr


def encode(frames_iter):
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-profile:v", "high", "-level", "4.2",
        "-pix_fmt", "yuv420p", "-crf", "17",
        "-preset", "slow", "-movflags", "+faststart", OUT,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    for arr in frames_iter:
        proc.stdin.write(arr.tobytes())
    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        err = proc.stderr.read().decode("utf-8", "replace")
        raise RuntimeError(f"ffmpeg failed:\n{err[-4000:]}")


def main():
    frames = (build_frame(i / (NFRAMES - 1)) for i in range(NFRAMES))
    encode(frames)
    print("Wrote", OUT)

    # Also write a few sample stills for review.
    for idx, name in [(int(NFRAMES * 0.10), "frame_close"),
                      (int(NFRAMES * 0.5), "frame_mid"),
                      (NFRAMES - 1, "frame_full")]:
        os.makedirs(os.path.join(ROOT, "preview"), exist_ok=True)
        Image.fromarray(build_frame(idx / (NFRAMES - 1))).save(
            os.path.join(ROOT, "preview", f"{name}.png"))


if __name__ == "__main__":
    main()
