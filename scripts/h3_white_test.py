# -*- coding: utf-8 -*-
"""试方案1：H3 背景改白 → 抠白。先跑 34_jiayou 一张。
"""
import io
import os
import subprocess
import sys
from collections import deque

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

import numpy as np
from PIL import Image

TELA = r"<TELA_ROOT>\bin\tela.exe"
FFMPEG = r"<TELA_ROOT>\bin\ffmpeg.exe"
ROOT = r"<COMFYUI_OUTPUT>\1、5070\1、资产\0、项目\表情包\1、白色猫娘NEKO"
PNG_DIR = os.path.join(ROOT, "1、20261218_白色猫娘NEKO（透明底512-512）")
WORK = r"<TELA_ROOT>\output\white_test"
os.makedirs(WORK, exist_ok=True)

NAME = "34_jiayou"
ACTION = "clenches both fists and pumps one fist up, cheering with a determined smile"

BG = ("The background is SOLID PURE WHITE, completely empty, no gradient, no light, "
      "no particles, no texture, no scenery, no shadow. The camera is static. "
      "Keep the background exactly identical to the first frame.")


def make_prompt(path):
    txt = ("integrated_multimodal_description: [Shot 1] The chibi cat-girl " + ACTION + ". " + BG + "\n"
           "overall_soundscape: Quiet indoor room tone.\n"
           "non_diegetic_music: N/A\n")
    open(path, "w", encoding="utf-8", newline="\n").write(txt)


def run_tela(png, prompt, mp4, log):
    env = os.environ.copy()
    env["PATH"] = r"<TELA_ROOT>\bin;" + env.get("PATH", "")
    env["TELA_MODELS"] = r"<TELA_ROOT>\models"
    env["COMFYUI_MODELS"] = r"<COMFYUI_ROOT>"
    env["TELA_CACHE"] = r"<TELA_ROOT>\cache"
    env["TELA_SPILL_DIR"] = r"<TELA_ROOT>\spill"
    env["TELA_OUTPUT_DIR"] = r"<TELA_ROOT>\output"
    env["TELA_VRAM_BUDGET"] = "6gb"
    env["TELA_RAM_BUDGET"] = "12gb"
    env["TELA_PRELOAD_CODECS"] = "off"
    cmd = [TELA, "render",
           "--checkpoint", "minimax-h3-fl2va-int4.safetensors",
           "--quant", "dit=w4a8", "--quant", "text=w4a8", "--quant", "vae-video-dec=int8",
           "--lora", "minimax_h3_fl2v_turbo_8step_v1.0_768p_comfyui_bf16.safetensors:1.0:branch",
           "--sampler", "euler", "--cfg", "1.0", "--shift", "6/3",
           "--knots", "1.0,0.976744,0.947368,0.909091,0.857143,0.782609,0.666667,0.461538,0.0",
           "--size", "832x832", "--frames", "124", "--audio", "generate", "--spark", "on",
           "--seed", "42",
           "--vram-budget", "6gb", "--ram-budget", "12gb",
           "--spill-dir", r"<TELA_ROOT>\spill",
           "--first-frame", png, "--prompt", "@" + prompt, "-o", mp4]
    r = subprocess.run(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=900)
    open(log, "w", encoding="utf-8").write(r.stdout.decode("utf-8", "replace"))
    return os.path.exists(mp4)


def main():
    prompt = os.path.join(WORK, NAME + ".txt")
    mp4 = os.path.join(WORK, NAME + ".mp4")
    log = os.path.join(WORK, NAME + ".log")
    make_prompt(prompt)
    png = os.path.join(PNG_DIR, NAME + ".png")
    ok = run_tela(png, prompt, mp4, log)
    print("tela:", ok, flush=True)
    if not ok:
        print(open(log, encoding="utf-8").read()[-500:])
        return

    # 抽帧看背景
    tmp = os.path.join(WORK, "frames")
    os.makedirs(tmp, exist_ok=True)
    for f in os.listdir(tmp):
        os.remove(os.path.join(tmp, f))
    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", mp4,
                    "-vf", "fps=24,scale=240:240:flags=lanczos",
                    os.path.join(tmp, "f_%03d.png")], check=False)
    fs = sorted(os.listdir(tmp))
    for i in (0, 30, 60, 90, 120):
        a = np.array(Image.open(os.path.join(tmp, fs[i])).convert("RGB")).astype(np.float32)
        print("帧%d 角 %.0f" % (i, a.mean(axis=2)[0, 0]), end="  ")
    print()
    print("frames:", len(fs))


if __name__ == "__main__":
    main()
