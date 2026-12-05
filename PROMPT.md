# Agent 一键触发提示词（PROMPT.md）

把下面框里的内容直接复制发给你的 Coding Agent（Claude Code / Codex CLI / Cursor / Gemini CLI 等），让它先扫描你本机日志、给你看脱敏统计表，再一键生成 5 种年度总结。不是 2026 年的话，把年份改掉即可。

```text
请帮我把这台电脑上 2026 年的 AI Agent 使用日志做成 5 种不同画风的年度总结（AI 员工匿名吐槽群、薅羊毛热敏小票、大脑外包体检单、赛博黑匣子五大战役、年度黑胶概念专辑）。

隐私铁律：
1. 只读本地日志文件，绝不上传任何内容到外部服务，也绝不打开任何认证/密钥文件。
2. 输出产物里只保留脱敏汇总数据（计数、日期、时刻、模型名、脱敏战役代号），绝不出现项目名、文件路径、分支名、代码片段或聊天原文。

执行步骤：
1. 在当前目录检查是否已有 `ai-year-wrapped`；没有就克隆 https://github.com/Li-Evan/ai-year-wrapped.git 并进入目录。
2. 先运行 `uv run ai-year-wrapped scan --year 2026 --json-out wrapped-out/stats.json`，把终端打印的脱敏统计表（来源、模型、天数、Token、回本倍率、吐槽计数）发给我核对，核对前先别生成成品。
3. 我确认数字没问题（以及实际包月订阅费是否需要用 `--subscription-usd` 调整）后，再运行：
   `uv run ai-year-wrapped build --from-stats wrapped-out/stats.json --out-dir wrapped-out --png`
   （如果本机装了 ffmpeg，顺手加上 `--mp4` 合成 30 秒黑胶音频视频）。
4. 逐张检查生成的 PNG 是否有文字截断或信息泄露，确认干净后把 `wrapped-out/index.html`、两张分享长图路径和 30 秒黑胶音视频路径发给我。
```
