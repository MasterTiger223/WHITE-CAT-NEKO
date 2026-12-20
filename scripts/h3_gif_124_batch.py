# -*- coding: utf-8 -*-
"""批量 124 帧（24fps）GIF：30 张全部重出。
auto 抠图：四角<100 → 阈值法；否则 mask。
输出到 ..\1、白色猫娘NEKO\124帧\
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
PNG_DIR = os.path.join(ROOT, "20261218_白色猫娘NEKO（微信表情包版240-240）")
MP4_DIR = os.path.join(ROOT, "2、20261218_白色猫娘NEKO（240-240）MiniMaxH3，MP4版")
OUT_DIR = os.path.join(ROOT, "124帧")
THR = 70


def cut_threshold(im):
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    h, w, _ = a.shape
    lum = a.mean(axis=2)
    dark = lum < THR
    vis = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if dark[y, x] and not vis[y, x]:
                vis[y, x] = True; q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if dark[y, x] and not vis[y, x]:
                vis[y, x] = True; q.append((y, x))
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and not vis[ny, nx] and dark[ny, nx]:
                vis[ny, nx] = True; q.append((ny, nx))
    alpha = np.where(vis, 0, 255).astype(np.uint8)
    pad = np.pad(vis, 1, mode="edge")
    nb = pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:]
    edge = (~vis) & nb
    alpha = np.where(edge, 190, alpha).astype(np.uint8)
    return np.dstack([a.astype(np.uint8), alpha])


def build(name):
    mp4 = os.path.join(MP4_DIR, name + ".mp4")
    mask_png = os.path.join(PNG_DIR, name + ".png")
    out_gif = os.path.join(OUT_DIR, name + ".gif")

    m = Image.open(mask_png).convert("RGBA")
    mask = (np.array(m)[:, :, 3] > 100).astype(np.uint8) * 255

    tmp = tempfile.mkdtemp(prefix="h3f24_")
    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", mp4,
                    "-vf", "fps=24,scale=240:240:flags=lanczos",
                    os.path.join(tmp, "f_%03d.png")], check=False)
    files = sorted(f for f in os.listdir(tmp) if f.endswith(".png"))
    if not files:
        return None, None, {"thr": 0, "mask": 0}

    rgba = []
    used = {"thr": 0, "mask": 0}
    for f in files:
        im = Image.open(os.path.join(tmp, f)).convert("RGB")
        lum = np.asarray(im).astype(np.float32).mean(axis=2)
        corners = [lum[0, 0], lum[0, -1], lum[-1, 0], lum[-1, -1]]
        if max(corners) < 100:
            rgba.append(Image.fromarray(cut_threshold(im), "RGBA"))
            used["thr"] += 1
        else:
            rgba.append(Image.fromarray(np.dstack([np.array(im), mask]), "RGBA"))
            used["mask"] += 1

    q0 = rgba[0].convert("RGB").quantize(colors=255, method=Image.MEDIANCUT, dither=Image.NONE)
    pal = q0.getpalette()[:255 * 3] + [0, 0, 0]
    frames = []
    for im in rgba:
        q = im.convert("RGB").quantize(palette=q0, dither=Image.NONE)
        arr = np.array(q)
        arr[np.array(im)[:, :, 3] < 128] = 255
        q2 = Image.fromarray(arr, "P")
        q2.putpalette(pal)
        frames.append(q2)

    frames[0].save(out_gif, save_all=True, append_images=frames[1:],
                   duration=40, loop=0, transparency=255, background=255,
                   disposal=2, optimize=False)
    os.remove  # noqa
    return os.path.getsize(out_gif) / 1024, len(frames), used


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    names = sorted(f[:-4] for f in os.listdir(MP4_DIR) if f.endswith(".mp4"))
    print("mp4:", len(names))
    ok = 0
    tot = 0
    for i, name in enumerate(names, 1):
        try:
            kb, nf, used = build(name)
            if kb is None:
                print("  [%d/%d] %s 抽帧失败" % (i, len(names), name), flush=True)
                continue
            ok += 1
            tot += kb
            if i % 5 == 0 or i == len(names):
                print("  %d/%d 完成  最近: %s %.0f KB %d 帧" % (ok, len(names), name, kb, nf), flush=True)
        except Exception as e:
            print("  [%d/%d] %s 失败: %s" % (i, len(names), name, str(e)[:120]), flush=True)
    print("=== 完成 %d/%d  %.1f MB ===" % (ok, len(names), tot / 1024))


if __name__ == "__main__":
    main()
