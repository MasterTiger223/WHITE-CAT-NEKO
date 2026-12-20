# scripts · 抽帧 / 抠透明 / GIF / 批量脚本

本目录是表情包生产线上的脚本（已脱敏：本地绝对路径换成了占位符）。
不是开箱即用——要先把下面的占位符换回你本机的实际路径。

## 占位符

| 占位符 | 是什么 |
| --- | --- |
| `<COMFYUI_OUTPUT>` | ComfyUI 的 `--output-directory`（ComfyUI 输出根目录） |
| `<TELA_ROOT>` | Tela 引擎目录（`tela.exe` / `tela-env.ps1` 所在） |
| `<COMFYUI_ROOT>` | ComfyUI 便携版根目录（`python_embeded` 所在） |
| `<MEMEGEN>` | 开发目录（脚本要调用的原文件） |

## 脚本清单

| 文件 | 干什么 |
| --- | --- |
| `cutout_batch_31_61.py` | 832 米黄底 PNG → flood fill 抠底（tol=10）→ premultiplied LANCZOS → **512 透明** |
| `resize_240_31_61.py` | 512 透明 → **240 透明**（H3 首帧 / 微信直发） |
| `h3_batch_01_30.py` | H3 FL2VA 批量 01-30：白底 prompt → mp4 → 抽帧 → 自适应抠透明 → 剪渐变 → **124 帧 GIF** |
| `h3_batch_31_61.py` | 同上，31-61（白底 + 自适应 bg 色 + 剪渐变 + 覆盖率兜底） |
| `h3_rerun_384913.py` | 13 / 38 / 49 换动作词重跑 |
| `fix_57_zaoan.py` | 57：剪渐变判据改「边框中位亮度」重剪 |
| `fix_23_jiaban.py` | 23：alpha 并集原图 mask（格纹背景不碎） |
| `fix_12_yihuo.py` | 12：覆盖率兜底逐级降容差（15→10→6）|
| `fix_61_haokun.py` | 61：同上 |
| `h3_gif_124_batch.py` | 01-30 第一批 124 帧 GIF（旧版流程）|
| `h3_white_test.py` | 白底单张测试（34_jiayou）|
| `make_overview.py` | 61 张总览拼图（接触表）|
| `build_v110_pkg.py` | 生成 `baise-maoniang-v1.1.0` GitHub 投稿包（index.db + manifest）|

## 运行顺序（一条流水线）

```
1. h3_batch_01_30.py / h3_batch_31_61.py   →  mp4 + 124 帧 GIF
2. cutout_batch_31_61.py   →  512 透明
3. resize_240_31_61.py     →  240 透明（H3 首帧）
4. make_overview.py        →  总览
5. build_v110_pkg.py       →  GitHub 包
```

同卡别并行跑 tela（会互相拖慢）；跑前看 `nvidia-smi` 显存空不空。

## 说明

- 方法 / 参数：`../docs/02-H3制作GIF表情包方法.md`
- 踩过的坑：`../docs/03-踩过的坑.md`
- 这里的脚本按 2026-12-20 的最终版复制，没有改动逻辑
