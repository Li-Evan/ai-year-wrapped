"""Synthetic demo dataset for previewing all 5 modes without touching real user logs."""

from __future__ import annotations

import datetime as dt
import math

from .models import BattlePeak, ModelStat, QuarterProgress, SourceSummary, TrackItem, YearStats


def build_demo_stats(year: int = 2026) -> YearStats:
    """Return a deterministic, privacy-free synthetic YearStats fixture."""
    start = dt.date(year, 3, 11)
    end = dt.date(year, 12, 4)
    daily: dict[str, int] = {}
    monthly = [0] * 12

    day = start
    idx = 0
    while day <= end:
        # Organic surge pattern with notable late-year peaks
        base = 24_000_000 + int(45_000_000 * (idx / 270.0))
        wave = int(28_000_000 * (0.5 + 0.5 * math.sin(idx * 0.27)) * (0.6 + 0.4 * math.cos(idx * 0.09)))
        val = base + wave
        if day == dt.date(year, 11, 21):
            val = 2_600_000_000
        elif day == dt.date(year, 8, 3):
            val = 980_000_000
        elif day == dt.date(year, 10, 14):
            val = 760_000_000
        elif day.weekday() == 6 and idx % 3 == 0:
            val = 0
        if val > 0:
            daily[day.isoformat()] = val
            monthly[day.month - 1] += val
        day += dt.timedelta(days=1)
        idx += 1

    total_tokens = sum(daily.values())
    models = [
        ModelStat(
            model="claude-opus-5-5",
            family="Claude",
            first_seen=f"{year}-03-11",
            last_seen=f"{year}-12-04",
            tokens=int(total_tokens * 0.46),
            input_tokens=int(total_tokens * 0.05),
            output_tokens=int(total_tokens * 0.03),
            cache_tokens=int(total_tokens * 0.38),
            calls=14_820,
            estimated_usd=4_210.00,
        ),
        ModelStat(
            model="gpt-6-luna",
            family="GPT",
            first_seen=f"{year}-05-18",
            last_seen=f"{year}-12-03",
            tokens=int(total_tokens * 0.33),
            input_tokens=int(total_tokens * 0.04),
            output_tokens=int(total_tokens * 0.02),
            cache_tokens=int(total_tokens * 0.27),
            calls=9_410,
            estimated_usd=2_180.00,
        ),
        ModelStat(
            model="gemini-4-neon",
            family="Gemini",
            first_seen=f"{year}-09-02",
            last_seen=f"{year}-12-04",
            tokens=int(total_tokens * 0.21),
            input_tokens=int(total_tokens * 0.03),
            output_tokens=int(total_tokens * 0.02),
            cache_tokens=int(total_tokens * 0.16),
            calls=6_190,
            estimated_usd=1_050.00,
        ),
    ]

    battles = [
        BattlePeak(1, f"{year}-11-21", "01:14", 6.2, 2_600_000_000, 19, 28, 3, "11.21 凌晨 · 6.2h 红字围城"),
        BattlePeak(2, f"{year}-08-03", "00:40", 4.5, 980_000_000, 14, 17, 2, "08.03 凌晨 · 4.5h 马拉松攻坚"),
        BattlePeak(3, f"{year}-10-14", "22:08", 3.8, 760_000_000, 11, 15, 3, "10.14 深夜 · 3 模型联合救火"),
        BattlePeak(4, f"{year}-06-19", "23:35", 3.1, 520_000_000, 9, 12, 2, "06.19 深夜 · 3.1h 算力冲峰"),
        BattlePeak(5, f"{year}-04-28", "02:10", 2.4, 340_000_000, 7, 9, 1, "04.28 凌晨 · 2.4h 算力冲峰"),
    ]

    quarters = [
        QuarterProgress("Q1", 420, 1_260, int(total_tokens * 0.07), 3.0),
        QuarterProgress("Q2", 780, 9_360, int(total_tokens * 0.18), 12.0),
        QuarterProgress("Q3", 910, 34_580, int(total_tokens * 0.31), 38.0),
        QuarterProgress("Q4", 840, 67_200, int(total_tokens * 0.44), 80.0),
    ]

    tracks = [
        TrackItem(1, "First Contact (Mar 11)", "0:04", "第一条本地日志开启全年节奏"),
        TrackItem(2, "4:57 AM Still Prompting", "0:09", "最晚一次凌晨发问切入雨声底噪"),
        TrackItem(3, "204× ESC (Interrupted Mix)", "0:15", "每次打断触发黑胶刮碟卡顿"),
        TrackItem(4, "1,012 Interns in the Room", "0:22", "高并发月份鼓点与合成器叠层"),
        TrackItem(5, "Only 10 Thank-Yous (Outro)", "0:30", "全年尾声渐弱收束"),
    ]

    return YearStats(
        year=year,
        is_demo=True,
        sources=[
            SourceSummary("Claude Code (Demo)", 180, 0, 14_820, models[0].tokens),
            SourceSummary("Codex CLI (Demo)", 112, 0, 9_410, models[1].tokens),
            SourceSummary("Gemini CLI (Demo)", 64, 0, 6_190, models[2].tokens),
        ],
        models=models,
        total_tokens=total_tokens,
        input_tokens=sum(m.input_tokens for m in models),
        output_tokens=sum(m.output_tokens for m in models),
        cache_tokens=sum(m.cache_tokens for m in models),
        active_days=len(daily),
        longest_streak=70,
        first_active_day=f"{year}-03-11",
        busiest_day=f"{year}-11-21",
        busiest_day_tokens=2_600_000_000,
        busiest_day_multiple=32.0,
        daily_tokens=daily,
        monthly_tokens=monthly,
        late_night_prompts=52,
        latest_prompt_clock="04:57",
        interrupts=204,
        redo_prompts=159,
        continue_prompts=142,
        subagents_spawned=1_012,
        agent_messages=4_507,
        total_commands=36_414,
        ai_praise_count=418,
        user_thanks_count=10,
        longest_thought_minutes=23.0,
        estimated_api_usd=7_440.00,
        annual_subscription_usd=240.00,
        roi_multiplier=31.0,
        execution_tools=64_200,
        retrieval_tools=31_400,
        orchestration_tools=16_800,
        execution_pct=92,
        retrieval_pct=74,
        orchestration_pct=61,
        quarters=quarters,
        q1_steps_per_prompt=3.0,
        q4_steps_per_prompt=80.0,
        max_autonomous_chain=46,
        evolution_rank="L4 异步指挥官",
        battle_peaks=battles,
        longest_error_loop=14,
        peak_concurrent_agents=13,
        tracks=tracks,
        scan_warnings=[],
    )
