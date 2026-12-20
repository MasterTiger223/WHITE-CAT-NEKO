# -*- coding: utf-8 -*-
"""修 57_zaoan：剪渐变判据从「左上角」改成「边框中位亮度」。
57 左上角有太阳 → 角亮得快 → 之前剪早了，留下 2～3 帧还在渐亮的帧（开头闪一下）。
"""
import io
import os
import subprocess
import sys
import tempfile
from collections import deque

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

import numpy as np
from PIL import Image

FFMPEG = r"<TELA_ROOT>\bin\ffmpeg.exe"
ROOT = r"<COMFYUI_OUTPUT>\1、5070\1、资产\0、项目\表情包\1、白色猫娘NEKO"
NAME = "57_zaoan"
MP4 = os.path.join(ROOT, "3、20261218_白色猫娘NEKO（240-240）MiniMaxH3，MP4版", NAME + ".mp4")
OUT = os.path.join(ROOT, "4、20261218_白色猫娘NEKO（240-240）124帧MiniMaxH3，GIF版", NAME + ".gif")


def cut(im, tol=30):
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    h, w, _ = a.shape
    corners = np.array([a[0, 0], a[0, -1], a[-1, 0], a[-1, -1]])
    bg = np.median(corners, axis=0)
    d = np.sqrt(((a - bg) ** 2).sum(axis=2))
    bgm = d < tol
    vis = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if bgm[y, x] and not vis[y, x]:
                vis[y, x] = True; q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if bgm[y, x] and not vis[y, x]:
                vis[y, x] = True; q.append((y, x))
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and not vis[ny, nx] and bgm[ny, nx]:
                vis[ny, nx] = True; q.append((ny, nx))
    alpha = np.where(vis, 0, 255).astype(np.uint8)
    pad = np.pad(vis, 1, mode="edge")
    nb = pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:]
    edge = (~vis) & nb
    alpha = np.where(edge, 190, alpha).astype(np.uint8)
    return np.dstack([a.astype(np.uint8), alpha])


tmp = tempfile.mkdtemp(prefix="fix57_")
subprocess.run([FFMPEG, "-y", "-v", "error", "-i", MP4,
                "-vf", "fps=24,scale=240:240:flags=lanczos",
                os.path.join(tmp, "f_%03d.png")], check=False)
files = sorted(f for f in os.listdir(tmp) if f.endswith(".png"))
print("抽帧", len(files))

# ── 剪渐变：用「边框中位亮度」，不用左上角 ──
meds = []
for f in files:
    a = np.asarray(Image.open(os.path.join(tmp, f)).convert("RGB")).astype(np.float32).mean(axis=2)
    border = np.concatenate([a[0, :], a[-1, :], a[:, 0], a[:, -1]])
    meds.append(float(np.median(border)))
final = float(np.median(meds[-10:]))
start = 0
for i, v in enumerate(meds):
    if v >= final * 0.95:
        start = i
        break
print("final %.0f, start %d （旧的角判据是 43）" % (final, start))
files = files[start:]

cutouts = []
for f in files:
    cutouts.append(cut(Image.open(os.path.join(tmp, f)).convert("RGB")))
cov = [(c[:, :, 3] > 0).mean() for c in cutouts]
med = float(np.median(cov))
bad = [i for i, c in enumerate(cov) if c < med * 0.8]
for i in bad:
    im = Image.open(os.path.join(tmp, files[i])).convert("RGB")
    for tol in (15, 10, 6):
        out = cut(im, tol)
        if (out[:, :, 3] > 0).mean() > med * 0.8:
            break
    cutouts[i] = out
    print("  兜底 帧%d tol%d" % (i, tol))

q0 = Image.fromarray(cutouts[0]).convert("RGB").quantize(colors=255, method=Image.MEDIANCUT, dither=Image.NONE)
pal = q0.getpalette()[:255 * 3] + [0, 0, 0]
frames = []
for c in cutouts:
    im = Image.fromarray(c, "RGBA")
    q = im.convert("RGB").quantize(palette=q0, dither=Image.NONE)
    arr = np.array(q)
    arr[np.array(im)[:, :, 3] < 128] = 255
    q2 = Image.fromarray(arr, "P")
    q2.putpalette(pal)
    frames.append(q2)

frames[0].save(OUT, save_all=True, append_images=frames[1:],
               duration=40, loop=0, transparency=255, background=255,
               disposal=2, optimize=False)
print("已写:", OUT, round(os.path.getsize(OUT) / 1024), "KB", len(frames), "帧")
