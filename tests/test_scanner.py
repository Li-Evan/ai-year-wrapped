"""Unit tests for local log scanner, deduplication, battle clustering, and privacy guarantees."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from ai_year_wrapped.scanner import NoUsageDataError, scan_local_logs


def _write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def test_claude_codex_gemini_scan_and_privacy(tmp_path: Path) -> None:
    secret_sentinel = "TOP_SECRET_PROJECT_ALPHA_KEY_9981"

    claude_dir = tmp_path / "claude"
    _write_jsonl(
        claude_dir / "proj-a" / "sess1.jsonl",
        [
            {
                "type": "user",
                "timestamp": "2026-03-11T03:45:00+08:00",
                "message": {"content": f"帮我修一下 {secret_sentinel} 的 bug，谢谢"},
            },
            # Streaming chunk 1 (smaller usage) and chunk 2 (final usage) with same message id -> must dedupe
            {
                "type": "assistant",
                "timestamp": "2026-03-11T03:46:00+08:00",
                "thinkingDurationMs": 180_000,
                "message": {
                    "id": "msg_001",
                    "model": "claude-opus-5-5-thinking",
                    "usage": {"input_tokens": 1000, "output_tokens": 200, "cache_read_input_tokens": 5000},
                    "content": [{"type": "text", "text": "好问题，马上排查。"}],
                },
            },
            {
                "type": "assistant",
                "timestamp": "2026-03-11T03:46:10+08:00",
                "message": {
                    "id": "msg_001",
                    "model": "claude-opus-5-5-thinking",
                    "usage": {"input_tokens": 1000, "output_tokens": 800, "cache_read_input_tokens": 5000},
                    "content": [
                        {"type": "tool_use", "name": "Bash", "input": {"command": "pytest"}},
                        {"type": "tool_use", "name": "Agent", "input": {"prompt": secret_sentinel}},
                    ],
                },
            },
            # Synthetic assistant record must be ignored
            {
                "type": "assistant",
                "timestamp": "2026-03-11T03:46:20+08:00",
                "message": {
                    "id": "msg_syn",
                    "model": "<synthetic>",
                    "usage": {"input_tokens": 999999, "output_tokens": 999999},
                    "content": [],
                },
            },
            # Tool error streak
            {
                "type": "user",
                "timestamp": "2026-03-11T03:47:00+08:00",
                "message": {"content": [{"type": "tool_result", "is_error": True, "content": "Traceback error"}]},
            },
            {
                "type": "user",
                "timestamp": "2026-03-11T03:48:00+08:00",
                "message": {"content": [{"type": "tool_result", "is_error": True, "content": "FAILED test_a"}]},
            },
            # ESC interrupt + redo prompt
            {
                "type": "user",
                "timestamp": "2026-03-11T04:12:00+08:00",
                "message": {"content": "[Request interrupted by user]"},
            },
            {
                "type": "user",
                "timestamp": "2026-03-11T04:13:00+08:00",
                "message": {"content": "不对，重新来，继续改"},
            },
        ],
    )

    codex_dir = tmp_path / "codex"
    _write_jsonl(
        codex_dir / "2026" / "11" / "sess_codex.jsonl",
        [
            {"type": "turn_context", "timestamp": "2026-11-21T02:10:00+08:00", "payload": {"model": "gpt-6-luna-high"}},
            {
                "type": "response_item",
                "timestamp": "2026-11-21T02:10:05+08:00",
                "payload": {"type": "message", "role": "user", "content": [{"type": "input_text", "text": "thanks"}]},
            },
            # Cumulative total_token_usage snapshots (second is duplicate snapshot -> delta must be 0)
            {
                "type": "event_msg",
                "timestamp": "2026-11-21T02:11:00+08:00",
                "payload": {
                    "type": "token_count",
                    "info": {
                        "total_token_usage": {
                            "input_tokens": 12_000,
                            "cached_input_tokens": 10_000,
                            "output_tokens": 3_000,
                        }
                    },
                },
            },
            {
                "type": "event_msg",
                "timestamp": "2026-11-21T02:11:05+08:00",
                "payload": {
                    "type": "token_count",
                    "info": {
                        "total_token_usage": {
                            "input_tokens": 12_000,
                            "cached_input_tokens": 10_000,
                            "output_tokens": 3_000,
                        }
                    },
                },
            },
            {
                "type": "response_item",
                "timestamp": "2026-11-21T02:12:00+08:00",
                "payload": {"type": "custom_tool_call", "name": "exec_command", "input": "echo ok"},
            },
            {
                "type": "event_msg",
                "timestamp": "2026-11-21T02:13:00+08:00",
                "payload": {"type": "turn_aborted", "reason": "interrupted"},
            },
            {
                "type": "event_msg",
                "timestamp": "2026-11-21T02:14:00+08:00",
                "payload": {"type": "task_complete", "duration_ms": 600_000},
            },
        ],
    )

    gemini_dir = tmp_path / "gemini"
    gem_chat = gemini_dir / "proj" / "chats" / "session-1.json"
    gem_chat.parent.mkdir(parents=True, exist_ok=True)
    gem_chat.write_text(
        json.dumps(
            {
                "messages": [
                    {"type": "user", "timestamp": "2026-09-05T14:00:00+08:00", "content": "explain this"},
                    {
                        "type": "gemini",
                        "timestamp": "2026-09-05T14:01:00+08:00",
                        "model": "gemini-4-neon",
                        "content": "Great question! Let me inspect it.",
                        "tokens": {"input": 500, "output": 400, "cached": 100},
                        "toolCalls": [{"name": "read_file"}],
                    },
                ]
            }
        ),
        encoding="utf-8",
    )

    stats = scan_local_logs(
        year=2026,
        claude_dir=claude_dir,
        codex_dirs=[codex_dir],
        gemini_dir=gemini_dir,
        subscription_usd=240.0,
    )

    # Deduplicated token totals:
    # Claude: 1000 + 800 + 5000 = 6800 (synthetic ignored)
    # Codex: (12000-10000) + 3000 + 10000 = 15000 (duplicate snapshot ignored)
    # Gemini: 500 + 400 + 100 = 1000
    assert stats.total_tokens == 6800 + 15000 + 1000
    assert len(stats.models) == 3
    assert {m.model for m in stats.models} == {"claude-opus-5-5", "gpt-6-luna", "gemini-4-neon"}
    assert stats.interrupts == 2
    assert stats.redo_prompts == 1
    assert stats.continue_prompts == 1
    assert stats.user_thanks_count == 2
    assert stats.ai_praise_count == 2
    assert stats.subagents_spawned == 1
    assert stats.total_commands == 2
    assert stats.longest_error_loop == 2
    assert stats.longest_thought_minutes == 10.0
    assert len(stats.battle_peaks) >= 2

    # Privacy guarantee: secret prompt/project string must never appear in serialized stats
    dumped = json.dumps(stats.to_dict(), ensure_ascii=False)
    assert secret_sentinel not in dumped
    assert "proj-a" not in dumped


def test_empty_logs_raises_explicit_error(tmp_path: Path) -> None:
    with pytest.raises(NoUsageDataError):
        scan_local_logs(
            year=2026,
            claude_dir=tmp_path / "missing_claude",
            codex_dirs=[tmp_path / "missing_codex"],
            gemini_dir=tmp_path / "missing_gemini",
        )


def test_resumed_multiday_session_splits_into_distinct_battles(tmp_path: Path) -> None:
    claude_dir = tmp_path / "claude"
    _write_jsonl(
        claude_dir / "proj-b" / "resumed.jsonl",
        [
            {
                "type": "assistant",
                "timestamp": "2026-07-10T02:00:00+08:00",
                "message": {
                    "id": "m1",
                    "model": "claude-opus-5-5",
                    "usage": {"input_tokens": 5000, "output_tokens": 2000},
                    "content": [],
                },
            },
            {
                "type": "assistant",
                "timestamp": "2026-11-21T03:00:00+08:00",
                "message": {
                    "id": "m2",
                    "model": "claude-opus-5-5",
                    "usage": {"input_tokens": 9000, "output_tokens": 4000},
                    "content": [],
                },
            },
        ],
    )
    stats = scan_local_logs(year=2026, claude_dir=claude_dir, codex_dirs=[], gemini_dir=tmp_path / "none")
    assert len(stats.battle_peaks) == 2
    assert all(p.duration_hours <= 16.0 for p in stats.battle_peaks)
    assert len({p.date for p in stats.battle_peaks}) == 2
