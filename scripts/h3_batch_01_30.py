# -*- coding: utf-8 -*-
"""01-30 重做（白底 + 自适应 bg 抠 + 剪渐变 + 覆盖率兜底）。
跟 31-61 同一套：白底 prompt、四角取 bg 色、dist<30 flood fill、剪渐变。
"""
import io
import os
import subprocess
import sys
import tempfile
import time
from collections import deque

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

import numpy as np
from PIL import Image

TELA = r"<TELA_ROOT>\bin\tela.exe"
FFMPEG = r"<TELA_ROOT>\bin\ffmpeg.exe"
ROOT = r"<COMFYUI_OUTPUT>\1、5070\1、资产\0、项目\表情包\1、白色猫娘NEKO"
PNG_DIR = os.path.join(ROOT, "1、20261218_白色猫娘NEKO（透明底512-512）")
MP4_DIR = os.path.join(ROOT, "3、20261218_白色猫娘NEKO（240-240）MiniMaxH3，MP4版")
GIF_DIR = os.path.join(ROOT, "4、20261218_白色猫娘NEKO（240-240）124帧MiniMaxH3，GIF版")
WORK = r"<TELA_ROOT>\output\batch0130"
os.makedirs(WORK, exist_ok=True)

ACTIONS = {
    "01_xingba": "stands with her head slightly lowered, looking tired and resigned, a slow heavy blink, then a small sigh, shoulders drooping a little",
    "02_haoye": "throws both arms up in the air, bouncing happily, mouth wide open in a joyful cheer, little sparkles popping around her",
    "03_moyu": "lies on her stomach, chin on her folded arms, eyes closed, breathing slowly, tiny bubbles drifting up",
    "04_pofang": "bursts into tears, big drops streaming down both cheeks, mouth open, shoulders shaking",
    "05_wenle_pink": "in the pink hoodie winks, lifts a thumbs up, nods once, confident smile",
    "06_wenle_red": "with red eyes winks, lifts a thumbs up, nods, confident smile",
    "07_wanle_hold": "clutches her head with both hands, eyes wide, mouth open, sweat drops flying",
    "08_wanle_scream": "holds her head and screams, mouth wide open, shaking side to side, sweat drops",
    "09_wenle_v2": "winks, gives a gentle thumbs up, small happy nod",
    "10_xingba_v3": "lies down with eyes closed, a gentle smile, breathing softly, hair fluttering",
    "11_shengqi": "puffs her cheeks, puts both hands on hips, an anger mark pulsing above her head, little puffs of steam",
    "12_yihuo": "tilts her head, raises one hand, a question mark bobbing above her head",
    "13_jingxia": "jumps up startled, hands up, round eyes, mouth open, exclamation mark",
    "14_yun": "her eyes turn to spirals, her body wobbles left and right, dizzy",
    "15_bixin": "makes a heart shape with both hands in front of her chest, smiling sweetly, then gently pushes it toward the viewer",
    "16_haixiu": "covers her face with both hands, peeks through her fingers, blushing",
    "17_huachi": "rests her cheeks on her hands, heart-shaped eyes, a little drool, swaying happily",
    "18_shuijiao": "sleeps on her pillow, eyes closed, breathing gently, Z's floating up and down",
    "19_zaoan": "waves one hand cheerfully, bright smile, sparkles twinkling",
    "20_wuyu": "stares blankly with flat eyes, a slow sigh, a sweat drop",
    "21_qiurao": "presses her palms together in prayer, teary eyes, pleading",
    "22_xianqi": "turns her head away, waves a hand dismissively, half-closed eyes",
    "23_jiaban": "types on a laptop, dark circles under her eyes, coffee cup nearby, exhausted",
    "24_jingxi": "jumps in surprise, sparkly eyes, mouth open, arms up",
    "25_sikao": "rests a hand on her chin, looking up, thinking, a little question mark",
    "26_jujue": "crosses her arms and shakes her head, an X mark beside her",
    "27_toukan": "hides behind a wall corner, peeks out, blushing shyly",
    "28_deyi": "closes her eyes with a smug smile, raises a fist, sparkles",
    "29_maozhua": "holds both hands up like cat paws, playfully, mouth open",
    "30_yaoqian": "holds out both hands, sparkling eyes, pleading, swaying",
}

BG = ("The background is SOLID PURE WHITE, completely empty, no gradient, no light, "
      "no particles, no texture, no scenery, no shadow. The camera is static. "
      "Keep the background exactly identical to the first frame.")


def make_prompt(action, path):
    txt = ("integrated_multimodal_description: [Shot 1] The chibi cat-girl " + action + ". " + BG + "\n"
           "overall_soundscape: Quiet indoor room tone.\n"
           "non_diegetic_music: N/A\n")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(txt)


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
    cmd = [
        TELA, "render",
        "--checkpoint", "minimax-h3-fl2va-int4.safetensors",
        "--quant", "dit=w4a8", "--quant", "text=w4a8", "--quant", "vae-video-dec=int8",
        "--lora", "minimax_h3_fl2v_turbo_8step_v1.0_768p_comfyui_bf16.safetensors:1.0:branch",
        "--sampler", "euler", "--cfg", "1.0", "--shift", "6/3",
        "--knots", "1.0,0.976744,0.947368,0.909091,0.857143,0.782609,0.666667,0.461538,0.0",
        "--size", "832x832", "--frames", "124", "--audio", "generate", "--spark", "on",
        "--seed", "42",
        "--vram-budget", "6gb", "--ram-budget", "12gb",
        "--spill-dir", r"<TELA_ROOT>\spill",
        "--first-frame", png,
        "--prompt", "@" + prompt,
        "-o", mp4,
    ]
    r = subprocess.run(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=900)
    out = r.stdout.decode("utf-8", "replace")
    with open(log, "w", encoding="utf-8") as f:
        f.write(out)
    return os.path.exists(mp4), out[-300:]


def cut_bgtone(im, tol=30):
    """四角取 bg 色 → 距离<tol 从四边 flood fill → 透明。"""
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


def make_gif(mp4, gif):
    tmp = tempfile.mkdtemp(prefix="h3b0130_")
    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", mp4,
                    "-vf", "fps=24,scale=240:240:flags=lanczos",
                    os.path.join(tmp, "f_%03d.png")], check=False)
    files = sorted(f for f in os.listdir(tmp) if f.endswith(".png"))
    if not files:
        return None, None

    # 剪掉开头渐变帧
    cor = []
    for f in files:
        a = np.asarray(Image.open(os.path.join(tmp, f)).convert("RGB")).astype(np.float32)
        cor.append(float(a.mean(axis=2)[0, 0]))
    final = float(np.median(cor[-10:]))
    start = 0
    if final > 60:
        thr = final * 0.95
        for i, v in enumerate(cor):
            if v >= thr:
                start = i
                break
    if start:
        files = files[start:]
        print("   剪掉前 %d 帧渐变" % start, flush=True)

    cutouts = []
    for f in files:
        im = Image.open(os.path.join(tmp, f)).convert("RGB")
        cutouts.append(cut_bgtone(im))
    cov = [(c[:, :, 3] > 0).mean() for c in cutouts]
    med = float(np.median(cov))
    for i, c in enumerate(cov):
        if c < med * 0.8:
            im = Image.open(os.path.join(tmp, files[i])).convert("RGB")
            cutouts[i] = cut_bgtone(im, 15)
            print("   兜底 tol15 帧%d" % i, flush=True)
    rgba = [Image.fromarray(c, "RGBA") for c in cutouts]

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

    frames[0].save(gif, save_all=True, append_images=frames[1:],
                   duration=40, loop=0, transparency=255, background=255,
                   disposal=2, optimize=False)
    return os.path.getsize(gif) / 1024, len(frames)


def main():
    names = sorted(ACTIONS)
    print("共", len(names), "张", flush=True)
    ok = 0
    for i, name in enumerate(names, 1):
        t0 = time.time()
        png = os.path.join(PNG_DIR, name + ".png")
        if not os.path.exists(png):
            print("[%02d/%d] %s 没 PNG，跳" % (i, len(names), name), flush=True)
            continue
        prompt = os.path.join(WORK, name + ".txt")
        mp4 = os.path.join(WORK, name + ".mp4")
        gif = os.path.join(WORK, name + ".gif")
        log = os.path.join(WORK, name + ".log")
        make_prompt(ACTIONS[name], prompt)
        print("[%02d/%d] %s 渲染中..." % (i, len(names), name), flush=True)
        okr, tail = run_tela(png, prompt, mp4, log)
        if not okr:
            print("   [废] tela 没出 mp4", flush=True)
            continue
        subprocess.run(["cmd", "/c", "copy", "/y", mp4, os.path.join(MP4_DIR, name + ".mp4")],
                       stdout=subprocess.DEVNULL)
        kb, nf = make_gif(mp4, gif)
        if not kb:
            print("   [废] GIF 转失败", flush=True)
            continue
        subprocess.run(["cmd", "/c", "copy", "/y", gif, os.path.join(GIF_DIR, name + ".gif")],
                       stdout=subprocess.DEVNULL)
        ok += 1
        print("   OK %.0f KB %d 帧 %.0fs" % (kb, nf, time.time() - t0), flush=True)

    print("\n=== 完成 %d / %d ===" % (ok, len(names)), flush=True)


if __name__ == "__main__":
    main()
