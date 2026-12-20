# -*- coding: utf-8 -*-
"""Step 3：31-61 透明 512 → 240×240（H3 首帧 / 微信直发）。
premultiplied alpha + LANCZOS，跟 01-30 同一套。"""
import io
import os
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

import numpy as np
from PIL import Image

ROOT = r"<COMFYUI_OUTPUT>\1、5070\1、资产\0、项目\表情包\1、白色猫娘NEKO"
IN_DIR = os.path.join(ROOT, "1、20261218_白色猫娘NEKO（透明底512-512）")
OUT_DIR = os.path.join(ROOT, "2、20261218_白色猫娘NEKO（微信表情包版240-240）")
SIZE = 240

files = sorted(f for f in os.listdir(IN_DIR)
               if f.lower().endswith(".png") and re.match(r"^(3[1-9]|[4-6][0-9])", f))
print("待处理:", len(files))

ok = 0
for f in files:
    im = Image.open(os.path.join(IN_DIR, f)).convert("RGBA")
    arr = np.array(im).astype(np.float32)
    a = arr[:, :, 3:4] / 255.0
    prem = arr.copy()
    prem[:, :, :3] *= a
    pim = Image.fromarray(prem.clip(0, 255).astype(np.uint8), "RGBA").resize((SIZE, SIZE), Image.LANCZOS)
    out = np.array(pim).astype(np.float32)
    a2 = out[:, :, 3:4] / 255.0
    out[:, :, :3] = np.divide(out[:, :, :3], np.maximum(a2, 1e-6))
    out = np.clip(out, 0, 255).astype(np.uint8)
    Image.fromarray(out, "RGBA").save(os.path.join(OUT_DIR, f), optimize=True)
    ok += 1

print("完成 %d / %d" % (ok, len(files)))
print("目标目录文件数:", len(os.listdir(OUT_DIR)))
