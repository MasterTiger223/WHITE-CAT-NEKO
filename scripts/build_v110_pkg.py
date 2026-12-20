# -*- coding: utf-8 -*-
"""生成 baise-maoniang-v1.1.0 GitHub 投稿包（124 帧 GIF 动图版，61 张）。
- memes/<tag>/<name>.gif
- index.db（同 v1.0.1 schema；01-30 沿用 v1.0.1 的 caption，31-61 新写）
- manifest.json（version 1.1.0）
"""
import io
import json
import os
import shutil
import sqlite3
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

ROOT = r"<COMFYUI_OUTPUT>\1、5070\1、资产\0、项目\表情包\1、白色猫娘NEKO"
GIF_DIR = os.path.join(ROOT, "4、20261218_白色猫娘NEKO（240-240）124帧MiniMaxH3，GIF版")
OLD_PKG = os.path.join(ROOT, "baise-maoniang-v1.0.1（GitHub云端过审包）")
NEW_PKG = os.path.join(ROOT, "baise-maoniang-v1.1.0（GitHub云端过审包）")

# 31-61：tag, caption, keywords, use_when
NEW = {
 "31_zaima": ("daily", "白猫娘从门后探出半个身子，歪头看过来，抬手打招呼", "在吗 在不在 探头 打招呼 有人吗", "想问对方在不在时 开话题前先戳一下"),
 "32_xiexie": ("happy", "白猫娘双手合在胸前微微鞠躬，闭眼笑着道谢", "谢谢 感谢 多谢 鞠躬 谢啦", "受到帮助时 表达感谢时"),
 "33_gaoci": ("daily", "白猫娘抬手挥别，转身要走，笑着道别", "告辞 再见 拜拜 走了 溜了", "要结束聊天离开时 说再见时"),
 "34_jiayou": ("happy", "白猫娘握紧双拳举拳打气，眼神坚定地笑", "加油 打气 冲 一定行 你可以的", "给对方打气时 自己表态要努力时"),
 "35_baobao": ("like", "白猫娘张开双臂要抱抱，笑着朝你扑过来", "抱抱 求抱 贴贴 抱一下", "想安慰对方时 撒娇要抱时"),
 "36_guzhang": ("happy", "白猫娘双手拍在一起鼓掌，闭眼笑得开心", "鼓掌 好厉害 叫好 太棒了", "夸奖对方时 为对方叫好时"),
 "37_wanan": ("sleep", "白猫娘闭眼把手垫在脸侧，安睡的样子，旁边有月亮星星", "晚安 睡了 好梦 睡觉喽", "睡前道别时 晚上要睡了"),
 "38_shoudao": ("daily", "白猫娘点头比出 OK 手势，一脸自信地笑", "收到 知道了 OK 明白 好的", "确认收到消息时 表示明白"),
 "39_weiqu": ("sad", "白猫娘眼眶含着泪，撅着嘴，双手捏在一起，一脸委屈", "委屈 哭唧唧 可怜 求安慰 不情愿", "被欺负了想撒娇时 表达委屈不满"),
 "40_tanqi": ("sad", "白猫娘闭眼叹气，手放在胸口，肩膀耷拉下来", "叹气 唉 无奈 累 心累", "表示无奈时 干累了吐槽时"),
 "41_dengdeng": ("daily", "白猫娘伸手向前做出「停」的手势，张嘴着急喊", "等等 等一下 停 慢着 且慢", "叫住对方时 想说等一下"),
 "42_chongya": ("happy", "白猫娘弯腰向前冲，挥着拳头，一脸兴奋", "冲鸭 冲 上呀 出发 干", "喊口号打气时 出发前"),
 "43_rangkai": ("angry", "白猫娘抬手不耐烦地挥开，皱着眉把人赶到一边", "让开 别挡道 一边去 走开", "让人别挡路时 开玩笑赶人"),
 "44_bianshen": ("happy", "白猫娘摆出帅气姿势，一手举起，四周闪着光", "变身 登场 亮相 闪闪发光 帅气", "要开始整活时 摆 pose 时"),
 "45_fadai": ("confused", "白猫娘托着腮直勾勾发呆，眼神放空", "发呆 放空 走神 呆住 愣住", "脑子空了不知道干嘛时"),
 "46_motou": ("like", "白猫娘伸手摸摸自己的头，闭眼笑着，脸颊泛红", "摸摸头 摸头 安慰 乖 好孩子", "安慰对方时 撒娇求摸时"),
 "47_haqian": ("sleep", "白猫娘捂着嘴打哈欠，困得眼角挂着泪", "打哈欠 困 想睡 困了", "犯困时 太久没睡时"),
 "48_haipa": ("surprised", "白猫娘吓得发抖，双手举到脸边，瞳孔放大，冷汗直冒", "害怕 吓人 好怕 恐怖 发抖", "看到吓人东西时 表示害怕"),
 "49_jingli": ("daily", "白猫娘抬手到额头敬礼，表情认真", "敬礼 收到 遵命 保证完成", "接受任务时 表示遵命"),
 "50_sajiao": ("shy", "白猫娘嘟着嘴，眼睛亮晶晶，双手托脸摇来摇去，撒娇", "撒娇 卖萌 求你啦 好不好嘛", "撒娇时 想让人答应时"),
 "51_dahaqian": ("sleep", "白猫娘张大嘴打哈欠，闭着眼，一手放在嘴边", "大哈欠 好困 我要睡了 困死了", "困到不行时"),
 "52_taopao": ("surprised", "白猫娘撒腿就跑，回头张望，一脸慌张，汗水甩飞", "逃跑 溜了 快跑 逃了", "想开溜时 遇到不想面对的事"),
 "53_jushou": ("daily", "白猫娘高高举起一只手，笑着", "举手 我来 报名 提问", "要发言时 想报名时"),
 "54_chuochuo": ("daily", "白猫娘伸出一根手指戳过来，好奇地看", "戳戳 戳一下 试探 戳", "戳对方时 想引起注意"),
 "55_heihei": ("happy", "白猫娘捂着嘴偷笑，一脸坏笑，手背在身后", "嘿嘿 坏笑 偷笑 会心一笑", "偷乐时 有点小坏心思"),
 "56_enen": ("daily", "白猫娘闭着眼睛点头，笑着嗯嗯答应", "嗯嗯 好 好的 点头 同意", "答应对方时 表示同意"),
 "57_zaoan": ("morning", "白猫娘双手举高伸懒腰，闭眼开心笑，阳光照着", "早安 早 早上好 起床啦", "早上打招呼时"),
 "58_o": ("daily", "白猫娘半睁着眼，淡淡地应一声，小嘴微张", "哦 噢 知道了 这样啊 冷淡", "冷淡回应时 表示不太在意"),
 "59_wa_": ("surprised", "白猫娘星星眼，双手托脸，张大嘴一脸惊叹", "哇 好厉害 惊叹 哇塞 厉害", "看到好东西惊叹时"),
 "60_ye": ("happy", "白猫娘比出 V 字手势，开心地跳起来，笑着", "耶 V 胜利 太好了 开心", "庆祝成功时 高兴时"),
 "61_haokun": ("sleep", "白猫娘揉着眼睛，眼皮耷拉，一副没睡醒的样子", "好困 困 想睡 没睡醒", "没睡醒时 犯困时"),
}


def main():
    if os.path.exists(NEW_PKG):
        shutil.rmtree(NEW_PKG)
    os.makedirs(os.path.join(NEW_PKG, "memes"), exist_ok=True)

    # 1) 拷 gif → memes/<tag>/
    # 01-30 的 tag 从 v1.0.1 的 index.db 读
    con_old = sqlite3.connect(os.path.join(OLD_PKG, "index.db"))
    old_rows = {}
    for p, tag, fn, cap, kw, uw in con_old.execute(
            "select path,tag,file_name,caption,keywords,use_when from memes"):
        name = fn.replace(".png", "")
        old_rows[name] = (tag, cap, kw, uw)
    con_old.close()

    gifs = sorted(f for f in os.listdir(GIF_DIR) if f.endswith(".gif"))
    print("gif:", len(gifs))

    rows = []
    for f in gifs:
        name = f[:-4]
        if name in NEW:
            tag, cap, kw, uw = NEW[name]
        else:
            tag, cap, kw, uw = old_rows[name]
        d = os.path.join(NEW_PKG, "memes", tag)
        os.makedirs(d, exist_ok=True)
        shutil.copyfile(os.path.join(GIF_DIR, f), os.path.join(d, f))
        rows.append(("memes/%s/%s.gif" % (tag, name), tag, name + ".gif", cap, kw, uw))

    # 2) index.db（同 v1.0.1 schema）
    db = os.path.join(NEW_PKG, "index.db")
    con = sqlite3.connect(db)
    con.execute("""CREATE TABLE memes (
        path TEXT PRIMARY KEY, tag TEXT, file_name TEXT,
        caption TEXT, keywords TEXT, mtime REAL, captioned_at REAL,
        use_when TEXT NOT NULL DEFAULT '', ocr_text TEXT NOT NULL DEFAULT '',
        phash TEXT NOT NULL DEFAULT '')""")
    con.execute("""CREATE TABLE meme_embeddings (
        path TEXT PRIMARY KEY, model TEXT NOT NULL, text_hash TEXT NOT NULL,
        dim INTEGER NOT NULL, vector BLOB NOT NULL, updated_at REAL)""")
    for r in rows:
        con.execute("INSERT INTO memes (path,tag,file_name,caption,keywords,mtime,captioned_at,use_when) "
                    "VALUES (?,?,?,?,?,315504000000.0,1797162557885.0,?)",
                    (r[0], r[1], r[2], r[3], r[4], r[5]))
    con.commit()
    con.close()
    print("db rows:", len(rows))

    # 3) manifest
    man = {
        "id": "baise-maoniang",
        "name": "NEKO",
        "version": "1.1.0",
        "description": ("NEKO（白发猫耳少女白猫娘）Q 版表情包 v1.1.0 动图版：共 61 张 240×240 的 124 帧 GIF 动图"
                        "（24fps，透明底，黄卫衣猫耳形象）。在 v1.0.1 的 30 张（01-30）之外，新增 31-61 共 31 张："
                        "在吗、谢谢、告辞、加油、抱抱、鼓掌、晚安、收到、委屈、叹气、等等、冲鸭、让开、变身、发呆、"
                        "摸摸头、打哈欠、害怕、敬礼、撒娇、大哈欠、逃跑、举手、戳戳、嘿嘿、嗯嗯、早安、哦、哇、耶、好困。"),
        "tags": ["NEKO", "白猫娘", "猫娘", "猫耳", "白发", "黄卫衣", "Q版", "透明底", "GIF", "动图", "24fps"],
        "license": "CC-BY-NC-SA-4.0",
        "maintainer": "MasterTiger223",
        "source": "https://github.com/yyh-001/dsh-meme-packs/issues/21",
        "homepage": "https://space.bilibili.com/484575832",
        "note": ("v1.1.0：全套 01-61 改为 124 帧 GIF 动图版（240×240，24fps，透明底），新增 31-61 共 31 张。"
                 "由 832×832 原始 PNG 经 MiniMax H3 FL2VA 首帧图生视频 → 抽帧 → 抠透明 → GIF 制作。"
                 "v1.0.1 的 832×832 米黄底 PNG 版（31 张）另见 baise-maoniang-v1.0.1。"),
        "createdAt": "2026-12-20T14:50:00Z",
    }
    with open(os.path.join(NEW_PKG, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(man, f, ensure_ascii=False, indent=2)
    print("manifest ok")

    # 4) 校验
    n_gif = sum(len(fs) for _, _, fs in os.walk(os.path.join(NEW_PKG, "memes")))
    print("package gif files:", n_gif)
    print("tags:", sorted(os.listdir(os.path.join(NEW_PKG, "memes"))))
    print("top files:", os.listdir(NEW_PKG))


if __name__ == "__main__":
    main()
