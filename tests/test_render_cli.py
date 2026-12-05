"""End-to-end CLI and renderer tests."""

from __future__ import annotations

import json
from pathlib import Path

from ai_year_wrapped.cli import main
from ai_year_wrapped.demo_data import build_demo_stats
from ai_year_wrapped.renderers import render_roast_chat_html, render_x_card_1_html, render_x_card_2_html


def test_cli_demo_generates_all_five_modes_and_audio(tmp_path: Path) -> None:
    out_dir = tmp_path / "demo-out"
    rc = main(["demo", "--year", "2026", "--out-dir", str(out_dir)])
    assert rc == 0

    expected = [
        "stats.json",
        "index.html",
        "01-roast-chat.html",
        "02-thermal-receipt.html",
        "03-brain-scan.html",
        "04-blackbox-battles.html",
        "05-vinyl-album.html",
        "vinyl-2026.wav",
    ]
    for name in expected:
        p = out_dir / name
        assert p.is_file() and p.stat().st_size > 100, f"missing or empty: {name}"

    stats_data = json.loads((out_dir / "stats.json").read_text(encoding="utf-8"))
    assert stats_data["roi_multiplier"] == 31.0
    assert "31.0×" in (out_dir / "02-thermal-receipt.html").read_text(encoding="utf-8")


def test_cli_build_from_stats_roundtrip(tmp_path: Path) -> None:
    stats = build_demo_stats(year=2026)
    stats_file = tmp_path / "stats.json"
    stats_file.write_text(json.dumps(stats.to_dict(), ensure_ascii=False), encoding="utf-8")

    out_dir = tmp_path / "from-stats-out"
    rc = main(["build", "--from-stats", str(stats_file), "--out-dir", str(out_dir), "--modes", "receipt,vinyl"])
    assert rc == 0
    assert (out_dir / "02-thermal-receipt.html").is_file()
    assert (out_dir / "05-vinyl-album.html").is_file()
    assert (out_dir / "vinyl-2026.wav").is_file()
    assert not (out_dir / "01-roast-chat.html").is_file()


def test_renderer_escapes_untrusted_strings() -> None:
    stats = build_demo_stats(year=2026)
    stats.evolution_rank = '<script>alert("xss")</script>'
    stats.battle_peaks[0].codename = '<img src=x onerror=alert(1)>'

    html1 = render_x_card_1_html(stats)
    html2 = render_x_card_2_html(stats)
    roast = render_roast_chat_html(stats)

    assert '<script>alert("xss")</script>' not in html2
    assert "&lt;script&gt;" in html2
    assert "<img src=x" not in html2
    assert "no-human-allowed" in html1 and "no-human-allowed" in roast
