# -*- coding: utf-8 -*-
"""Step 4-5：31-61 的 H3 FL2VA 首帧生视频 → MP4 + 124帧透明 GIF（auto 抠图）。
一张一张跑，串行。失败的标 _废 跳过。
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
WORK = r"<TELA_ROOT>\output\batch3161"
os.makedirs(WORK, exist_ok=True)

THR = 70

ACTIONS = {
    "31_zaima": "peeks out from behind a door, tilting her head curiously, raising one hand in a small wave",
    "32_xiexie": "bows slightly with her hands together in front of her chest, a grateful smile with closed eyes",
    "33_gaoci": "waves one hand in farewell and turns away, smiling",
    "34_jiayou": "clenches both fists and pumps one fist up, cheering with a determined smile",
    "35_baobao": "opens both arms wide and leans forward for a hug, a gentle smile",
    "36_guzhang": "claps her hands happily, smiling with closed eyes",
    "37_wanan": "closes her eyes and rests her hands together beside her cheek, a peaceful sleeping face, small stars twinkling",
    "38_shoudao": "nods and makes an OK hand sign, a confident smile",
    "39_weiqu": "her eyes fill with tears, pouting, hands together, a wronged expression",
    "40_tanqi": "sighs, closing her eyes, one hand on her chest, her shoulders dropping",
    "41_dengdeng": "raises one hand forward in a stop gesture, mouth open, an urgent expression",
    "42_chongya": "leans forward and charges ahead with a raised fist, excited expression, motion lines",
    "43_rangkai": "waves her hand to shoo someone away, annoyed, pushing aside",
    "44_bianshen": "strikes a dynamic pose with one hand raised, sparkles around her, a confident smile",
    "45_fadai": "stares into space, hand on chin, absent-minded, blinking slowly",
    "46_motou": "pats her own head, eyes closed, a happy smile, blushing",
    "47_haqian": "yawns with a hand over her mouth, sleepy eyes, a small tear",
    "48_haipa": "trembles, hands up near her face, wide eyes, sweatdrops, looking scared",
    "49_jingli": "straightens up and salutes, hand to her forehead, serious expression",
    "50_sajiao": "acts cute, pouting with sparkling eyes, hands on her cheeks, swaying",
    "51_dahaqian": "lets out a big yawn, mouth wide open, eyes closed, one hand near her mouth",
    "52_taopao": "runs away in a panic, looking back over her shoulder, sweatdrop, motion lines",
    "53_jushou": "raises one hand high, a bright smile",
    "54_chuochuo": "pokes forward with one finger, curious, focused",
    "55_heihei": "giggles with a sly smile, hands behind her back",
    "56_enen": "nods, agreeable, eyes closed, a gentle smile",
    "57_zaoan": "stretches both arms up, eyes closed, happy smile, morning sunlight",
    "58_o": "gives an indifferent look, half-closed eyes, a small round mouth",
    "59_wa_": "gasps in amazement, star-shaped eyes, hands on her cheeks, sparkles",
    "60_ye": "makes a V sign, jumping with joy, big smile, sparkle",
    "61_haokun": "looks drowsy, rubbing one eye with her fist, eyelids drooping, swaying slightly",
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


def cut_threshold(im, tol=30):
    """自适应背景色：四角取 bg 色，距离<tol 的从四边 flood fill → 透明。"""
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


def make_gif(mp4, mask_png, gif):
    m = Image.open(mask_png).convert("RGBA")
    if m.size != (240, 240):
        m = m.resize((240, 240), Image.LANCZOS)
    mask = (np.array(m)[:, :, 3] > 100).astype(np.uint8) * 255

    tmp = tempfile.mkdtemp(prefix="h3b3161_")
    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", mp4,
                    "-vf", "fps=24,scale=240:240:flags=lanczos",
                    os.path.join(tmp, "f_%03d.png")], check=False)
    files = sorted(f for f in os.listdir(tmp) if f.endswith(".png"))
    if not files:
        return None, None

    # 剪掉开头 黑→白 渐变帧（H3 前 ~20 帧背景在爬升，GIF 会闪一下）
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

    rgba = []
    for f in files:
        im = Image.open(os.path.join(tmp, f)).convert("RGB")
        rgba.append(Image.fromarray(cut_threshold(im), "RGBA"))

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
        # 拷 mp4 到 3 号目录
        subprocess.run(["cmd", "/c", "copy", "/y", mp4, os.path.join(MP4_DIR, name + ".mp4")],
                       stdout=subprocess.DEVNULL)
        kb, nf = make_gif(mp4, png, gif)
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
