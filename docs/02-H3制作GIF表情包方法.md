# H3 制作 GIF 表情包方法

**日期**：2026-12-20
**输入**：`..\1、20261218_白色猫娘NEKO（透明底512-512）\` 的 512×512 透明 PNG（H3 内部会归一到 832×832）
**输出**：240×240 透明 GIF
**引擎**：Tela v0.5.20 · MiniMax H3 FL2VA INT4 · RTX 5070 Laptop 8 GB
**样板**：`<本地临时目录>\white_test\34_jiayou_white.gif`

---

## 一、流程

```
512×512 透明 PNG（首帧）
   ↓ ① H3 FL2VA --first-frame → 832×832 / 124 帧 / 5.2s / 8步 turbo
   832×832 mp4（**没有 alpha**；背景由 prompt 指定为白）
   ↓ ② ffmpeg 抽帧：fps=24 → 240×240 → 124 帧（原速）
   ↓ ③ 抠透明：四角取 bg 色 → 距离<30 flood fill → 剪开头渐变 → 漏抠兜底
   ↓ ④ 统一调色板 → 透明 P → GIF（duration 40ms）
   240×240 / 63～124 帧 / 24fps / 0.8～2.8 MB
```

## 二、H3 参数（FL2VA / 首帧图生视频）

```powershell
. <TELA_ROOT>\tela-env.ps1

tela render `
  --checkpoint minimax-h3-fl2va-int4.safetensors `
  --quant dit=w4a8 --quant text=w4a8 --quant vae-video-dec=int8 `
  --lora minimax_h3_fl2v_turbo_8step_v1.0_768p_comfyui_bf16.safetensors:1.0:branch `
  --sampler euler --cfg 1.0 --shift 6/3 `
  --knots 1.0,0.976744,0.947368,0.909091,0.857143,0.782609,0.666667,0.461538,0.0 `
  --size 832x832 --frames 124 --audio generate --spark on --seed 42 `
  --vram-budget 6gb --ram-budget 12gb --spill-dir <TELA_ROOT>\spill `
  --first-frame "<512 PNG>" `
  --prompt "@<utf8.txt>" `
  -o "<out.mp4>"
```

| 项 | 值 |
| --- | --- |
| 渲染 | **148 秒**（DiT 132 + decode 11 + encode 4） |
| 输出 | 832×832 · 124 帧 · 24fps · 5.17 秒 · h264+aac |
| 显存 | peak 5737 MiB（`--vram-budget 6gb`） |
| 种子 | seed 42 |

**注意**：H.264 没有 alpha 通道；背景色由 prompt 指定（§三，白底）。

## 三、提示词模板

```
integrated_multimodal_description: [Shot 1] The chibi cat-girl <动作>.
  The background is SOLID PURE WHITE, completely empty,
  no gradient, no light, no particles, no texture, no scenery, no shadow.
  The camera is static. Keep the background exactly identical to the first frame.
overall_soundscape: Quiet indoor room tone.
non_diegetic_music: N/A
```

每张表情单独写一句动作（放 `<动作>` 处）。

## 四、抠透明（现行）

1. **每帧从四角取背景色**：`bg = median(四角 RGB)`
2. **颜色距离** `d = √(ΔR²+ΔG²+ΔB²)`，`d < 30` 判为背景
3. **从四边 flood fill**（4 邻域），背景连通区 → `alpha = 0`
4. 前景**边缘 1px** 设 `alpha = 190`
5. **剪掉开头渐变帧**：看**边框一圈亮度的中位数**，到最终值的 95% 才算开始
   （不能用左上角——57 左上角有太阳，会误判剪早了）
6. **漏抠兜底**：某帧前景覆盖率 < 全片中位×0.8（白头发被当背景吃了）→ 该帧**逐级降容差重抠**：`15 → 10 → 6`，够为止
7. **图案背景**（如 23 的浅粉格纹）：把抠图 alpha 与**原图 512 PNG 的 alpha** 求**并集** → 格纹完整、不出碎点
8. → 240×240 RGBA

## 五、GIF 保存

```python
frames[0].save(
    gif_path, save_all=True, append_images=frames[1:],
    duration=40, loop=0,             # 40ms = 24fps
    transparency=255, background=255,
    disposal=2, optimize=False)
```

调色板：**统一用第 0 帧的**（`colors=255`，索引 255 给透明）。

**要定格**：在末尾补几个重复帧即可（PIL 会把它们并成一帧、把 duration 拉长）。
（49_jingli 敬礼定格 520ms = 12 个重复帧）

**倒放**：把帧序反过来存（49 原先是敬礼→放手，倒放成放手→敬礼）。

## 六、规格

| 项 | 值 |
| --- | --- |
| 尺寸 | **240 × 240** |
| 帧数 | **63～124**（按每张的渐变剪完后的实际数） |
| 帧时长 | **40 ms**（24fps） |
| 文件 | **0.8～2.8 MB**（微信自定义表情无 500KB 限制） |
| 透明 | 是 |

## 七、已做（01-61 全套）

- `..\4、…124帧…GIF版\` —— **61 张 GIF**（01-61）
- `..\3、…MP4版\` —— 61 张 mp4
- `..\baise-maoniang-v1.1.0（GitHub云端过审包）\` —— **GIF 版投稿包**（61 gif + index.db + manifest.json）

**单独修过的**：57（剪渐变判据）、23（mask 并集）、13/38/49（动作词重跑）、49（倒放 + 定格）。

## 八、脚本

```
memegen\meme\h3_batch_31_61.py        # 31-61 批量（白底 + 自适应抠 + 剪渐变 + 兜底）
memegen\meme\h3_batch_01_30.py        # 01-30 批量（同上）
memegen\meme\fix_57_zaoan.py          # 57 边框判据重做
memegen\meme\fix_23_jiaban.py         # 23 mask 并集
memegen\meme\fix_12_yihuo.py          # 12 兜底降档
memegen\meme\fix_61_haokun.py         # 61 兜底降档
memegen\meme\h3_rerun_384913.py       # 13/38/49 重跑（换动作词）
memegen\meme\build_v110_pkg.py        # 生成 v1.1.0 GitHub 包
memegen\meme\h3_white_test.py         # 白底单张测试
```

更多脚本 / 试错过程见《踩过的坑》。
