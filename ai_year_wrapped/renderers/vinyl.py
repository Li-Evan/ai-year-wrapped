"""Mode 05 renderer: Data-sonified Vinyl Concept Album & square 1080x1080 cover."""

from __future__ import annotations

from ..models import YearStats
from .common import BASE_CSS, build_waveform_svg, esc


def _vinyl_disc_svg(year: int, size: int = 280) -> str:
    return f"""
    <svg viewBox="0 0 276 276" width="{size}" height="{size}">
      <defs>
        <radialGradient id="vinylShine" cx="35%" cy="30%" r="70%">
          <stop offset="0%" stop-color="#2D323C"/>
          <stop offset="45%" stop-color="#111317"/>
          <stop offset="100%" stop-color="#07080A"/>
        </radialGradient>
      </defs>
      <circle cx="138" cy="138" r="136" fill="url(#vinylShine)" stroke="#333A48" stroke-width="1.5"/>
      <circle cx="138" cy="138" r="126" fill="none" stroke="#FFFFFF" stroke-opacity="0.065" stroke-width="1"/>
      <circle cx="138" cy="138" r="115" fill="none" stroke="#FFFFFF" stroke-opacity="0.055" stroke-width="1"/>
      <circle cx="138" cy="138" r="104" fill="none" stroke="#FFFFFF" stroke-opacity="0.065" stroke-width="1"/>
      <circle cx="138" cy="138" r="93" fill="none" stroke="#FFFFFF" stroke-opacity="0.055" stroke-width="1"/>
      <circle cx="138" cy="138" r="82" fill="none" stroke="#FFFFFF" stroke-opacity="0.065" stroke-width="1"/>
      <circle cx="138" cy="138" r="71" fill="none" stroke="#FFFFFF" stroke-opacity="0.055" stroke-width="1"/>
      <circle cx="138" cy="138" r="60" fill="none" stroke="#FFFFFF" stroke-opacity="0.065" stroke-width="1"/>
      <circle cx="138" cy="138" r="44" fill="#DEC9A4"/>
      <circle cx="138" cy="138" r="39" fill="none" stroke="#7A6542" stroke-width="0.9"/>
      <text x="138" y="124" text-anchor="middle" font-family="Menlo, monospace" font-size="9" font-weight="700" fill="#1F1B15" letter-spacing="1.4">SIDE A</text>
      <text x="138" y="158" text-anchor="middle" font-family="Menlo, monospace" font-size="8.5" fill="#3F3629" letter-spacing="1">{year} LOGS</text>
      <circle cx="138" cy="138" r="6" fill="#0D0F13"/>
    </svg>
    """


def render_vinyl_html(stats: YearStats, audio_filename: str | None = None) -> str:
    wave_svg = build_waveform_svg(stats.daily_tokens, stats.year)
    disc_svg = _vinyl_disc_svg(stats.year, 286)
    audio_src = audio_filename or f"vinyl-{stats.year}.wav"
    demo_badge = " · SAMPLE DATA" if stats.is_demo else ""

    track_rows = []
    for idx, t in enumerate(stats.tracks):
        jump_sec = round((idx / max(1, len(stats.tracks))) * 28.0, 1)
        track_rows.append(
            f'<button class="tr" data-sec="{jump_sec}">'
            f'<span class="tr-no mono">{t.number:02d}</span>'
            f'<span class="tr-main"><span class="tr-name">{esc(t.title)}</span>'
            f'<span class="tr-note">{esc(t.note)}</span></span>'
            f'<span class="tr-dur mono">{esc(t.timestamp)}</span>'
            f"</button>"
        )

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>05 · {stats.year} 年度黑胶概念专辑</title>
<style>
{BASE_CSS}
  body {{
    min-height: 100vh;
    display: flex;
    justify-content: center;
    align-items: center;
    padding: 36px 20px;
  }}
  .wrap {{ width: 100%; max-width: 960px; display: flex; flex-direction: column; gap: 20px; }}
  .head {{ display: flex; justify-content: space-between; align-items: flex-end; gap: 12px; }}
  .kicker {{ font-size: 13px; letter-spacing: 0.14em; color: #E8DCC4; margin-bottom: 6px; }}
  .title {{ font-size: 28px; font-weight: 700; color: #F8FAFC; }}
  .play-btn {{
    background: #DEC9A4;
    color: #16130E;
    border: none;
    padding: 10px 18px;
    border-radius: 999px;
    font-size: 14px;
    font-weight: 800;
    cursor: pointer;
  }}
  .play-btn:hover {{ background: #EFE0C4; }}
  .card {{
    background: #13161C;
    border: 1px solid #252A34;
    border-radius: 16px;
    padding: 32px;
    display: grid;
    grid-template-columns: 470px 1fr;
    gap: 36px;
    align-items: center;
  }}
  @media (max-width: 880px) {{ .card {{ grid-template-columns: 1fr; }} }}
  .vinyl-stage {{ position: relative; height: 310px; display: flex; align-items: center; }}
  .disc-wrap {{
    position: absolute;
    left: 184px;
    top: 12px;
    width: 286px;
    height: 286px;
    animation: spin 10s linear infinite;
    animation-play-state: paused;
  }}
  .disc-wrap.playing {{ animation-play-state: running; }}
  @keyframes spin {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
  .sleeve {{
    position: relative;
    z-index: 2;
    width: 292px;
    height: 292px;
    background: #08090C;
    border: 1px solid #2E3440;
    border-radius: 4px;
    box-shadow: 16px 14px 36px rgba(0,0,0,0.75);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 16px 0 14px;
  }}
  .sleeve-top {{ padding: 0 18px; display: flex; justify-content: space-between; align-items: baseline; }}
  .sleeve-title {{ font-size: 15px; font-weight: 700; letter-spacing: 0.16em; color: #F3E8D0; }}
  .sleeve-yr {{ font-size: 11px; color: #7D8590; letter-spacing: 0.1em; }}
  .sleeve-bot {{ padding: 0 18px; display: flex; justify-content: space-between; font-size: 10.5px; letter-spacing: 0.12em; color: #7D8590; }}
  .tracklist {{ display: flex; flex-direction: column; gap: 12px; }}
  .tl-head {{ display: flex; justify-content: space-between; padding-bottom: 10px; border-bottom: 1px solid #272D38; }}
  .tl-side {{ font-size: 13.5px; letter-spacing: 0.12em; color: #E8DCC4; font-weight: 700; }}
  .tl-bpm {{ font-size: 13px; color: #8B95A5; }}
  .tracks {{ display: flex; flex-direction: column; gap: 6px; }}
  .tr {{
    width: 100%;
    background: transparent;
    border: none;
    border-bottom: 1px dashed rgba(148,163,184,0.16);
    padding: 9px 6px;
    display: flex;
    align-items: center;
    gap: 12px;
    cursor: pointer;
    text-align: left;
  }}
  .tr:hover {{ background: rgba(232,220,196,0.06); border-radius: 6px; }}
  .tr-no {{ color: #64748B; font-size: 13px; width: 22px; }}
  .tr-main {{ flex: 1; display: flex; flex-direction: column; gap: 2px; }}
  .tr-name {{ color: #F1F5F9; font-weight: 600; font-size: 15px; }}
  .tr-note {{ color: #8B95A5; font-size: 12.5px; }}
  .tr-dur {{ color: #E8DCC4; font-size: 13px; }}
  .audio-bar {{ width: 100%; margin-top: 8px; filter: invert(0.92) hue-rotate(180deg); opacity: 0.85; }}
</style>
</head>
<body>
  <div class="wrap">
    <div class="head">
      <div>
        <div class="kicker mono">MODE 05 // {stats.year} VINYL CONCEPT ALBUM{demo_badge}</div>
        <div class="title">{stats.year} 年度黑胶概念专辑</div>
      </div>
      <button class="play-btn" id="btnPlay">▶ 播放 30 秒日志谱曲</button>
    </div>

    <div class="card">
      <div class="vinyl-stage">
        <div class="disc-wrap" id="disc">{disc_svg}</div>
        <div class="sleeve">
          <div class="sleeve-top mono"><span class="sleeve-title">MY {stats.year}</span><span class="sleeve-yr">LP · 365D</span></div>
          <svg viewBox="0 0 300 204" width="292" height="198">{wave_svg}</svg>
          <div class="sleeve-bot mono"><span>TOKEN WAVEFORM</span><span>30S SONIFIED</span></div>
        </div>
      </div>

      <div class="tracklist">
        <div class="tl-head mono"><span class="tl-side">TRACKLIST · 真实数据节点命名</span><span class="tl-bpm">30.0s WAV</span></div>
        <div class="tracks">{"".join(track_rows)}</div>
        <audio id="player" class="audio-bar" controls src="{esc(audio_src)}"></audio>
      </div>
    </div>
  </div>

<script>
  const audio = document.getElementById('player');
  const disc = document.getElementById('disc');
  const btn = document.getElementById('btnPlay');

  function syncUi() {{
    const playing = !audio.paused;
    disc.classList.toggle('playing', playing);
    btn.textContent = playing ? '⏸ 暂停黑胶旋转' : '▶ 播放 30 秒日志谱曲';
  }}

  btn.addEventListener('click', () => {{
    if (audio.paused) audio.play().catch(() => {{}});
    else audio.pause();
  }});
  audio.addEventListener('play', syncUi);
  audio.addEventListener('pause', syncUi);
  audio.addEventListener('ended', syncUi);

  document.querySelectorAll('.tr').forEach((row) => {{
    row.addEventListener('click', () => {{
      audio.currentTime = Number(row.dataset.sec) || 0;
      audio.play().catch(() => {{}});
    }});
  }});
</script>
</body>
</html>
"""


def render_vinyl_cover_html(stats: YearStats) -> str:
    """Render a crisp 1080x1080 square album artwork page for PNG/MP4 video export."""
    wave_svg = build_waveform_svg(stats.daily_tokens, stats.year)
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1080px;
    height: 1080px;
    overflow: hidden;
    background: #08090C;
    color: #F3E8D0;
    font-family: "SF Mono", Menlo, Monaco, monospace;
  }}
  .frame {{
    width: 1080px;
    height: 1080px;
    padding: 68px 72px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    border: 1px solid #1E222B;
  }}
  .top {{ display: flex; justify-content: space-between; align-items: baseline; }}
  .t-main {{ font-size: 38px; font-weight: 700; letter-spacing: 0.22em; }}
  .t-sub {{ font-size: 20px; color: #8B95A5; letter-spacing: 0.14em; }}
  .wave {{ width: 936px; height: 640px; margin: 0 auto; }}
  .bot {{
    display: flex;
    justify-content: space-between;
    font-size: 18px;
    color: #8B95A5;
    letter-spacing: 0.14em;
    border-top: 1px solid #232833;
    padding-top: 24px;
  }}
</style>
</head>
<body>
  <div class="frame">
    <div class="top">
      <span class="t-main">MY {stats.year} IN LOGS</span>
      <span class="t-sub">LP · {stats.active_days} DAYS</span>
    </div>
    <svg class="wave" viewBox="0 0 300 204">{wave_svg}</svg>
    <div class="bot">
      <span>{stats.interrupts:,}× ESC · {stats.user_thanks_count:,} THANK-YOUS</span>
      <span>SONIFIED 30.0S</span>
    </div>
  </div>
</body>
</html>
"""
