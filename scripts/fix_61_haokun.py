# -*- coding: utf-8 -*-
"""修 61_haokun：抠图 tol=30 会把白头发当背景吃掉（4 帧）。
做法：先按 tol=30 抠，覆盖率 < 中位×0.8 的帧改用 tol=15 重抠。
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
NAME = "61_haokun"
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


tmp = tempfile.mkdtemp(prefix="fix61_")
subprocess.run([FFMPEG, "-y", "-v", "error", "-i", MP4,
                "-vf", "fps=24,scale=240:240:flags=lanczos",
                os.path.join(tmp, "f_%03d.png")], check=False)
files = sorted(f for f in os.listdir(tmp) if f.endswith(".png"))
print("抽帧", len(files))

# 剪开头渐变
cor = []
for f in files:
    a = np.asarray(Image.open(os.path.join(tmp, f)).convert("RGB")).astype(np.float32)
    cor.append(float(a.mean(axis=2)[0, 0]))
final = float(np.median(cor[-10:]))
start = 0
if final > 60:
    for i, v in enumerate(cor):
        if v >= final * 0.95:
            start = i
            break
print("剪掉前 %d 帧" % start)
files = files[start:]

frames_rgba = []
cov = []
for f in files:
    im = Image.open(os.path.join(tmp, f)).convert("RGB")
    out = cut(im, 30)
    frames_rgba.append(out)
    cov.append((out[:, :, 3] > 0).mean())

med = float(np.median(cov))
low = [i for i, c in enumerate(cov) if c < med * 0.8]
print("低覆盖帧:", low, " 中位 %.1f%%" % (med * 100))

for i in low:
    im = Image.open(os.path.join(tmp, files[i])).convert("RGB")
    out = cut(im, 15)
    c = (out[:, :, 3] > 0).mean()
    if c < med * 0.8:
        out = cut(im, 10)
        c = (out[:, :, 3] > 0).mean()
    frames_rgba[i] = out
    print("  帧%d 重抠 tol=15 → 覆盖 %.1f%%" % (i, c * 100))

# 量化 + GIF（同批量）
q0 = Image.fromarray(frames_rgba[0]).convert("RGB").quantize(colors=255, method=Image.MEDIANCUT, dither=Image.NONE)
pal = q0.getpalette()[:255 * 3] + [0, 0, 0]
qframes = []
for out in frames_rgba:
    im = Image.fromarray(out, "RGBA")
    q = im.convert("RGB").quantize(palette=q0, dither=Image.NONE)
    arr = np.array(q)
    arr[np.array(im)[:, :, 3] < 128] = 255
    q2 = Image.fromarray(arr, "P")
    q2.putpalette(pal)
    qframes.append(q2)

qframes[0].save(OUT, save_all=True, append_images=qframes[1:],
                duration=40, loop=0, transparency=255, background=255,
                disposal=2, optimize=False)
print("已写:", OUT, round(os.path.getsize(OUT) / 1024), "KB", len(qframes), "帧")
