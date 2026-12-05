"""Privacy-first local AI coding agent log scanner.

Reads local session logs from Claude Code, Codex CLI, and Gemini CLI strictly read-only.
Never reads credentials. Discards all raw prompt/response text immediately after fixed-wordlist matching.
"""

from __future__ import annotations

import datetime as dt
import io
import json
import re
import shutil
import subprocess
from collections import defaultdict
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .models import BattlePeak, ModelStat, QuarterProgress, SourceSummary, TrackItem, YearStats
from .pricing import detect_model_family, estimate_cost_usd, normalize_model_name

# Fixed wordlists — matched in memory and immediately discarded; only counts are kept.
THANKS_RE = re.compile(
    r"(?:谢谢|感谢|辛苦了|多谢|\bthanks\b|\bthank\s+you\b|\bthx\b|\bty\b)",
    re.IGNORECASE,
)
REDO_RE = re.compile(
    r"(?:不对|重做|重新来|不是这样|还是不行|搞错了|回滚|\bwrong\b|\bredo\b|\bstart\s+over\b|\bnot\s+what\s+i\b|\brevert\b)",
    re.IGNORECASE,
)
CONTINUE_RE = re.compile(
    r"(?:继续|接着|往下|别停|\bcontinue\b|\bgo\s+on\b|\bkeep\s+going\b)",
    re.IGNORECASE,
)
PRAISE_RE = re.compile(
    r"(?:好问题|好主意|你说得对|完全正确|抓得非常准|问得好|"
    r"great\s+question|good\s+question|you'?re\s+absolutely\s+right|"
    r"excellent\s+point|great\s+catch|spot\s+on)",
    re.IGNORECASE,
)
ERROR_SIGNAL_RE = re.compile(
    r"(?:traceback\s+\(most\s+recent|syntaxerror|typeerror|runtimeerror|command\s+failed|"
    r"exit\s+code\s+[1-9]|assertionerror|\bfailed\b|\berror:)",
    re.IGNORECASE,
)

EXECUTION_TOOLS = frozenset(
    {
        "bash",
        "shell",
        "exec_command",
        "run_command",
        "powershell",
        "edit",
        "write",
        "write_file",
        "edit_file",
        "apply_patch",
        "notebookedit",
        "multi_edit",
    }
)
RETRIEVAL_TOOLS = frozenset(
    {
        "read",
        "read_file",
        "grep",
        "glob",
        "search",
        "websearch",
        "webfetch",
        "search_web",
        "find_by_name",
        "grep_search",
        "list_dir",
        "view_file",
    }
)
ORCHESTRATION_TOOLS = frozenset(
    {
        "agent",
        "task",
        "spawn_agent",
        "invoke_subagent",
        "delegate_task",
        "sendmessage",
        "send_message",
        "skill",
        "swarm",
        "run_workflow",
    }
)
COMMAND_TOOLS = frozenset({"bash", "shell", "exec_command", "run_command", "powershell"})
SUBAGENT_TOOLS = frozenset({"agent", "task", "spawn_agent", "invoke_subagent", "delegate_task"})
MESSAGE_TOOLS = frozenset({"sendmessage", "send_message"})


class NoUsageDataError(RuntimeError):
    """Raised when local log directories contain no matching usage data for the target year."""


@dataclass
class _ModelBucket:
    first_seen: str = "9999-99-99"
    last_seen: str = "0000-00-00"
    input_tokens: int = 0
    output_tokens: int = 0
    cache_tokens: int = 0
    calls: int = 0

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens + self.cache_tokens


@dataclass
class _HourBucket:
    tokens: int = 0
    errors: int = 0
    interrupts: int = 0
    models: set[str] = field(default_factory=set)


@dataclass
class _SessionActivity:
    max_error_streak: int = 0
    max_auto_chain: int = 0


def _parse_iso_local(raw: Any) -> dt.datetime | None:
    if raw is None:
        return None
    if isinstance(raw, (int, float)):
        ts = float(raw)
        if ts > 1e12:
            ts /= 1000.0
        try:
            return dt.datetime.fromtimestamp(ts).astimezone()
        except (OSError, OverflowError, ValueError):
            return None
    if not isinstance(raw, str) or not raw.strip():
        return None
    text = raw.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        parsed = dt.datetime.fromisoformat(text)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=dt.datetime.now().astimezone().tzinfo)
    return parsed.astimezone()


def _iter_jsonl_lines(path: Path) -> Iterator[str]:
    if path.suffix == ".zst":
        # Prefer Python 3.14 stdlib compression.zstd, then zstandard package, then zstd CLI.
        try:
            from compression import zstd as py_zstd  # type: ignore[import-not-found]

            with py_zstd.open(path, "rt", encoding="utf-8", errors="replace") as fh:
                yield from fh
            return
        except ImportError:
            pass

        try:
            import zstandard  # type: ignore[import-not-found]

            dctx = zstandard.ZstdDecompressor()
            with path.open("rb") as raw_fh:
                with dctx.stream_reader(raw_fh) as reader:
                    text_stream = io.TextIOWrapper(reader, encoding="utf-8", errors="replace")
                    yield from text_stream
            return
        except ImportError:
            pass

        zstd_bin = shutil.which("zstd")
        if zstd_bin:
            proc = subprocess.run(
                [zstd_bin, "-dc", str(path)],
                capture_output=True,
                text=True,
                errors="replace",
                check=False,
            )
            if proc.returncode != 0:
                raise RuntimeError(f"zstd 解压失败 ({path.name}): {proc.stderr.strip()}")
            yield from proc.stdout.splitlines()
            return

        raise RuntimeError(
            f"无法读取 .zst 归档日志 ({path.name})：请安装 zstandard (`uv pip install zstandard`) 或系统 zstd 命令"
        )

    with path.open("r", encoding="utf-8", errors="replace") as fh:
        yield from fh


def _extract_text_from_content(content: Any) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts: list[str] = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict):
                itype = item.get("type")
                if itype in ("text", "input_text", "output_text") and isinstance(item.get("text"), str):
                    parts.append(item["text"])
        return "\n".join(parts)
    return ""


def _tool_category(tool_name: str) -> str:
    low = tool_name.lower()
    if low in EXECUTION_TOOLS or any(k in low for k in ("bash", "shell", "exec", "write", "edit", "patch")):
        return "execution"
    if low in ORCHESTRATION_TOOLS or any(k in low for k in ("agent", "subagent", "delegate", "swarm", "skill")):
        return "orchestration"
    if low in RETRIEVAL_TOOLS or any(k in low for k in ("read", "search", "grep", "glob", "fetch", "list", "view")):
        return "retrieval"
    return "execution"


class _LogAccumulator:
    def __init__(self, year: int, subscription_usd: float) -> None:
        self.year = year
        self.subscription_usd = subscription_usd
        self.models: dict[str, _ModelBucket] = defaultdict(_ModelBucket)
        self.daily_tokens: dict[str, int] = defaultdict(int)
        self.monthly_tokens: list[int] = [0] * 12
        self.sources: list[SourceSummary] = []
        self.warnings: list[str] = []

        self.late_night_prompts = 0
        self.latest_night_minutes = -1  # minutes past midnight in [0, 300)
        self.interrupts = 0
        self.redo_prompts = 0
        self.continue_prompts = 0
        self.subagents_spawned = 0
        self.agent_messages = 0
        self.total_commands = 0
        self.ai_praise_count = 0
        self.user_thanks_count = 0
        self.longest_thought_ms = 0.0

        self.execution_tools = 0
        self.retrieval_tools = 0
        self.orchestration_tools = 0
        self.q_user_turns = [0, 0, 0, 0]
        self.q_tool_calls = [0, 0, 0, 0]
        self.q_assistant_tokens = [0, 0, 0, 0]

        self.sessions: list[_SessionActivity] = []
        self.hourly: dict[dt.datetime, _HourBucket] = defaultdict(_HourBucket)
        self.intervals: list[tuple[float, float]] = []  # for concurrent agent peak

    def _hour_key(self, ts: dt.datetime) -> dt.datetime:
        return ts.replace(minute=0, second=0, microsecond=0)

    def record_usage(
        self,
        ts: dt.datetime,
        model: str,
        input_tokens: int,
        output_tokens: int,
        cache_tokens: int,
    ) -> int:
        if ts.year != self.year:
            return 0
        total = max(0, input_tokens) + max(0, output_tokens) + max(0, cache_tokens)
        if total <= 0:
            return 0
        day = ts.strftime("%Y-%m-%d")
        bucket = self.models[model]
        if day < bucket.first_seen:
            bucket.first_seen = day
        if day > bucket.last_seen:
            bucket.last_seen = day
        bucket.input_tokens += max(0, input_tokens)
        bucket.output_tokens += max(0, output_tokens)
        bucket.cache_tokens += max(0, cache_tokens)
        bucket.calls += 1

        self.daily_tokens[day] += total
        self.monthly_tokens[ts.month - 1] += total
        q = (ts.month - 1) // 3
        self.q_assistant_tokens[q] += total

        hb = self.hourly[self._hour_key(ts)]
        hb.tokens += total
        hb.models.add(model)
        return total

    def record_error(self, ts: dt.datetime) -> None:
        if ts.year == self.year:
            self.hourly[self._hour_key(ts)].errors += 1

    def record_interrupt(self, ts: dt.datetime) -> None:
        if ts.year == self.year:
            self.interrupts += 1
            self.hourly[self._hour_key(ts)].interrupts += 1

    def record_user_prompt(self, ts: dt.datetime, text: str) -> None:
        if ts.year != self.year:
            return
        q = (ts.month - 1) // 3
        self.q_user_turns[q] += 1
        if 0 <= ts.hour < 5:
            self.late_night_prompts += 1
            mins = ts.hour * 60 + ts.minute
            if mins > self.latest_night_minutes:
                self.latest_night_minutes = mins
        if text:
            if THANKS_RE.search(text):
                self.user_thanks_count += 1
            if REDO_RE.search(text):
                self.redo_prompts += 1
            if CONTINUE_RE.search(text):
                self.continue_prompts += 1

    def record_assistant_text(self, ts: dt.datetime, text: str) -> None:
        if ts.year != self.year or not text:
            return
        if PRAISE_RE.search(text):
            self.ai_praise_count += 1

    def record_tool_call(self, ts: dt.datetime, tool_name: str) -> None:
        if ts.year != self.year or not tool_name:
            return
        low = tool_name.lower()
        q = (ts.month - 1) // 3
        self.q_tool_calls[q] += 1
        cat = _tool_category(low)
        if cat == "execution":
            self.execution_tools += 1
        elif cat == "retrieval":
            self.retrieval_tools += 1
        else:
            self.orchestration_tools += 1

        if low in COMMAND_TOOLS or low.endswith("_command"):
            self.total_commands += 1
        if low in SUBAGENT_TOOLS:
            self.subagents_spawned += 1
        if low in MESSAGE_TOOLS:
            self.agent_messages += 1

    def finalize_session(self, session: _SessionActivity | None, timestamps: list[float]) -> None:
        if session is None:
            return
        if session.max_error_streak > 0 or session.max_auto_chain > 0:
            self.sessions.append(session)
        # Convert sorted timestamps into active bursts (gap <= 300s stays same active interval).
        if not timestamps:
            return
        timestamps.sort()
        seg_start = timestamps[0]
        seg_end = timestamps[0] + 30.0
        for t in timestamps[1:]:
            if t - seg_end <= 300.0:
                seg_end = max(seg_end, t + 30.0)
            else:
                self.intervals.append((seg_start, seg_end))
                seg_start = t
                seg_end = t + 30.0
        self.intervals.append((seg_start, seg_end))


def _scan_claude_dir(root: Path, acc: _LogAccumulator) -> SourceSummary:
    summary = SourceSummary(name="Claude Code", files_scanned=0, files_skipped=0, records_matched=0, tokens=0)
    if not root.exists():
        return summary

    year_prefix = f'"{acc.year}-'
    for path in sorted(root.rglob("*.jsonl")):
        if not path.is_file():
            continue
        summary.files_scanned += 1
        # Deduplicate streaming assistant chunks by message.id within the same file.
        msg_usage: dict[str, tuple[dt.datetime, str, int, int, int]] = {}
        session = _SessionActivity()
        ts_points: list[float] = []
        current_err_streak = 0
        current_auto_chain = 0

        try:
            for line in _iter_jsonl_lines(path):
                if year_prefix not in line:
                    continue
                if '"type":"assistant"' not in line and '"type": "assistant"' not in line:
                    if '"type":"user"' not in line and '"type": "user"' not in line:
                        continue
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if not isinstance(rec, dict):
                    continue

                ts = _parse_iso_local(rec.get("timestamp"))
                if ts is None or ts.year != acc.year:
                    continue
                summary.records_matched += 1
                ts_points.append(ts.timestamp())

                think_ms = rec.get("thinkingDurationMs")
                if isinstance(think_ms, (int, float)) and think_ms > acc.longest_thought_ms:
                    acc.longest_thought_ms = float(think_ms)

                rtype = rec.get("type")
                msg = rec.get("message") if isinstance(rec.get("message"), dict) else {}
                content = msg.get("content")

                if rtype == "user":
                    text = _extract_text_from_content(content)
                    if "[Request interrupted by user" in text:
                        acc.record_interrupt(ts)
                        current_auto_chain = 0
                    elif isinstance(content, list) and any(
                        isinstance(x, dict) and x.get("type") == "tool_result" for x in content
                    ):
                        has_err = False
                        for item in content:
                            if isinstance(item, dict) and item.get("type") == "tool_result":
                                if item.get("is_error") or ERROR_SIGNAL_RE.search(str(item.get("content", ""))[:600]):
                                    has_err = True
                        if has_err:
                            acc.record_error(ts)
                            current_err_streak += 1
                            session.max_error_streak = max(session.max_error_streak, current_err_streak)
                        else:
                            current_err_streak = 0
                    else:
                        current_auto_chain = 0
                        current_err_streak = 0
                        acc.record_user_prompt(ts, text)

                elif rtype == "assistant":
                    model = normalize_model_name(msg.get("model"))
                    usage = msg.get("usage") if isinstance(msg.get("usage"), dict) else None
                    if model and usage:
                        in_tok = int(usage.get("input_tokens") or 0)
                        out_tok = int(usage.get("output_tokens") or 0)
                        cache_tok = int(usage.get("cache_creation_input_tokens") or 0) + int(
                            usage.get("cache_read_input_tokens") or 0
                        )
                        msg_id = str(msg.get("id") or rec.get("uuid") or f"line-{summary.records_matched}")
                        prev = msg_usage.get(msg_id)
                        tot_new = in_tok + out_tok + cache_tok
                        if prev is None or tot_new > (prev[2] + prev[3] + prev[4]):
                            msg_usage[msg_id] = (ts, model, in_tok, out_tok, cache_tok)

                    if isinstance(content, list):
                        for item in content:
                            if not isinstance(item, dict):
                                continue
                            itype = item.get("type")
                            if itype == "tool_use":
                                tname = str(item.get("name") or "")
                                if tname:
                                    acc.record_tool_call(ts, tname)
                                    current_auto_chain += 1
                                    session.max_auto_chain = max(session.max_auto_chain, current_auto_chain)
                            elif itype == "text":
                                acc.record_assistant_text(ts, str(item.get("text") or ""))
                    elif isinstance(content, str):
                        acc.record_assistant_text(ts, content)
        except OSError as exc:
            summary.files_skipped += 1
            summary.warnings.append(f"跳过不可读文件 {path.name}: {exc}")
            continue

        for ts, model, in_tok, out_tok, cache_tok in msg_usage.values():
            summary.tokens += acc.record_usage(ts, model, in_tok, out_tok, cache_tok)
        acc.finalize_session(session, ts_points)

    return summary


def _scan_codex_dirs(roots: list[Path], acc: _LogAccumulator) -> SourceSummary:
    summary = SourceSummary(name="Codex CLI", files_scanned=0, files_skipped=0, records_matched=0, tokens=0)
    files: list[Path] = []
    for root in roots:
        if root.exists():
            files.extend(
                p
                for p in root.rglob("*")
                if p.is_file() and (p.name.endswith(".jsonl") or p.name.endswith(".jsonl.zst"))
            )
    files.sort()

    year_prefix = f'"{acc.year}-'
    zstd_warned = False
    for path in files:
        summary.files_scanned += 1
        session = _SessionActivity()
        ts_points: list[float] = []
        current_model = "gpt-codex"
        prev_totals = (0, 0, 0)  # (input_non_cached, output, cached)
        current_err_streak = 0
        current_auto_chain = 0

        try:
            for line in _iter_jsonl_lines(path):
                if year_prefix not in line:
                    continue
                if '"world_state"' in line or '"reasoning"' in line or '"additional_tools"' in line:
                    continue
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if not isinstance(rec, dict):
                    continue

                ts = _parse_iso_local(rec.get("timestamp"))
                if ts is None or ts.year != acc.year:
                    continue
                summary.records_matched += 1
                ts_points.append(ts.timestamp())

                rtype = rec.get("type")
                payload = rec.get("payload") if isinstance(rec.get("payload"), dict) else {}

                if rtype == "turn_context":
                    m = normalize_model_name(payload.get("model"))
                    if m:
                        current_model = m

                elif rtype == "event_msg":
                    ptype = payload.get("type")
                    if ptype == "token_count":
                        info = payload.get("info") if isinstance(payload.get("info"), dict) else {}
                        tot = info.get("total_token_usage") if isinstance(info.get("total_token_usage"), dict) else None
                        last = info.get("last_token_usage") if isinstance(info.get("last_token_usage"), dict) else None
                        if tot:
                            cached = int(tot.get("cached_input_tokens") or 0) + int(
                                tot.get("cache_write_input_tokens") or 0
                            )
                            raw_in = int(tot.get("input_tokens") or 0)
                            non_cached_in = max(0, raw_in - cached)
                            out_t = int(tot.get("output_tokens") or 0)
                            d_in = max(0, non_cached_in - prev_totals[0])
                            d_out = max(0, out_t - prev_totals[1])
                            d_cache = max(0, cached - prev_totals[2])
                            prev_totals = (
                                max(prev_totals[0], non_cached_in),
                                max(prev_totals[1], out_t),
                                max(prev_totals[2], cached),
                            )
                            summary.tokens += acc.record_usage(ts, current_model, d_in, d_out, d_cache)
                        elif last:
                            cached = int(last.get("cached_input_tokens") or 0) + int(
                                last.get("cache_write_input_tokens") or 0
                            )
                            raw_in = int(last.get("input_tokens") or 0)
                            non_cached_in = max(0, raw_in - cached)
                            out_t = int(last.get("output_tokens") or 0)
                            summary.tokens += acc.record_usage(ts, current_model, non_cached_in, out_t, cached)
                    elif ptype == "turn_aborted" and payload.get("reason") == "interrupted":
                        acc.record_interrupt(ts)
                        current_auto_chain = 0
                    elif ptype == "task_complete":
                        dur_ms = payload.get("duration_ms")
                        if isinstance(dur_ms, (int, float)) and dur_ms > acc.longest_thought_ms:
                            acc.longest_thought_ms = float(dur_ms)

                elif rtype == "response_item":
                    ptype = payload.get("type")
                    if ptype in ("custom_tool_call", "function_call"):
                        tname = str(payload.get("name") or "")
                        if tname:
                            acc.record_tool_call(ts, tname)
                            current_auto_chain += 1
                            session.max_auto_chain = max(session.max_auto_chain, current_auto_chain)
                    elif ptype in ("custom_tool_call_output", "function_call_output"):
                        out_preview = str(payload.get("output") or "")[:600]
                        if ERROR_SIGNAL_RE.search(out_preview):
                            acc.record_error(ts)
                            current_err_streak += 1
                            session.max_error_streak = max(session.max_error_streak, current_err_streak)
                        else:
                            current_err_streak = 0
                    elif ptype == "message":
                        role = payload.get("role")
                        text = _extract_text_from_content(payload.get("content"))
                        if role == "user":
                            current_auto_chain = 0
                            current_err_streak = 0
                            acc.record_user_prompt(ts, text)
                        elif role == "assistant":
                            acc.record_assistant_text(ts, text)
        except (OSError, RuntimeError) as exc:
            summary.files_skipped += 1
            if ".zst" in str(exc):
                if not zstd_warned:
                    summary.warnings.append(str(exc))
                    zstd_warned = True
            else:
                summary.warnings.append(f"跳过不可读文件 {path.name}: {exc}")
            continue

        acc.finalize_session(session, ts_points)

    return summary


def _scan_gemini_dir(root: Path, acc: _LogAccumulator) -> SourceSummary:
    summary = SourceSummary(name="Gemini CLI", files_scanned=0, files_skipped=0, records_matched=0, tokens=0)
    if not root.exists():
        return summary

    for path in sorted(root.rglob("*.json")):
        if not path.is_file() or "chat" not in str(path).lower():
            continue
        summary.files_scanned += 1
        try:
            data = json.loads(path.read_text(encoding="utf-8", errors="replace"))
        except (OSError, json.JSONDecodeError) as exc:
            summary.files_skipped += 1
            summary.warnings.append(f"跳过不可读文件 {path.name}: {exc}")
            continue

        messages = data.get("messages") if isinstance(data, dict) else None
        if not isinstance(messages, list):
            continue

        session = _SessionActivity()
        ts_points: list[float] = []
        for msg in messages:
            if not isinstance(msg, dict):
                continue
            ts = _parse_iso_local(msg.get("timestamp"))
            if ts is None or ts.year != acc.year:
                continue
            summary.records_matched += 1
            ts_points.append(ts.timestamp())

            mtype = str(msg.get("type") or msg.get("role") or "").lower()
            text = _extract_text_from_content(msg.get("content"))
            if mtype == "user":
                acc.record_user_prompt(ts, text)
            elif mtype in ("gemini", "assistant", "model"):
                acc.record_assistant_text(ts, text)
                tokens_obj = msg.get("tokens") if isinstance(msg.get("tokens"), dict) else {}
                model = normalize_model_name(msg.get("model")) or "gemini-cli"
                in_tok = int(tokens_obj.get("input") or 0)
                out_tok = int(tokens_obj.get("output") or 0) + int(tokens_obj.get("thoughts") or 0)
                cache_tok = int(tokens_obj.get("cached") or 0)
                summary.tokens += acc.record_usage(ts, model, in_tok, out_tok, cache_tok)
                for tc in msg.get("toolCalls") or []:
                    if isinstance(tc, dict) and tc.get("name"):
                        acc.record_tool_call(ts, str(tc["name"]))
        acc.finalize_session(session, ts_points)

    return summary


def _compute_longest_streak(days: list[str]) -> int:
    if not days:
        return 0
    dates = sorted(dt.date.fromisoformat(d) for d in set(days))
    best = 1
    cur = 1
    for prev, nxt in zip(dates, dates[1:], strict=False):
        if (nxt - prev).days == 1:
            cur += 1
            best = max(best, cur)
        else:
            cur = 1
    return best


def _compute_peak_concurrency(intervals: list[tuple[float, float]]) -> int:
    if not intervals:
        return 0
    events: list[tuple[float, int]] = []
    for start, end in intervals:
        events.append((start, 1))
        events.append((end, -1))
    events.sort(key=lambda item: (item[0], item[1]))
    cur = 0
    peak = 0
    for _, delta in events:
        cur += delta
        if cur > peak:
            peak = cur
    return peak


def _build_battle_peaks(hourly: dict[dt.datetime, _HourBucket]) -> list[BattlePeak]:
    """Cluster strictly contiguous active hours (<= 16h cap) into distinct-day battle sprints."""
    if not hourly:
        return []
    ordered_hours = sorted(hourly.keys())
    sprints: list[tuple[dt.datetime, dt.datetime, _HourBucket]] = []

    for hr in ordered_hours:
        hb = hourly[hr]
        if sprints:
            s_start, s_end, acc_b = sprints[-1]
            gap_h = (hr - s_end).total_seconds() / 3600.0
            span_h = (hr - s_start).total_seconds() / 3600.0 + 1.0
            if gap_h <= 1.0 and span_h <= 16.0:
                acc_b.tokens += hb.tokens
                acc_b.errors += hb.errors
                acc_b.interrupts += hb.interrupts
                acc_b.models |= hb.models
                sprints[-1] = (s_start, hr, acc_b)
                continue
        sprints.append(
            (
                hr,
                hr,
                _HourBucket(
                    tokens=hb.tokens,
                    errors=hb.errors,
                    interrupts=hb.interrupts,
                    models=set(hb.models),
                ),
            )
        )

    def intensity(item: tuple[dt.datetime, dt.datetime, _HourBucket]) -> float:
        s_start, s_end, b = item
        dur_h = (s_end - s_start).total_seconds() / 3600.0 + 1.0
        return (b.tokens / 1_000_000.0) + b.errors * 4.0 + b.interrupts * 3.0 + dur_h * 5.0

    # Keep at most one top battle per calendar day so peaks spread cleanly across the year.
    chosen: list[tuple[dt.datetime, dt.datetime, _HourBucket]] = []
    seen_days: set[str] = set()
    for item in sorted(sprints, key=intensity, reverse=True):
        day_key = item[0].strftime("%Y-%m-%d")
        if day_key in seen_days:
            continue
        seen_days.add(day_key)
        chosen.append(item)
        if len(chosen) == 5:
            break

    peaks: list[BattlePeak] = []
    for rank, (s_start, s_end, b) in enumerate(chosen, start=1):
        dur_h = round((s_end - s_start).total_seconds() / 3600.0 + 1.0, 1)
        mmdd = s_start.strftime("%m.%d")
        hour = s_start.hour
        if 0 <= hour < 5:
            slot = "凌晨"
        elif 5 <= hour < 12:
            slot = "清早"
        elif 12 <= hour < 19:
            slot = "午后"
        else:
            slot = "深夜"
        if b.errors >= 10:
            tag = f"{dur_h:.0f}h 红字围城"
        elif len(b.models) >= 3:
            tag = f"{len(b.models)} 模型联合救火"
        elif dur_h >= 4.0:
            tag = f"{dur_h:.0f}h 马拉松攻坚"
        else:
            tag = f"{dur_h:.0f}h 算力冲峰"
        peaks.append(
            BattlePeak(
                rank=rank,
                date=s_start.strftime("%Y-%m-%d"),
                start_clock=s_start.strftime("%H:%M"),
                duration_hours=dur_h,
                tokens=b.tokens,
                error_hits=b.errors,
                interrupt_hits=b.interrupts,
                models_count=max(1, len(b.models)),
                codename=f"{mmdd} {slot} · {tag}",
            )
        )
    return peaks


def _build_tracks(
    first_day: str,
    latest_clock: str,
    interrupts: int,
    subagents: int,
    thanks: int,
    longest_thought_min: float,
) -> list[TrackItem]:
    try:
        first_label = dt.date.fromisoformat(first_day).strftime("%b %d")
    except ValueError:
        first_label = first_day
    tracks = [
        TrackItem(1, f"First Contact ({first_label})", "0:05", "第一条本地日志开启全年节奏"),
        TrackItem(2, f"{latest_clock} Still Prompting", "0:11", "最晚一次凌晨发问切入雨声底噪"),
        TrackItem(3, f"{interrupts:,}× ESC (Interrupted Mix)", "0:17", "每次打断触发黑胶刮碟卡顿"),
        TrackItem(
            4,
            f"{subagents:,} Interns in the Room" if subagents > 0 else f"{longest_thought_min:.0f}m Deep Thought",
            "0:23",
            "高并发月份鼓点与合成器叠层",
        ),
        TrackItem(5, f"Only {thanks:,} Thank-Yous (Outro)", "0:30", "全年尾声渐弱收束"),
    ]
    return tracks


def _evolution_rank(q4_steps: float, subagents: int, max_chain: int) -> str:
    if subagents >= 100 or max_chain >= 25 or q4_steps >= 15:
        return "L4 异步指挥官"
    if subagents >= 15 or max_chain >= 10 or q4_steps >= 6:
        return "L3 多 Agent 包工头"
    if q4_steps >= 2.0 or max_chain >= 4:
        return "L2 结对程序员"
    return "L1 聊天提问者"


def scan_local_logs(
    year: int = 2026,
    *,
    claude_dir: Path | None = None,
    codex_dirs: list[Path] | None = None,
    gemini_dir: Path | None = None,
    subscription_usd: float = 240.0,
) -> YearStats:
    """Scan local agent logs for the target year and return privacy-safe aggregated YearStats."""
    home = Path.home()
    c_dir = claude_dir if claude_dir is not None else home / ".claude" / "projects"
    x_dirs = (
        codex_dirs
        if codex_dirs is not None
        else [home / ".codex" / "sessions", home / ".codex" / "archived_sessions"]
    )
    g_dir = gemini_dir if gemini_dir is not None else home / ".gemini" / "tmp"

    acc = _LogAccumulator(year=year, subscription_usd=max(1.0, subscription_usd))
    sources = [
        _scan_claude_dir(c_dir, acc),
        _scan_codex_dirs(x_dirs, acc),
        _scan_gemini_dir(g_dir, acc),
    ]
    for s in sources:
        acc.warnings.extend(s.warnings)

    total_tokens = sum(b.total_tokens for b in acc.models.values())
    if total_tokens <= 0:
        checked = [str(c_dir), *[str(p) for p in x_dirs], str(g_dir)]
        raise NoUsageDataError(
            f"在 {year} 年未扫描到任何有效 Token 记录。\n"
            f"已检查目录：{', '.join(checked)}\n"
            f"你可以先运行 `ai-year-wrapped demo` 体验示例效果，或用 `--year` 切换年份 / `--claude-dir` 指定目录。"
        )

    model_stats: list[ModelStat] = []
    for name, b in sorted(acc.models.items(), key=lambda kv: kv[1].total_tokens, reverse=True):
        usd = estimate_cost_usd(name, b.input_tokens, b.output_tokens, b.cache_tokens)
        model_stats.append(
            ModelStat(
                model=name,
                family=detect_model_family(name),
                first_seen=b.first_seen,
                last_seen=b.last_seen,
                tokens=b.total_tokens,
                input_tokens=b.input_tokens,
                output_tokens=b.output_tokens,
                cache_tokens=b.cache_tokens,
                calls=b.calls,
                estimated_usd=usd,
            )
        )

    in_total = sum(m.input_tokens for m in model_stats)
    out_total = sum(m.output_tokens for m in model_stats)
    cache_total = sum(m.cache_tokens for m in model_stats)
    est_usd = round(sum(m.estimated_usd for m in model_stats), 2)
    roi = round(est_usd / acc.subscription_usd, 1)

    active_days_list = sorted(d for d, tok in acc.daily_tokens.items() if tok > 0)
    active_days = len(active_days_list)
    first_active_day = active_days_list[0] if active_days_list else f"{year}-01-01"
    longest_streak = _compute_longest_streak(active_days_list)

    busiest_day, busiest_tokens = max(acc.daily_tokens.items(), key=lambda kv: kv[1])
    sorted_vals = sorted(v for v in acc.daily_tokens.values() if v > 0)
    median_day = sorted_vals[len(sorted_vals) // 2] if sorted_vals else 1
    busiest_multiple = round(busiest_tokens / max(1, median_day), 1)

    if acc.latest_night_minutes >= 0:
        latest_clock = f"{acc.latest_night_minutes // 60:02d}:{acc.latest_night_minutes % 60:02d}"
    else:
        latest_clock = "23:59"

    # Brain outsourcing zones (normalized to a readable 25%..96% scale proportional to tool mix).
    total_tools = max(1, acc.execution_tools + acc.retrieval_tools + acc.orchestration_tools)
    exec_share = acc.execution_tools / total_tools
    retr_share = acc.retrieval_tools / total_tools
    orch_share = acc.orchestration_tools / total_tools
    exec_pct = min(98, max(20, int(round(35 + exec_share * 90))))
    retr_pct = min(96, max(18, int(round(28 + retr_share * 95))))
    orch_pct = min(95, max(12, int(round(18 + orch_share * 140))))

    quarters: list[QuarterProgress] = []
    for idx in range(4):
        ut = acc.q_user_turns[idx]
        tc = acc.q_tool_calls[idx]
        ratio = round(tc / ut, 1) if ut > 0 else 0.0
        quarters.append(
            QuarterProgress(
                quarter=f"Q{idx + 1}",
                user_turns=ut,
                tool_calls=tc,
                assistant_tokens=acc.q_assistant_tokens[idx],
                steps_per_prompt=ratio,
            )
        )
    non_zero_q = [q.steps_per_prompt for q in quarters if q.user_turns > 0]
    q1_steps = non_zero_q[0] if non_zero_q else 1.0
    q4_steps = non_zero_q[-1] if non_zero_q else q1_steps
    max_chain = max((s.max_auto_chain for s in acc.sessions), default=0)
    max_err_loop = max((s.max_error_streak for s in acc.sessions), default=0)
    peak_conc = _compute_peak_concurrency(acc.intervals)
    battle_peaks = _build_battle_peaks(acc.hourly)
    longest_thought_min = round(acc.longest_thought_ms / 60_000.0, 1)
    tracks = _build_tracks(
        first_active_day,
        latest_clock,
        acc.interrupts,
        acc.subagents_spawned,
        acc.user_thanks_count,
        longest_thought_min,
    )

    return YearStats(
        year=year,
        is_demo=False,
        sources=sources,
        models=model_stats,
        total_tokens=total_tokens,
        input_tokens=in_total,
        output_tokens=out_total,
        cache_tokens=cache_total,
        active_days=active_days,
        longest_streak=longest_streak,
        first_active_day=first_active_day,
        busiest_day=busiest_day,
        busiest_day_tokens=busiest_tokens,
        busiest_day_multiple=busiest_multiple,
        daily_tokens=dict(sorted(acc.daily_tokens.items())),
        monthly_tokens=acc.monthly_tokens,
        late_night_prompts=acc.late_night_prompts,
        latest_prompt_clock=latest_clock,
        interrupts=acc.interrupts,
        redo_prompts=acc.redo_prompts,
        continue_prompts=acc.continue_prompts,
        subagents_spawned=acc.subagents_spawned,
        agent_messages=acc.agent_messages,
        total_commands=acc.total_commands,
        ai_praise_count=acc.ai_praise_count,
        user_thanks_count=acc.user_thanks_count,
        longest_thought_minutes=longest_thought_min,
        estimated_api_usd=est_usd,
        annual_subscription_usd=acc.subscription_usd,
        roi_multiplier=roi,
        execution_tools=acc.execution_tools,
        retrieval_tools=acc.retrieval_tools,
        orchestration_tools=acc.orchestration_tools,
        execution_pct=exec_pct,
        retrieval_pct=retr_pct,
        orchestration_pct=orch_pct,
        quarters=quarters,
        q1_steps_per_prompt=q1_steps,
        q4_steps_per_prompt=q4_steps,
        max_autonomous_chain=max_chain,
        evolution_rank=_evolution_rank(q4_steps, acc.subagents_spawned, max_chain),
        battle_peaks=battle_peaks,
        longest_error_loop=max_err_loop,
        peak_concurrent_agents=peak_conc,
        tracks=tracks,
        scan_warnings=acc.warnings,
    )
