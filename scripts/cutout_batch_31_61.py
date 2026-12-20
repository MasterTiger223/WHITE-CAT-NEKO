# -*- coding: utf-8 -*-
"""Step 2：31-61 底图 → 抠米黄底 → 缩 512×512 → 输出 RGBA 透明 PNG。
（参数与 01-30 完全相同：tol=10、8 点采背景、1px alpha=200、premultiplied LANCZOS）
"""
import io
import os
import re
import sys
from collections import deque

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

import numpy as np
from PIL import Image

ROOT = r"<COMFYUI_OUTPUT>\1、5070\1、资产\0、项目\表情包\1、白色猫娘NEKO"
IN_DIR = os.path.join(ROOT, "0、20261212_白色猫娘（底图）")
OUT_DIR = os.path.join(ROOT, "1、20261218_白色猫娘NEKO（透明底512-512）")
SIZE = 512
TOL = 10.0


def sample_bg(a):
    h, w, _ = a.shape
    pts = [a[0, 0], a[0, w - 1], a[h - 1, 0], a[h - 1, w - 1],
           a[0, w // 2], a[h // 2, 0], a[h // 2, w - 1], a[h - 1, w // 2]]
    return np.median(np.array(pts, dtype=np.float32), axis=0)


def flood_bg(d, tol):
    h, w = d.shape
    vis = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if d[y, x] < tol and not vis[y, x]:
                vis[y, x] = True
                q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if d[y, x] < tol and not vis[y, x]:
                vis[y, x] = True
                q.append((y, x))
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and not vis[ny, nx] and d[ny, nx] < tol:
                vis[ny, nx] = True
                q.append((ny, nx))
    return vis


def cutout(a, tol=TOL):
    h, w, _ = a.shape
    bg = sample_bg(a)
    d = np.sqrt(((a - bg) ** 2).sum(axis=2))
    bgmask = flood_bg(d, tol)

    alpha = np.where(bgmask, 0, 255).astype(np.uint8)
    fg = alpha > 0
    pad = np.pad(bgmask, 1, mode="edge")
    nb_bg = pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:]
    edge = fg & nb_bg
    alpha = np.where(edge, 200, alpha).astype(np.uint8)

    return np.dstack([a.astype(np.uint8), alpha])


def resize_rgba(rgba, size):
    arr = rgba.astype(np.float32)
    a = arr[:, :, 3:4] / 255.0
    prem = arr.copy()
    prem[:, :, :3] *= a
    pim = Image.fromarray(prem.clip(0, 255).astype(np.uint8), "RGBA")
    pim = pim.resize((size, size), Image.LANCZOS)
    out = np.array(pim).astype(np.float32)
    a2 = out[:, :, 3:4] / 255.0
    rgb = np.divide(out[:, :, :3], np.maximum(a2, 1e-6))
    out[:, :, :3] = rgb
    return np.clip(out, 0, 255).astype(np.uint8)


def main():
    files = sorted(f for f in os.listdir(IN_DIR)
                   if f.lower().endswith(".png") and re.match(r"^(3[1-9]|[4-6][0-9])", f))
    print("待处理:", len(files))
    ok = 0
    for f in files:
        src = os.path.join(IN_DIR, f)
        dst = os.path.join(OUT_DIR, f)
        try:
            im = Image.open(src).convert("RGB")
            a = np.asarray(im).astype(np.float32)
            out = resize_rgba(cutout(a), SIZE)
            Image.fromarray(out, "RGBA").save(dst, optimize=True)
            ok += 1
            print("  %-18s 透明 %.0f%%" % (f, (out[:, :, 3] == 0).mean() * 100), flush=True)
        except Exception as e:
            print("  失败:", f, str(e)[:120], flush=True)
    print("完成 %d / %d" % (ok, len(files)))


if __name__ == "__main__":
    main()
