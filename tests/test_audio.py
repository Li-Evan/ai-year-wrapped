"""Tests for the pure-stdlib 30-second data-sonified WAV synthesizer."""

from __future__ import annotations

import struct
import wave
from pathlib import Path

from ai_year_wrapped.audio import DURATION_SECONDS, SAMPLE_RATE, synthesize_vinyl_wav
from ai_year_wrapped.demo_data import build_demo_stats


def test_synthesize_vinyl_wav_valid_and_audible(tmp_path: Path) -> None:
    stats = build_demo_stats(year=2026)
    out_wav = tmp_path / "vinyl-2026.wav"
    result = synthesize_vinyl_wav(stats, out_wav)

    assert result == out_wav
    assert out_wav.is_file()

    with wave.open(str(out_wav), "rb") as wf:
        assert wf.getnchannels() == 1
        assert wf.getsampwidth() == 2
        assert wf.getframerate() == SAMPLE_RATE
        frames = wf.getnframes()
        assert abs(frames / SAMPLE_RATE - DURATION_SECONDS) < 0.05
        # Verify waveform is genuinely audible (not silence)
        wf.setpos(SAMPLE_RATE * 5)
        raw = wf.readframes(2000)
        samples = struct.unpack(f"<{len(raw) // 2}h", raw)
        assert max(abs(s) for s in samples) > 1500
