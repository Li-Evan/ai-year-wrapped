"""Shared formatting, SVG generators, and design tokens for all 5 recap modes."""

from __future__ import annotations

import datetime as dt
import hashlib
import html
import math

from ..models import BattlePeak, YearStats

BASE_CSS = """
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    background: #0D0F13;
    color: #F3F4F6;
    font-family: "PingFang SC", "Hiragino Sans GB", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    -webkit-font-smoothing: antialiased;
  }
  .mono {
    font-family: "SF Mono", "JetBrains Mono", Menlo, Monaco, Consolas, monospace;
  }
"""

FAMILY_STYLE: dict[str, tuple[str, str, str, str]] = {
    "Claude": ("CL", "#D97757", "#111111", "主力牛马"),
    "GPT": ("GP", "#10A37F", "#091511", "临时工调度"),
    "Gemini": ("GM", "#4E8DF5", "#0B1220", "情绪价值担当"),
    "DeepSeek": ("DS", "#60A5FA", "#0B1220", "深度思考担当"),
    "Qwen": ("QW", "#A78BFA", "#140E24", "全能救火队"),
    "Kimi": ("KM", "#F59E0B", "#1A1205", "长文本苦力"),
    "GLM": ("GL", "#34D399", "#071A12", "夜班值守"),
    "Other": ("AI", "#94A3B8", "#0F172A", "神秘外援"),
}


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def fmt_tokens_cn(tokens: int) -> str:
    if tokens >= 100_000_000:
        return f"{tokens / 100_000_000:.1f} 亿"
    if tokens >= 10_000:
        return f"{tokens / 10_000:.1f} 万"
    return f"{tokens:,}"


def fmt_tokens_short(tokens: int) -> str:
    if tokens >= 1_000_000_000:
        return f"{tokens / 1_000_000_000:.2f}B"
    if tokens >= 1_000_000:
        return f"{tokens / 1_000_000:.1f}M"
    if tokens >= 1_000:
        return f"{tokens / 1_000:.1f}K"
    return str(tokens)


def pick_roast_characters(stats: YearStats) -> list[dict[str, str]]:
    """Select 3 distinct character personas from the user's real model families."""
    seen: list[str] = []
    for m in stats.models:
        if m.family not in seen:
            seen.append(m.family)
        if len(seen) == 3:
            break
    for fallback in ("Claude", "GPT", "Gemini"):
        if len(seen) >= 3:
            break
        if fallback not in seen:
            seen.append(fallback)
    chars: list[dict[str, str]] = []
    default_roles = ["主力牛马", "临时工调度", "情绪价值担当"]
    for idx, fam in enumerate(seen[:3]):
        code, bg, fg, role = FAMILY_STYLE.get(fam, FAMILY_STYLE["Other"])
        chars.append(
            {
                "name": fam,
                "code": code,
                "bg": bg,
                "fg": fg,
                "role": default_roles[idx] if idx < len(default_roles) else role,
            }
        )
    return chars


def build_sawtooth_svg(width: int = 620, teeth: int = 42, flip: bool = False) -> str:
    step = width / teeth
    h = 10
    pts: list[str] = []
    if not flip:
        pts.append(f"0,{h}")
        for i in range(teeth):
            pts.append(f"{i * step + step / 2:.1f},0")
            pts.append(f"{(i + 1) * step:.1f},{h}")
    else:
        pts.append("0,0")
        for i in range(teeth):
            pts.append(f"{i * step + step / 2:.1f},{h}")
            pts.append(f"{(i + 1) * step:.1f},0")
    return (
        f'<svg viewBox="0 0 {width} {h}" width="100%" height="{h}" '
        f'preserveAspectRatio="none" style="display:block;">'
        f'<polygon points="{" ".join(pts)}" fill="#F6F3EB"/></svg>'
    )


def build_barcode_svg(seed_text: str) -> str:
    digest = hashlib.sha256(seed_text.encode("utf-8")).digest()
    bars = [1 + (b % 4) for b in digest[:44]]
    x = 0.0
    rects: list[str] = []
    for idx, w in enumerate(bars):
        if idx % 2 == 0:
            rects.append(f'<rect x="{x:.1f}" y="0" width="{w * 2.4:.1f}" height="38" fill="#1C1B18"/>')
        x += w * 2.4
    return f'<svg viewBox="0 0 {x:.1f} 38" width="230" height="34">{"".join(rects)}</svg>'


def build_waveform_svg(daily_tokens: dict[str, int], year: int) -> str:
    """Build a Joy Division-style stacked ridgeline waveform directly from 365-day token data."""
    # Map full year into 365 daily slots
    jan1 = dt.date(year, 1, 1)
    series: list[float] = []
    for day_offset in range(365):
        key = (jan1 + dt.timedelta(days=day_offset)).isoformat()
        series.append(float(daily_tokens.get(key, 0)))

    max_v = max(1.0, max(series))
    norm = [(v / max_v) ** 0.48 for v in series]

    rows = 30
    cols = 64
    w = 276.0
    h = 198.0
    x0 = 12.0
    y0 = 20.0
    row_step = (h - 26.0) / (rows - 1)
    days_per_row = len(norm) / rows

    busiest_row = max(
        range(rows),
        key=lambda r: max(norm[int(r * days_per_row) : max(int((r + 1) * days_per_row), int(r * days_per_row) + 1)]),
    )

    lines: list[str] = []
    for r in range(rows):
        base_y = y0 + r * row_step
        start_d = int(r * days_per_row)
        end_d = max(start_d + 2, min(len(norm), int((r + 1) * days_per_row) + 2))
        row_slice = norm[start_d:end_d]
        row_peak = max(row_slice) if row_slice else 0.0

        # Sample with linear interpolation then apply 2-pass Gaussian smoothing for silky Joy Division curves.
        raw_heights: list[float] = []
        n_slice = len(row_slice)
        for c in range(cols + 1):
            t = c / cols
            env = math.exp(-((t - 0.50) ** 2) / 0.052)
            pos = t * (n_slice - 1)
            lo = int(math.floor(pos))
            hi = min(n_slice - 1, lo + 1)
            frac = pos - lo
            local_val = row_slice[lo] * (1.0 - frac) + row_slice[hi] * frac
            ridge = (local_val * 24.0 + row_peak * 15.0 * math.exp(-((t - 0.52) ** 2) / 0.006)) * env
            ripple = max(0.0, math.sin(c * 0.75 + r * 1.1) * 1.1 * env * (0.25 + row_peak))
            raw_heights.append(ridge + ripple)

        smooth = raw_heights
        for _ in range(2):
            nxt: list[float] = []
            for i in range(len(smooth)):
                left = smooth[max(0, i - 1)]
                mid = smooth[i]
                right = smooth[min(len(smooth) - 1, i + 1)]
                nxt.append(0.25 * left + 0.5 * mid + 0.25 * right)
            smooth = nxt

        pts = [f"{x0 + (c / cols) * w:.1f},{base_y - smooth[c]:.1f}" for c in range(cols + 1)]
        poly_pts = f"{x0:.1f},{base_y + 18:.1f} " + " ".join(pts) + f" {x0 + w:.1f},{base_y + 18:.1f}"
        is_hot = abs(r - busiest_row) <= 1
        stroke_color = "#F3E8D0" if is_hot else "#E5E7EB"
        stroke_op = 0.96 if is_hot else (0.38 + 0.52 * (r / rows))
        stroke_w = "1.45" if is_hot else "1.08"
        lines.append(
            f'<polygon points="{poly_pts}" fill="#08090C" stroke="none"/>'
            f'<polyline points="{" ".join(pts)}" fill="none" stroke="{stroke_color}" '
            f'stroke-opacity="{stroke_op:.2f}" stroke-width="{stroke_w}" stroke-linejoin="round"/>'
        )
    return "\n".join(lines)


def build_brain_svg(exec_pct: int, retr_pct: int, orch_pct: int) -> str:
    return f"""
    <svg viewBox="0 0 460 210" width="100%" height="205">
      <g transform="translate(112, 16)">
        <path d="M58,136 C32,135 16,118 14,94 C12,68 24,40 48,24 C74,7 114,4 148,14 C180,23 204,46 210,76 C214,98 206,120 186,130 C170,138 150,136 134,132 C116,128 96,138 78,138 C70,138 64,137 58,136 Z"
              fill="rgba(56,189,248,0.08)" stroke="#38BDF8" stroke-width="2" stroke-linejoin="round"/>
        <path d="M138,132 C148,154 176,162 194,148 C202,142 204,132 196,124"
              fill="rgba(56,189,248,0.12)" stroke="#38BDF8" stroke-width="1.8"/>
        <path d="M112,132 C114,152 122,168 134,174 L148,170 C140,160 136,146 135,132"
              fill="none" stroke="#38BDF8" stroke-opacity="0.7" stroke-width="1.6"/>
        <path d="M52,66 C76,58 98,74 114,90 C130,104 152,102 174,90" fill="none" stroke="#38BDF8" stroke-opacity="0.45" stroke-width="1.4"/>
        <path d="M98,10 C100,36 94,58 84,78" fill="none" stroke="#38BDF8" stroke-opacity="0.4" stroke-width="1.3" stroke-dasharray="4 3"/>
        <path d="M150,18 C144,44 148,68 162,92" fill="none" stroke="#38BDF8" stroke-opacity="0.4" stroke-width="1.3" stroke-dasharray="4 3"/>
        <path d="M36,96 C54,90 70,96 86,112" fill="none" stroke="#38BDF8" stroke-opacity="0.32" stroke-width="1.2"/>
        <path d="M152,144 C166,148 180,146 192,138" fill="none" stroke="#38BDF8" stroke-opacity="0.4" stroke-width="1.1"/>
        <circle cx="54" cy="76" r="14" fill="rgba(56,189,248,0.22)" stroke="#38BDF8" stroke-width="1.5"/>
        <circle cx="54" cy="76" r="4" fill="#E0F2FE"/>
        <circle cx="118" cy="48" r="17" fill="rgba(56,189,248,0.28)" stroke="#38BDF8" stroke-width="1.8"/>
        <circle cx="118" cy="48" r="4.8" fill="#E0F2FE"/>
        <circle cx="174" cy="108" r="20" fill="rgba(56,189,248,0.34)" stroke="#7DD3FC" stroke-width="2"/>
        <circle cx="174" cy="108" r="5.2" fill="#FFFFFF"/>
      </g>
      <polyline points="166,92 110,54 14,54" fill="none" stroke="#7DD3FC" stroke-width="1.2"/>
      <text x="14" y="45" font-size="13.5" fill="#E0F2FE" font-family="PingFang SC, sans-serif">规划调度 {orch_pct}%</text>
      <polyline points="230,64 302,34 446,34" fill="none" stroke="#7DD3FC" stroke-width="1.2"/>
      <text x="446" y="25" text-anchor="end" font-size="13.5" fill="#E0F2FE" font-family="PingFang SC, sans-serif">检索记忆 {retr_pct}%</text>
      <polyline points="286,124 348,162 446,162" fill="none" stroke="#7DD3FC" stroke-width="1.2"/>
      <text x="446" y="153" text-anchor="end" font-size="13.5" font-weight="700" fill="#7DD3FC" font-family="PingFang SC, sans-serif">代码执行 {exec_pct}%</text>
    </svg>
    """


def build_topo_svg(peaks: list[BattlePeak], interactive: bool = False) -> str:
    """Render a topographic flight-recorder contour map from Top 5 battle peaks."""
    # Default coordinates when fewer than 5 peaks exist
    fallback_coords = [(332, 113), (118, 156), (188, 78), (426, 182), (66, 86)]
    y_slots = [112, 154, 78, 178, 88]
    ring_colors = ["#4A3718", "#78521A", "#B4761C", "#E59A20", "#FBBF24"]

    coords: list[tuple[float, float, BattlePeak]] = []
    for idx, p in enumerate(peaks[:5]):
        try:
            d = dt.date.fromisoformat(p.date)
            day_of_year = d.timetuple().tm_yday
            cx = 48.0 + (day_of_year / 365.0) * 384.0
        except ValueError:
            cx = float(fallback_coords[idx][0])
        cy = float(y_slots[idx % len(y_slots)])
        # Avoid crowding previous peaks horizontally
        for prev_x, prev_y, _ in coords:
            if abs(cx - prev_x) < 48 and abs(cy - prev_y) < 34:
                cy = 76.0 if cy > 115 else 166.0
        coords.append((cx, cy, p))

    parts: list[str] = [
        '<g stroke="#1D222C" stroke-width="1">',
        '<line x1="0" y1="62" x2="480" y2="62"/>',
        '<line x1="0" y1="124" x2="480" y2="124"/>',
        '<line x1="0" y1="186" x2="480" y2="186"/>',
        '<line x1="96" y1="0" x2="96" y2="245"/>',
        '<line x1="192" y1="0" x2="192" y2="245"/>',
        '<line x1="288" y1="0" x2="288" y2="245"/>',
        '<line x1="384" y1="0" x2="384" y2="245"/>',
        "</g>",
    ]

    for idx, (cx, cy, peak) in enumerate(coords):
        rings = max(2, 5 - idx)
        scale = 1.0 if idx == 0 else (0.62 if idx == 1 else 0.34)
        cursor_attr = f' class="peak-node" data-rank="{peak.rank}" style="cursor:pointer;"' if interactive else ""
        parts.append(f"<g{cursor_attr}>")
        for r_i in range(rings):
            rx = (128 - r_i * 25) * scale
            ry = (78 - r_i * 15) * scale
            col = ring_colors[min(len(ring_colors) - 1, r_i + (5 - rings))]
            fill = "rgba(245,158,11,0.18)" if r_i == rings - 1 else "none"
            parts.append(
                f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
                f'fill="{fill}" stroke="{col}" stroke-width="{1.1 + r_i * 0.16:.2f}"/>'
            )
        if idx == 0:
            label = f"PEAK #1 · {peak.codename}"
            box_w = min(340.0, max(254.0, len(label) * 11.2))
            box_x = max(12.0, min(480.0 - box_w - 12.0, cx - box_w / 2.0))
            parts.append(f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{cx:.1f}" y2="{cy - 54:.1f}" stroke="#F8FAFC" stroke-width="1.8"/>')
            parts.append(f'<polygon points="{cx:.1f},{cy - 54:.1f} {cx + 20:.1f},{cy - 47:.1f} {cx:.1f},{cy - 40:.1f}" fill="#EF4444"/>')
            parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="4.5" fill="#FDE68A"/>')
            parts.append(f'<rect x="{box_x:.1f}" y="18" width="{box_w:.0f}" height="31" rx="5" fill="#171B22" stroke="#F59E0B" stroke-width="1.2"/>')
            parts.append(
                f'<text x="{box_x + box_w / 2.0:.1f}" y="38" text-anchor="middle" font-size="13" '
                f'font-weight="700" fill="#FDE68A" font-family="PingFang SC, sans-serif">{esc(label)}</text>'
            )
        else:
            parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="3.6" fill="#F59E0B"/>')
            if idx == 1:
                parts.append(
                    f'<text x="{cx:.1f}" y="{min(212.0, cy + 36):.1f}" text-anchor="middle" font-size="11.5" '
                    f'fill="#CBD5E1" font-family="Menlo, monospace">PEAK #2 · {esc(peak.date[5:].replace("-", "."))} {esc(peak.start_clock)}</text>'
                )
        parts.append("</g>")

    parts.extend(
        [
            '<text x="20" y="232" font-size="11" fill="#64748B" font-family="Menlo, monospace">Q1</text>',
            '<text x="145" y="232" font-size="11" fill="#64748B" font-family="Menlo, monospace">Q2</text>',
            '<text x="275" y="232" font-size="11" fill="#64748B" font-family="Menlo, monospace">Q3</text>',
            '<text x="435" y="232" font-size="11" fill="#F59E0B" font-family="Menlo, monospace">Q4</text>',
        ]
    )
    return f'<svg viewBox="0 0 480 245" width="100%" height="240">{"".join(parts)}</svg>'
