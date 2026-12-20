# -*- coding: utf-8 -*-
"""给 0 号（底图 832）和 4 号（124 帧 GIF）各做一份 61 张总览图，放进各自文件夹。"""
import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

from PIL import Image, ImageDraw, ImageFont

ROOT = r"<COMFYUI_OUTPUT>\1、5070\1、资产\0、项目\表情包\1、白色猫娘NEKO"
DIR0 = os.path.join(ROOT, "0、20261212_白色猫娘（底图）")
DIR4 = os.path.join(ROOT, "4、20261218_白色猫娘NEKO（240-240）124帧MiniMaxH3，GIF版")

CN = {
 "01": "行吧", "02": "好耶", "03": "摸鱼", "04": "破防", "05": "稳了粉", "06": "稳了红",
 "07": "完了抱头", "08": "完了惊叫", "09": "稳了v2", "10": "行吧v3", "11": "生气", "12": "疑惑",
 "13": "惊吓", "14": "晕", "15": "比心", "16": "害羞", "17": "花痴", "18": "睡觉", "19": "早安",
 "20": "无语", "21": "求饶", "22": "嫌弃", "23": "加班", "24": "惊喜", "25": "思考", "26": "拒绝",
 "27": "偷看", "28": "得意", "29": "猫爪", "30": "要钱",
 "31": "在吗", "32": "谢谢", "33": "告辞", "34": "加油", "35": "抱抱", "36": "鼓掌", "37": "晚安",
 "38": "收到", "39": "委屈", "40": "叹气", "41": "等等", "42": "冲鸭", "43": "让开", "44": "变身",
 "45": "发呆", "46": "摸摸头", "47": "打哈欠", "48": "害怕", "49": "敬礼", "50": "撒娇", "51": "大哈欠",
 "52": "逃跑", "53": "举手", "54": "戳戳", "55": "嘿嘿", "56": "嗯嗯", "57": "早安2", "58": "哦",
 "59": "哇", "60": "耶", "61": "好困",
}

FONT = r"C:\Windows\Fonts\msyh.ttc"
FB = r"C:\Windows\Fonts\msyhbd.ttc"

COLS = 8
CELL_W = 168
CELL_H = 182
IMG = 140
PAD = 18
TITLE_H = 64


def build(src_dir, out_name, title, is_gif):
    files = sorted(f for f in os.listdir(src_dir)
                   if f[:2].isdigit() and f[:2] != "00" and f.lower().endswith((".png", ".gif")))
    files = [f for f in files if f[:2] != "00"]
    print(title, len(files))
    rows = (len(files) + COLS - 1) // COLS
    W = COLS * CELL_W + PAD * 2
    H = TITLE_H + rows * CELL_H + PAD * 2
    canvas = Image.new("RGB", (W, H), (248, 248, 252))
    d = ImageDraw.Draw(canvas)
    ft_title = ImageFont.truetype(FB, 26)
    ft_lab = ImageFont.truetype(FONT, 16)
    ft_num = ImageFont.truetype(FB, 15)
    d.text((PAD, 16), title, font=ft_title, fill=(30, 30, 40))

    for i, f in enumerate(files):
        r, c = divmod(i, COLS)
        x0 = PAD + c * CELL_W
        y0 = TITLE_H + PAD + r * CELL_H
        try:
            if is_gif:
                im = Image.open(os.path.join(src_dir, f))
                im.seek(0)
                im = im.convert("RGBA")
                bg = Image.new("RGB", im.size, (252, 252, 255))
                im = Image.alpha_composite(bg.convert("RGBA"), im).convert("RGB")
            else:
                im = Image.open(os.path.join(src_dir, f)).convert("RGB")
            im = im.resize((IMG, IMG), Image.LANCZOS)
        except Exception as e:
            print("skip", f, e)
            continue
        canvas.paste(im, (x0 + (CELL_W - IMG) // 2, y0))
        num = f[:2]
        label = "%s %s" % (num, CN.get(num, f[3:-4]))
        tw = d.textlength(label, font=ft_lab)
        d.text((x0 + (CELL_W - tw) // 2, y0 + IMG + 6), label, font=ft_lab, fill=(40, 40, 50))

    out = os.path.join(src_dir, out_name)
    canvas.save(out)
    print("saved", out, round(os.path.getsize(out) / 1024), "KB", canvas.size)


build(DIR0, "_总览_61张.png", "白色猫娘 NEKO · 底图 832×832 · 01-61（61 张）", False)
build(DIR4, "_总览_61张.png", "白色猫娘 NEKO · 124 帧 GIF · 240×240 · 01-61（61 张）", True)
