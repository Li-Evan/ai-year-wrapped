"""Command-line interface for ai-year-wrapped."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import tempfile
from pathlib import Path

from .audio import synthesize_vinyl_wav
from .demo_data import build_demo_stats
from .exporter import export_vinyl_mp4, render_html_to_png
from .models import YearStats
from .renderers import (
    render_battles_html,
    render_brain_scan_html,
    render_gallery_html,
    render_receipt_html,
    render_roast_chat_html,
    render_vinyl_cover_html,
    render_vinyl_html,
    render_x_card_1_html,
    render_x_card_2_html,
)
from .renderers.common import fmt_tokens_cn
from .scanner import NoUsageDataError, scan_local_logs

ALL_MODES = ("roast", "receipt", "brain", "battles", "vinyl")


def print_stats_table(stats: YearStats) -> None:
    tag = "示例数据" if stats.is_demo else "本机真实日志"
    print(f"\n=== {stats.year} AI Year Wrapped 统计摘要 ({tag}) ===")
    print(f"总消耗 Token : {stats.total_tokens:,} ({fmt_tokens_cn(stats.total_tokens)})")
    print(f"覆盖模型 / 天: {len(stats.models)} 款模型 · {stats.active_days} 天（最长连续 {stats.longest_streak} 天）")
    print(
        f"账面 API 价值: ${stats.estimated_api_usd:,.2f}  |  订阅费: ${stats.annual_subscription_usd:,.2f}  |  "
        f"回本倍率: {stats.roi_multiplier:.1f}×"
    )
    print(
        f"深夜(0-5点)  : {stats.late_night_prompts:,} 次（最晚 {stats.latest_prompt_clock}）  |  "
        f"ESC 打断: {stats.interrupts:,}  |  重来: {stats.redo_prompts:,}"
    )
    print(
        f"AI 夸你好问题: {stats.ai_praise_count:,} 次  vs  你说谢谢: {stats.user_thanks_count:,} 次  |  "
        f"子 Agent: {stats.subagents_spawned:,}"
    )
    print(
        f"大脑进化评级 : {stats.evolution_rank}（Q1 1字:{stats.q1_steps_per_prompt:.1f}步 → "
        f"Q4 1字:{stats.q4_steps_per_prompt:.1f}步，最长连跑 {stats.max_autonomous_chain} 步）"
    )
    print(f"年度最狠战役 : {stats.battle_peaks[0].codename if stats.battle_peaks else '无'}")
    print("\n数据来源明细:")
    for src in stats.sources:
        print(
            f"  - {src.name:<18} 文件 {src.files_scanned:>4} (跳过 {src.files_skipped}) | "
            f"匹配记录 {src.records_matched:>6} | Token {src.tokens:>14,}"
        )
    if stats.models:
        print("\nTop 模型:")
        for m in stats.models[:8]:
            print(
                f"  - {m.model:<28} [{m.family:<8}] 首次 {m.first_seen} | "
                f"Token {m.tokens:>14,} | ~${m.estimated_usd:,.2f}"
            )
    if stats.scan_warnings:
        print("\n扫描提示:")
        for w in stats.scan_warnings[:10]:
            print(f"  [!] {w}")
    print()


def build_artifacts(
    stats: YearStats,
    out_dir: Path,
    *,
    modes: tuple[str, ...] = ALL_MODES,
    export_png: bool = False,
    export_mp4: bool = False,
) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    produced: list[Path] = []

    stats_path = out_dir / "stats.json"
    stats_path.write_text(json.dumps(stats.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
    produced.append(stats_path)

    wav_name = f"vinyl-{stats.year}.wav"
    wav_path = out_dir / wav_name

    if "roast" in modes:
        p = out_dir / "01-roast-chat.html"
        p.write_text(render_roast_chat_html(stats), encoding="utf-8")
        produced.append(p)
    if "receipt" in modes:
        p = out_dir / "02-thermal-receipt.html"
        p.write_text(render_receipt_html(stats), encoding="utf-8")
        produced.append(p)
    if "brain" in modes:
        p = out_dir / "03-brain-scan.html"
        p.write_text(render_brain_scan_html(stats), encoding="utf-8")
        produced.append(p)
    if "battles" in modes:
        p = out_dir / "04-blackbox-battles.html"
        p.write_text(render_battles_html(stats), encoding="utf-8")
        produced.append(p)
    if "vinyl" in modes:
        synthesize_vinyl_wav(stats, wav_path)
        produced.append(wav_path)
        p = out_dir / "05-vinyl-album.html"
        p.write_text(render_vinyl_html(stats, audio_filename=wav_name), encoding="utf-8")
        produced.append(p)

    if set(modes) == set(ALL_MODES):
        idx_path = out_dir / "index.html"
        idx_path.write_text(render_gallery_html(stats), encoding="utf-8")
        produced.append(idx_path)

    if export_png or export_mp4:
        with tempfile.TemporaryDirectory(prefix="ai-year-wrapped-") as tmp:
            tmp_dir = Path(tmp)
            if export_png:
                c1_html = tmp_dir / "card1.html"
                c2_html = tmp_dir / "card2.html"
                c1_html.write_text(render_x_card_1_html(stats), encoding="utf-8")
                c2_html.write_text(render_x_card_2_html(stats), encoding="utf-8")
                produced.append(
                    render_html_to_png(c1_html, out_dir / "card-01-roast-and-receipt.png", width=1200, height=1350)
                )
                produced.append(
                    render_html_to_png(c2_html, out_dir / "card-02-brain-battle-vinyl.png", width=1200, height=1350)
                )

            if export_mp4:
                if not wav_path.is_file():
                    synthesize_vinyl_wav(stats, wav_path)
                    produced.append(wav_path)
                cov_html = tmp_dir / "vinyl-cover.html"
                cov_html.write_text(render_vinyl_cover_html(stats), encoding="utf-8")
                cov_png = render_html_to_png(
                    cov_html, out_dir / f"vinyl-cover-{stats.year}.png", width=1080, height=1080, scale=1
                )
                produced.append(cov_png)
                mp4_path = export_vinyl_mp4(cov_png, wav_path, out_dir / f"vinyl-{stats.year}.mp4")
                produced.append(mp4_path)

    return produced


def _parse_modes(raw: str) -> tuple[str, ...]:
    if raw.strip().lower() == "all":
        return ALL_MODES
    picked = tuple(m.strip().lower() for m in raw.split(",") if m.strip())
    invalid = [m for m in picked if m not in ALL_MODES]
    if invalid:
        raise argparse.ArgumentTypeError(
            f"不支持的玩法模式: {', '.join(invalid)}（可选: all 或 {', '.join(ALL_MODES)}）"
        )
    return picked


def _add_scan_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--year", type=int, default=dt.date.today().year, help="统计年份（默认当前年份）")
    parser.add_argument("--subscription-usd", type=float, default=240.0, help="全年实际订阅费（美元，默认 240）")
    parser.add_argument("--claude-dir", type=Path, default=None, help="自定义 Claude Code 日志目录")
    parser.add_argument("--codex-dir", type=Path, action="append", default=None, help="自定义 Codex 日志目录（可重复）")
    parser.add_argument("--gemini-dir", type=Path, default=None, help="自定义 Gemini CLI 日志目录")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ai-year-wrapped",
        description="把本地 AI Agent 使用日志一键变成 5 种不同画风的年度总结（纯本地扫描，零上传）。",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_scan = sub.add_parser("scan", help="只扫描本机日志并打印脱敏统计表")
    _add_scan_args(p_scan)
    p_scan.add_argument("--json-out", type=Path, default=None, help="可选：将脱敏统计保存为 JSON 文件")

    p_build = sub.add_parser("build", help="扫描本机日志并生成 5 种年度总结页面、音频与分享图")
    _add_scan_args(p_build)
    p_build.add_argument("--out-dir", type=Path, default=Path("wrapped-out"), help="输出目录（默认 ./wrapped-out）")
    p_build.add_argument("--modes", type=_parse_modes, default=ALL_MODES, help="生成哪些模式：all 或逗号分隔")
    p_build.add_argument("--from-stats", type=Path, default=None, help="直接读取已有 stats.json，跳过重新扫描")
    p_build.add_argument("--png", action="store_true", help="调用本机 Chrome 导出两张 8:9 分享长图")
    p_build.add_argument("--mp4", action="store_true", help="调用 Chrome + ffmpeg 合成 30 秒黑胶概念 MP4")

    p_demo = sub.add_parser("demo", help="使用纯虚构示例数据一键生成全部 5 种效果（不读取真实日志）")
    p_demo.add_argument("--year", type=int, default=2026, help="示例年份（默认 2026）")
    p_demo.add_argument("--out-dir", type=Path, default=Path("wrapped-out"), help="输出目录（默认 ./wrapped-out）")
    p_demo.add_argument("--modes", type=_parse_modes, default=ALL_MODES, help="生成哪些模式：all 或逗号分隔")
    p_demo.add_argument("--png", action="store_true", help="导出两张 8:9 分享长图")
    p_demo.add_argument("--mp4", action="store_true", help="合成 30 秒黑胶概念 MP4")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "scan":
            stats = scan_local_logs(
                year=args.year,
                claude_dir=args.claude_dir,
                codex_dirs=args.codex_dir,
                gemini_dir=args.gemini_dir,
                subscription_usd=args.subscription_usd,
            )
            print_stats_table(stats)
            if args.json_out:
                args.json_out.parent.mkdir(parents=True, exist_ok=True)
                args.json_out.write_text(json.dumps(stats.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
                print(f"已写入脱敏统计: {args.json_out}")
            return 0

        if args.command == "demo":
            stats = build_demo_stats(year=args.year)
            print_stats_table(stats)
            files = build_artifacts(
                stats,
                args.out_dir,
                modes=args.modes,
                export_png=args.png,
                export_mp4=args.mp4,
            )
            print("已生成示例产物:")
            for f in files:
                print(f"  - {f}")
            return 0

        if args.command == "build":
            if args.from_stats:
                raw = json.loads(args.from_stats.read_text(encoding="utf-8"))
                stats = YearStats.from_dict(raw)
            else:
                stats = scan_local_logs(
                    year=args.year,
                    claude_dir=args.claude_dir,
                    codex_dirs=args.codex_dir,
                    gemini_dir=args.gemini_dir,
                    subscription_usd=args.subscription_usd,
                )
            print_stats_table(stats)
            files = build_artifacts(
                stats,
                args.out_dir,
                modes=args.modes,
                export_png=args.png,
                export_mp4=args.mp4,
            )
            print("已生成年度总结产物:")
            for f in files:
                print(f"  - {f}")
            return 0

    except (NoUsageDataError, FileNotFoundError, RuntimeError, ValueError, json.JSONDecodeError) as exc:
        print(f"错误: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
