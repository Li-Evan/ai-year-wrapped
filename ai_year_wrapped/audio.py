"""Pure-stdlib data-sonification audio synthesizer for Mode 5 (Vinyl Concept Album).

Turns a user's 12-month token rhythm, interrupts (ESC), and late-night prompts
into a 30.0-second lo-fi electronic WAV track with vinyl crackle and scratch glitches.
"""

from __future__ import annotations

import math
import random
import struct
import wave
from pathlib import Path

from .models import YearStats

SAMPLE_RATE = 22_050
DURATION_SECONDS = 30.0
TOTAL_SAMPLES = int(SAMPLE_RATE * DURATION_SECONDS)

# Warm minor-9th lo-fi chord cycle (Hz)
CHORDS = [
    (220.00, 261.63, 329.63, 392.00),  # Am7
    (174.61, 220.00, 261.63, 329.63),  # Fmaj7
    (196.00, 246.94, 293.66, 349.23),  # G6
    (164.81, 196.00, 246.94, 293.66),  # Em7
]
MELODY_SCALE = [440.0, 493.88, 523.25, 587.33, 659.25, 783.99, 880.0]


def synthesize_vinyl_wav(stats: YearStats, out_path: Path) -> Path:
    """Synthesize a 30-second WAV driven directly by YearStats and write it to out_path."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    rng = random.Random(stats.year * 1009 + (stats.total_tokens % 100_003))

    monthly = stats.monthly_tokens if len(stats.monthly_tokens) == 12 else [1] * 12
    max_m = max(1, max(monthly))
    intensities = [max(0.15, (m / max_m) ** 0.55) for m in monthly]

    # Place vinyl scratch events inside the middle section based on real ESC interrupt count
    scratch_count = min(6, max(1, stats.interrupts // 40)) if stats.interrupts > 0 else 1
    scratch_times = [11.2 + i * (6.2 / max(1, scratch_count)) for i in range(scratch_count)]
    rain_level = min(0.055, 0.015 + (stats.late_night_prompts / 1500.0))

    samples = [0.0] * TOTAL_SAMPLES
    sec_per_month = DURATION_SECONDS / 12.0

    # 1. Warm Rhodes-style chords + ambient long-thought pad
    for i in range(TOTAL_SAMPLES):
        t = i / SAMPLE_RATE
        month_idx = min(11, int(t / sec_per_month))
        intensity = intensities[month_idx]
        bar_t = t % sec_per_month
        chord = CHORDS[month_idx % len(CHORDS)]

        # Soft chord envelope per 2.5s month bar
        env = min(1.0, bar_t / 0.08) * math.exp(-bar_t * 0.55)
        chord_val = 0.0
        for freq in chord:
            # Slight warm vinyl wow/flutter pitch drift
            wobble = 1.0 + 0.0022 * math.sin(2.0 * math.pi * 0.55 * t)
            f = freq * wobble
            chord_val += math.sin(2.0 * math.pi * f * t) + 0.18 * math.sin(4.0 * math.pi * f * t)
        val = (chord_val / len(chord)) * 0.24 * (0.55 + 0.45 * intensity) * env

        # Gentle sub-bass root note
        bass_f = chord[0] * 0.5
        val += 0.16 * math.sin(2.0 * math.pi * bass_f * t) * (0.4 + 0.6 * intensity) * math.exp(-bar_t * 0.4)

        # Melodic pluck arpeggio density tracks monthly load
        step_dur = 0.3125 if intensity < 0.55 else 0.15625
        step_idx = int(t / step_dur)
        step_t = t - step_idx * step_dur
        if (step_idx + month_idx) % 2 == 0 or intensity > 0.72:
            note_f = MELODY_SCALE[(step_idx * 3 + month_idx) % len(MELODY_SCALE)]
            pluck_env = math.exp(-step_t * 14.0)
            val += 0.14 * intensity * pluck_env * math.sin(2.0 * math.pi * note_f * t)

        # Midnight lo-fi rain hiss + occasional vinyl dust crackle
        noise = rng.uniform(-1.0, 1.0)
        val += noise * rain_level * (1.4 if 4.5 <= t <= 10.5 else 0.75)
        if rng.random() < 0.0018:
            val += rng.uniform(-0.22, 0.22)

        samples[i] = val

    # 2. Kick & soft lo-fi snare pulses synced to monthly intensity
    beat_dur = 0.625  # 96 BPM
    t_beat = 0.0
    beat_no = 0
    while t_beat < DURATION_SECONDS - 0.3:
        month_idx = min(11, int(t_beat / sec_per_month))
        intensity = intensities[month_idx]
        start_i = int(t_beat * SAMPLE_RATE)

        # Kick on beats 0 and 2
        if beat_no % 2 == 0:
            kick_len = int(0.14 * SAMPLE_RATE)
            for k in range(kick_len):
                idx = start_i + k
                if idx >= TOTAL_SAMPLES:
                    break
                kt = k / SAMPLE_RATE
                f_sweep = 135.0 * math.exp(-kt * 26.0) + 42.0
                env = math.exp(-kt * 22.0)
                samples[idx] += 0.36 * (0.5 + 0.5 * intensity) * env * math.sin(2.0 * math.pi * f_sweep * kt)
        else:
            # Soft brushed snare on beats 1 and 3
            snare_len = int(0.09 * SAMPLE_RATE)
            for k in range(snare_len):
                idx = start_i + k
                if idx >= TOTAL_SAMPLES:
                    break
                kt = k / SAMPLE_RATE
                env = math.exp(-kt * 32.0)
                samples[idx] += 0.16 * intensity * env * rng.uniform(-1.0, 1.0)

        t_beat += beat_dur
        beat_no += 1

    # 3. Vinyl needle-scratch sweeps representing ESC interrupts
    for st in scratch_times:
        start_i = int(st * SAMPLE_RATE)
        scratch_len = int(0.18 * SAMPLE_RATE)
        for k in range(scratch_len):
            idx = start_i + k
            if idx >= TOTAL_SAMPLES:
                break
            kt = k / SAMPLE_RATE
            # Rapid down-up-down pitch chirp + muted bed
            chirp_f = 950.0 - 650.0 * math.sin(math.pi * kt / 0.18)
            env = math.sin(math.pi * kt / 0.18)
            samples[idx] = samples[idx] * 0.25 + 0.34 * env * math.sin(2.0 * math.pi * chirp_f * kt)

    # 4. Master fade-in / fade-out and soft tanh limiter
    fade_in = int(0.45 * SAMPLE_RATE)
    fade_out = int(1.6 * SAMPLE_RATE)
    pcm = bytearray(TOTAL_SAMPLES * 2)
    for i, s in enumerate(samples):
        gain = 1.0
        if i < fade_in:
            gain = i / fade_in
        elif i > TOTAL_SAMPLES - fade_out:
            gain = max(0.0, (TOTAL_SAMPLES - i) / fade_out)
        limited = math.tanh(s * gain * 1.15)
        int_val = max(-32767, min(32767, int(limited * 30_500)))
        struct.pack_into("<h", pcm, i * 2, int_val)

    with wave.open(str(out_path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(bytes(pcm))

    return out_path
