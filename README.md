# ai-year-wrapped

把你电脑里的 AI Agent 使用日志，一键生成 **5 种完全不同画风的年度总结**——纯本地只读扫描、零上传、不碰业务代码和提示词原文，只保留脱敏计数与时间戳。

灵感来自 [@aura_uniiiii](https://x.com/aura_uniiiii) 开源的 [my-year-in-tokens](https://github.com/auraunii/my-year-in-tokens)。原项目把年度记录做成了一段温情的像素风闯关视频；这个仓库保留「纯本地脱敏日志」的底座，但把情绪视角、数据切面和交付载体全部拆开重做，一次跑出 5 套可直接发 X / 小红书 / 朋友圈的成品。

![玩法 01 匿名吐槽群与玩法 02 薅羊毛热敏小票示例](examples/preview-01-roast-and-receipt.png)

![玩法 03 大脑外包体检单、玩法 04 赛博黑匣子五大战役与玩法 05 年度黑胶概念专辑示例](examples/preview-02-brain-battle-vinyl.png)

## 5 种年度总结玩法

| 编号 | 玩法 | 核心切面 | 交付物 |
|---|---|---|---|
| **01** | **AI 员工匿名吐槽群** | 反向喜剧：Claude / GPT / Gemini 背着你建 `#no-human-allowed` 小群甩实锤（凌晨叫醒、ESC 打断、子 Agent 杀进程、AI 夸你「好问题」vs 你说「谢谢」），结尾「老板正在输入…」全员 0.3 秒撤回装乖 | 交互反转动画网页 (`01-roast-chat.html`) + 分享图 |
| **02** | **AI 薅羊毛热敏小票** | 消费明细 + 回本倍率：把使用统计翻译成超市小票，按 API 公开单价减去实际包月订阅费算出「年度白嫖回本倍率」，盖红章「以熬夜抵扣 · 厂商已亏」 | 模拟吐纸动画网页 (`02-thermal-receipt.html`) + 竖版分享图 |
| **03** | **大脑外包体检单** | 能力进化：不数总量，按 Q1→Q4 看你单次发问撬动 AI 自动执行步数的放大倍数变化，并按工具调用画出执行 / 检索 / 调度三区外包比例与进化评级 | 医学蓝图体检网页 (`03-brain-scan.html`) |
| **04** | **赛博黑匣子：五大战役** | 战损回忆：纯靠时间连续性、Token 爆发密度与红字报错信号，自动聚出全年最惨烈的 5 场深夜战役，外加「年度死循环奖」和「最高并发战场」 | 可点击等高线地形网页 (`04-blackbox-battles.html`) |
| **05** | **年度黑胶概念专辑** | 数据谱曲 + 生成艺术：拿全年 365 天每日 Token 波形直接生成独一无二的黑白专辑封面，关键节点自动命名歌单，并用纯 Python 标准库把 12 个月节奏谱成 30 秒黑胶音频（ESC 处带黑胶刮碟卡顿） | 旋转黑胶播放器 (`05-vinyl-album.html`) + 30 秒 `.wav`（可选合成 `.mp4`） |

## 30 秒快速上手

要求：Python 3.10+（推荐用 [uv](https://docs.astral.sh/uv/)；核心功能 **零第三方运行时依赖**）。

### 1. 先用示例数据看全套效果（不读你本机日志）

```bash
git clone https://github.com/Li-Evan/ai-year-wrapped.git
cd ai-year-wrapped
uv run ai-year-wrapped demo --out-dir wrapped-out --png
open wrapped-out/index.html
```

如果本机装了 `ffmpeg`，再加上 `--mp4` 就能顺手把黑胶封面和 30 秒日志谱曲合成 `wrapped-out/vinyl-2026.mp4`。

### 2. 扫描你自己的本机日志并生成 5 种总结

先只跑扫描，在终端核对来源、模型和 Token 数字：

```bash
uv run ai-year-wrapped scan --year 2026
```

确认数字没问题后，一键生成全部 5 种页面、30 秒黑胶音频与两张适配 X 双图排版的 8:9 分享长图：

```bash
uv run ai-year-wrapped build --year 2026 --subscription-usd 240 --out-dir wrapped-out --png --mp4
open wrapped-out/index.html
```

也可以只生成其中某几种玩法，或者基于已经核对好的 `stats.json` 重复渲染：

```bash
uv run ai-year-wrapped build --modes roast,receipt,vinyl --out-dir wrapped-out
uv run ai-year-wrapped build --from-stats wrapped-out/stats.json --png
```

### 3. 或者直接丢给你的 Coding Agent 跑

不想自己敲命令，直接把 [PROMPT.md](PROMPT.md) 里的提示词发给 Claude Code、Codex CLI、Cursor 或 Gemini CLI，Agent 会先核对你的脱敏统计表，再帮你跑出全套成品并按你的口味微调文案与配色。

## 目前支持的本地日志源

- **Claude Code**：`~/.claude/projects/**/*.jsonl`（自动按 `message.id` 去重流式分片、过滤 `<synthetic>` 占位记录，读取工具调用、ESC 中断与 `thinkingDurationMs`）
- **Codex CLI**：`~/.codex/sessions/**/*.jsonl*` 与 `~/.codex/archived_sessions/**/*.jsonl*`（按 `total_token_usage` 增量防重复计数；若需读取 `.jsonl.zst` 归档，可安装 `uv sync --extra zstd` 或系统 `zstd`）
- **Gemini CLI**：`~/.gemini/tmp/**/chats/*.json`

可用 `--claude-dir`、`--codex-dir`、`--gemini-dir` 指定自定义目录。遇到无法读取的文件或缺失依赖（如未装 Chrome / `ffmpeg` / `zstd`）时，工具会显式报错或打印提示，不会静默吞掉。

## 隐私说明

- 全程离线本地运行，不发起任何网络请求，不上传任何数据。
- 从不打开凭据、Token 或授权配置文件。
- 扫描用户/助手文本时，只在内存中用固定词表匹配计数（例如「谢谢」「不对/重做」「好问题」「Traceback」），匹配完立即丢弃原文；`stats.json` 与所有输出 HTML/PNG/WAV 里**绝不保存项目名、文件路径、分支名、代码片段或对话内容**。
- 仓库里的 `examples/` 预览图均由 `ai-year-wrapped demo` 纯虚构数据生成，不包含作者任何真实使用记录。
- 分享自己跑出来的真实统计前，仍建议先打开确认一遍数字。

## 开发与测试

```bash
uv sync --group dev
uv run ruff check .
uv run pytest -v
```

## 致谢与许可

- 感谢 [@aura_uniiiii](https://x.com/aura_uniiiii) 开源 [my-year-in-tokens](https://github.com/auraunii/my-year-in-tokens) 带来的灵感。
- MIT License，随便用、随便改。
