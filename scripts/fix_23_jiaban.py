# -*- coding: utf-8 -*-
"""修 23_jiaban 右侧闪黑点：抠图 alpha 与「原图 mask」求并集。
23 底图带浅粉格纹背景（设计元素），H3 动画时格纹边缘被阈值抠出细碎孔洞 → 闪黑点。
并集 = 抠图 alpha ∪ 原 512 PNG 的 alpha → 格纹完整。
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
NAME = "23_jiaban"
MP4 = os.path.join(ROOT, "3、20261218_白色猫娘NEKO（240-240）MiniMaxH3，MP4版", NAME + ".mp4")
MASK_PNG = os.path.join(ROOT, "1、20261218_白色猫娘NEKO（透明底512-512）", NAME + ".png")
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
    return ~vis          # foreground bool


tmp = tempfile.mkdtemp(prefix="fix23_")
subprocess.run([FFMPEG, "-y", "-v", "error", "-i", MP4,
                "-vf", "fps=24,scale=240:240:flags=lanczos",
                os.path.join(tmp, "f_%03d.png")], check=False)
files = sorted(f for f in os.listdir(tmp) if f.endswith(".png"))
print("抽帧", len(files))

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
print("start", start)
files = files[start:]

m = Image.open(MASK_PNG).convert("RGBA").resize((240, 240), Image.LANCZOS)
mask = (np.array(m)[:, :, 3] > 100)

frames_rgba = []
cov = []
for f in files:
    im = Image.open(os.path.join(tmp, f)).convert("RGB")
    fg = cut(im)
    cov.append(fg.mean())
    frames_rgba.append((np.array(im), fg))

med = float(np.median(cov))
for i, c in enumerate(cov):
    if c < med * 0.8:
        im = Image.open(os.path.join(tmp, files[i])).convert("RGB")
        for tol in (15, 10, 6):
            fg = cut(im, tol)
            if fg.mean() > med * 0.8:
                break
        arr = np.array(im)
        frames_rgba[i] = (arr, fg)
        print("  兜底 帧", i)

# 并集 mask
for i in range(len(frames_rgba)):
    arr, fg = frames_rgba[i]
    fg = fg | mask
    frames_rgba[i] = (arr, fg)

# 量化 & save
def to_rgba(arr, fg):
    a = np.where(fg, 255, 0).astype(np.uint8)
    # 边缘 1px 190
    pad = np.pad(~fg, 1, mode="edge")
    nb = pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:]
    edge = fg & nb
    a = np.where(edge, 190, a).astype(np.uint8)
    return Image.fromarray(np.dstack([arr, a]), "RGBA")

rgba = [to_rgba(*fr) for fr in frames_rgba]
q0 = rgba[0].convert("RGB").quantize(colors=255, method=Image.MEDIANCUT, dither=Image.NONE)
pal = q0.getpalette()[:255 * 3] + [0, 0, 0]
qf = []
for im in rgba:
    q = im.convert("RGB").quantize(palette=q0, dither=Image.NONE)
    arr = np.array(q)
    arr[np.array(im)[:, :, 3] < 128] = 255
    q2 = Image.fromarray(arr, "P")
    q2.putpalette(pal)
    qf.append(q2)

qf[0].save(OUT, save_all=True, append_images=qf[1:],
           duration=40, loop=0, transparency=255, background=255,
           disposal=2, optimize=False)
print("已写:", OUT, round(os.path.getsize(OUT) / 1024), "KB", len(qf), "帧")
