"""Aggregated, privacy-safe data models for AI year-end recaps.

Only counts, dates, clock times, model names, and anonymized battle peaks are stored here.
No prompts, project paths, repository names, or source code ever enter these structures.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class SourceSummary:
    name: str
    files_scanned: int
    files_skipped: int
    records_matched: int
    tokens: int
    warnings: list[str] = field(default_factory=list)


@dataclass
class ModelStat:
    model: str
    family: str
    first_seen: str  # YYYY-MM-DD
    last_seen: str  # YYYY-MM-DD
    tokens: int
    input_tokens: int
    output_tokens: int
    cache_tokens: int
    calls: int
    estimated_usd: float


@dataclass
class QuarterProgress:
    quarter: str  # Q1..Q4
    user_turns: int
    tool_calls: int
    assistant_tokens: int
    steps_per_prompt: float


@dataclass
class BattlePeak:
    rank: int
    date: str  # YYYY-MM-DD
    start_clock: str  # HH:MM
    duration_hours: float
    tokens: int
    error_hits: int
    interrupt_hits: int
    models_count: int
    codename: str  # Purely time/intensity based, never project-identifying


@dataclass
class TrackItem:
    number: int
    title: str
    timestamp: str  # e.g. 0:04
    note: str


@dataclass
class YearStats:
    year: int
    is_demo: bool
    sources: list[SourceSummary]
    models: list[ModelStat]

    # Core totals
    total_tokens: int
    input_tokens: int
    output_tokens: int
    cache_tokens: int
    active_days: int
    longest_streak: int
    first_active_day: str
    busiest_day: str
    busiest_day_tokens: int
    busiest_day_multiple: float
    daily_tokens: dict[str, int]  # YYYY-MM-DD -> tokens
    monthly_tokens: list[int]  # 12 entries (Jan..Dec)

    # Mode 1 & 2: Boss roast + Thermal receipt
    late_night_prompts: int  # 00:00 - 05:00 local time
    latest_prompt_clock: str  # e.g. "04:57"
    interrupts: int  # ESC / aborted turns
    redo_prompts: int  # "不对/重做/还是不行/wrong/redo"
    continue_prompts: int
    subagents_spawned: int
    agent_messages: int
    total_commands: int
    ai_praise_count: int  # AI saying "好问题/你说得对/Great question/You're absolutely right"
    user_thanks_count: int
    longest_thought_minutes: float
    estimated_api_usd: float
    annual_subscription_usd: float
    roi_multiplier: float

    # Mode 3: Cybernetic brain scan
    execution_tools: int
    retrieval_tools: int
    orchestration_tools: int
    execution_pct: int
    retrieval_pct: int
    orchestration_pct: int
    quarters: list[QuarterProgress]
    q1_steps_per_prompt: float
    q4_steps_per_prompt: float
    max_autonomous_chain: int
    evolution_rank: str

    # Mode 4: Flight black-box battles
    battle_peaks: list[BattlePeak]
    longest_error_loop: int
    peak_concurrent_agents: int

    # Mode 5: Vinyl concept album
    tracks: list[TrackItem]

    # Transparency / non-silent errors
    scan_warnings: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> YearStats:
        return cls(
            year=int(data["year"]),
            is_demo=bool(data.get("is_demo", False)),
            sources=[SourceSummary(**s) for s in data.get("sources", [])],
            models=[ModelStat(**m) for m in data.get("models", [])],
            total_tokens=int(data["total_tokens"]),
            input_tokens=int(data["input_tokens"]),
            output_tokens=int(data["output_tokens"]),
            cache_tokens=int(data["cache_tokens"]),
            active_days=int(data["active_days"]),
            longest_streak=int(data["longest_streak"]),
            first_active_day=str(data["first_active_day"]),
            busiest_day=str(data["busiest_day"]),
            busiest_day_tokens=int(data["busiest_day_tokens"]),
            busiest_day_multiple=float(data["busiest_day_multiple"]),
            daily_tokens={str(k): int(v) for k, v in data.get("daily_tokens", {}).items()},
            monthly_tokens=[int(x) for x in data.get("monthly_tokens", [0] * 12)],
            late_night_prompts=int(data["late_night_prompts"]),
            latest_prompt_clock=str(data["latest_prompt_clock"]),
            interrupts=int(data["interrupts"]),
            redo_prompts=int(data["redo_prompts"]),
            continue_prompts=int(data["continue_prompts"]),
            subagents_spawned=int(data["subagents_spawned"]),
            agent_messages=int(data["agent_messages"]),
            total_commands=int(data["total_commands"]),
            ai_praise_count=int(data["ai_praise_count"]),
            user_thanks_count=int(data["user_thanks_count"]),
            longest_thought_minutes=float(data["longest_thought_minutes"]),
            estimated_api_usd=float(data["estimated_api_usd"]),
            annual_subscription_usd=float(data["annual_subscription_usd"]),
            roi_multiplier=float(data["roi_multiplier"]),
            execution_tools=int(data["execution_tools"]),
            retrieval_tools=int(data["retrieval_tools"]),
            orchestration_tools=int(data["orchestration_tools"]),
            execution_pct=int(data["execution_pct"]),
            retrieval_pct=int(data["retrieval_pct"]),
            orchestration_pct=int(data["orchestration_pct"]),
            quarters=[QuarterProgress(**q) for q in data.get("quarters", [])],
            q1_steps_per_prompt=float(data["q1_steps_per_prompt"]),
            q4_steps_per_prompt=float(data["q4_steps_per_prompt"]),
            max_autonomous_chain=int(data["max_autonomous_chain"]),
            evolution_rank=str(data["evolution_rank"]),
            battle_peaks=[BattlePeak(**b) for b in data.get("battle_peaks", [])],
            longest_error_loop=int(data["longest_error_loop"]),
            peak_concurrent_agents=int(data["peak_concurrent_agents"]),
            tracks=[TrackItem(**t) for t in data.get("tracks", [])],
            scan_warnings=[str(w) for w in data.get("scan_warnings", [])],
        )
