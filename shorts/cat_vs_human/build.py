#!/usr/bin/env python3
"""Assemble the 'Cat vs Human' viral short: 1080x1920@30, H.264+AAC (overlay captions)."""
import subprocess, sys

FF = subprocess.check_output(
    [sys.executable, "-c", "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())"],
    text=True).strip()

W, H, FPS = 1080, 1920, 30

# (image, duration_s, narration, lead_s, [caption pngs with fade-in start])
scenes = [
    ("s1_hook.png",     4.3, "n1.mp3", 0.5, [("caps/c1.png", 0.5)]),
    ("s2_boxing.png",   9.6, "n2.mp3", 0.4, [("caps/c2.png", 0.5)]),
    ("s3_standoff.png", 5.5, "n3.mp3", 0.5, [("caps/c3.png", 0.5)]),
    ("s4_attack.png",   4.0, "n4.mp3", 0.5, [("caps/c4.png", 0.5)]),
    ("s5_victory.png",  7.7, "n5.mp3", 0.4, [("caps/c5.png", 0.5)]),
    ("s6_outro.png",    6.3, "n6.mp3", 0.4, [("caps/c6a.png", 0.4), ("caps/c6b.png", 0.9)]),
]
CAP_INPUT_BASE = 13  # inputs 0-5 images, 6-11 vox, 12 sine, 13.. captions

def zoompan(i, D, mode):
    N = max(1, round(FPS * D))
    z = {"in": f"1+0.14*on/{N}", "punch": f"1+0.24*on/{N}", "out": f"1.16-0.16*on/{N}"}[mode]
    cx, cy = "iw/2-(iw/zoom)/2", "ih/2-(ih/zoom)/2"
    y = f"{cy}-60*on/{N}" if i == 3 else cy
    return f"z='{z}':x='{cx}':y='{y}':d=1:s={W}x{H}:fps={FPS}"

parts, vid_labels = [], []
t_start, delays = 0.0, []
cap_idx = CAP_INPUT_BASE
for i, (img, D, vox, lead, caps) in enumerate(scenes):
    parts.append(
        f"[{i}:v]scale=1340:2400:flags=lanczos,"
        f"zoompan={zoompan(i, D, ['in','out','in','punch','out','in'][i])},"
        f"eq=contrast=1.05:saturation=1.12,vignette=angle=PI/5,format=yuv420p[b{i}]")
    cur = f"b{i}"
    for j, (png, st) in enumerate(caps):
        parts.append(f"[{cap_idx}:v]format=rgba,fade=t=in:st={st}:d=0.3:alpha=1[cf{cap_idx}]")
        parts.append(f"[{cur}][cf{cap_idx}]overlay=0:0[o{i}_{j}]")
        cur = f"o{i}_{j}"
        cap_idx += 1
    fades = "fade=t=in:st=0:d=0.45" if i == 0 else f"fade=t=in:st=0:d=0.22,fade=t=out:st={D-0.22:.2f}:d=0.22"
    parts.append(f"[{cur}]{fades}[v{i}]")
    vid_labels.append(f"[v{i}]")
    delays.append((6 + i, int((t_start + lead) * 1000)))
    t_start += D
TOTAL = round(t_start, 2)
print(f"total video length: {TOTAL}s")

parts.append("".join(vid_labels) + f"concat=n={len(scenes)}:v=1:a=0[vout]")

amix_in = []
for idx, ms in delays:
    parts.append(f"[{idx}:a]adelay={ms}:all=1[na{idx}]")
    amix_in.append(f"[na{idx}]")
parts.append("[12:a]tremolo=f=1.8:d=0.75,lowpass=f=140,volume=0.11[drone]")
parts.append("".join(amix_in) + "[drone]amix=inputs=7:duration=longest:normalize=0,"
             f"loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=out:st={TOTAL-1.1:.2f}:d=1.1[aout]")

cmd = [FF, "-y"]
for img, D, *_ in [(s[0], s[1]) for s in scenes]:
    cmd += ["-loop", "1", "-framerate", str(FPS), "-t", str(D), "-i", f"scenes/{img}"]
for _, _, vox, *_ in [(s[0], s[1], s[2]) for s in scenes]:
    cmd += ["-i", f"vox/{vox}"]
cmd += ["-f", "lavfi", "-t", str(TOTAL), "-i", "sine=frequency=50:sample_rate=44100"]
for _, D, _, _, caps in scenes:
    for png, _ in caps:
        cmd += ["-loop", "1", "-framerate", str(FPS), "-t", str(D), "-i", png]
cmd += ["-filter_complex", ";".join(parts), "-map", "[vout]", "-map", "[aout]",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
        "-movflags", "+faststart", "-t", str(TOTAL), "cat_vs_human_SHORT.mp4"]
r = subprocess.run(cmd, cwd="/home/user/short", capture_output=True, text=True)
print("exit:", r.returncode)
print(r.stderr[-1200:])
sys.exit(r.returncode)
