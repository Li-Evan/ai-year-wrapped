"""Mode 04 renderer: Interactive Flight Black-Box Topographic Battles."""

from __future__ import annotations

import json

from ..models import YearStats
from .common import BASE_CSS, build_topo_svg, esc, fmt_tokens_short


def render_battles_html(stats: YearStats) -> str:
    topo_svg = build_topo_svg(stats.battle_peaks, interactive=True)
    demo_badge = " · SAMPLE DATA" if stats.is_demo else ""

    peak_rows = []
    peaks_payload = []
    for p in stats.battle_peaks:
        peaks_payload.append(
            {
                "rank": p.rank,
                "date": p.date,
                "start_clock": p.start_clock,
                "duration_hours": p.duration_hours,
                "tokens_fmt": fmt_tokens_short(p.tokens),
                "error_hits": p.error_hits,
                "interrupt_hits": p.interrupt_hits,
                "models_count": p.models_count,
                "codename": p.codename,
            }
        )
        active_cls = " active" if p.rank == 1 else ""
        peak_rows.append(
            f'<button class="peak-btn{active_cls}" data-rank="{p.rank}">'
            f'<span class="p-rank mono">#{p.rank}</span>'
            f'<span class="p-code">{esc(p.codename)}</span>'
            f'<span class="p-tok mono">{fmt_tokens_short(p.tokens)}</span>'
            f"</button>"
        )

    peaks_json = json.dumps(peaks_payload, ensure_ascii=False).replace("</", "<\\/")

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>04 · {stats.year} 赛博黑匣子：五大战役</title>
<style>
{BASE_CSS}
  body {{
    min-height: 100vh;
    display: flex;
    justify-content: center;
    align-items: center;
    padding: 36px 20px;
  }}
  .wrap {{ width: 100%; max-width: 860px; display: flex; flex-direction: column; gap: 18px; }}
  .head {{ display: flex; justify-content: space-between; align-items: flex-end; }}
  .kicker {{ font-size: 13px; letter-spacing: 0.12em; color: #FBBF24; margin-bottom: 6px; }}
  .title {{ font-size: 28px; font-weight: 700; color: #F8FAFC; }}
  .tag {{
    font-size: 13px;
    color: #FCA5A5;
    border: 1px solid rgba(252,165,165,0.32);
    background: rgba(239,68,68,0.1);
    padding: 5px 12px;
    border-radius: 6px;
    font-weight: 600;
  }}
  .panel {{
    background: #111318;
    border: 1px solid #2A2D36;
    border-radius: 16px;
    padding: 24px;
    display: flex;
    flex-direction: column;
    gap: 18px;
  }}
  .topo-wrap {{ border: 1px solid #222630; border-radius: 12px; background: #0B0D11; overflow: hidden; padding: 6px; }}
  .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 18px; }}
  @media (max-width: 720px) {{ .grid-2 {{ grid-template-columns: 1fr; }} }}
  .peak-list {{ display: flex; flex-direction: column; gap: 8px; }}
  .peak-btn {{
    width: 100%;
    text-align: left;
    background: #171A21;
    border: 1px solid #262B35;
    color: #E2E8F0;
    border-radius: 8px;
    padding: 10px 14px;
    display: flex;
    align-items: center;
    gap: 10px;
    cursor: pointer;
    font-size: 14px;
  }}
  .peak-btn.active, .peak-btn:hover {{ border-color: #F59E0B; background: #1E1C16; }}
  .p-rank {{ color: #F59E0B; font-weight: 700; width: 26px; }}
  .p-code {{ flex: 1; font-weight: 600; }}
  .p-tok {{ color: #94A3B8; font-size: 13px; }}
  .detail-card {{
    background: #171A21;
    border: 1px solid #2B303C;
    border-left: 3px solid #F59E0B;
    border-radius: 10px;
    padding: 18px 20px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 12px;
  }}
  .dc-title {{ font-size: 20px; font-weight: 700; color: #FDE68A; }}
  .dc-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }}
  .dc-stat {{ background: #11141B; border-radius: 8px; padding: 10px 12px; }}
  .dc-k {{ font-size: 12px; color: #94A3B8; }}
  .dc-v {{ font-size: 18px; font-weight: 700; color: #F8FAFC; margin-top: 2px; }}
  .awards {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }}
  .award {{
    background: #171A21;
    border-left: 3px solid #F59E0B;
    border-radius: 0 8px 8px 0;
    padding: 14px 16px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}
  .award.red {{ border-left-color: #EF4444; }}
  .aw-t {{ font-size: 16px; font-weight: 700; }}
  .aw-s {{ font-size: 13px; color: #94A3B8; margin-top: 2px; }}
  .aw-v {{ font-size: 20px; font-weight: 800; color: #FBBF24; }}
  .award.red .aw-v {{ color: #F87171; }}
</style>
</head>
<body>
  <div class="wrap">
    <div class="head">
      <div>
        <div class="kicker mono">MODE 04 // FLIGHT RECORDER TOP 5 PEAKS{demo_badge}</div>
        <div class="title">赛博黑匣子：年度五大战役</div>
      </div>
      <div class="tag">纯时间与报错密度聚类 · 零项目名泄露</div>
    </div>

    <div class="panel">
      <div class="topo-wrap">{topo_svg}</div>

      <div class="grid-2">
        <div class="peak-list" id="peakList">{"".join(peak_rows)}</div>
        <div class="detail-card" id="detailCard"></div>
      </div>

      <div class="awards">
        <div class="award red">
          <div><div class="aw-t">年度死循环奖</div><div class="aw-s">单次会话连续报错、修改、再报错拉锯</div></div>
          <div class="aw-v mono">{stats.longest_error_loop} 轮</div>
        </div>
        <div class="award">
          <div><div class="aw-t">最高并发战场</div><div class="aw-s">同一时刻开着最多 Agent 并行救火</div></div>
          <div class="aw-v mono">{stats.peak_concurrent_agents} 线并行</div>
        </div>
      </div>
    </div>
  </div>

<script>
  const PEAKS = {peaks_json};
  const detail = document.getElementById('detailCard');
  const buttons = Array.from(document.querySelectorAll('.peak-btn'));

  function selectRank(rank) {{
    const p = PEAKS.find((x) => x.rank === rank) || PEAKS[0];
    if (!p) {{
      detail.innerHTML = '<div class="dc-title">本年度暂无高强度战役峰值</div>';
      return;
    }}
    buttons.forEach((b) => b.classList.toggle('active', Number(b.dataset.rank) === p.rank));
    detail.innerHTML = `
      <div>
        <div class="mono" style="font-size:12px;color:#94A3B8;margin-bottom:4px;">PEAK #${{p.rank}} // ${{p.date}} ${{p.start_clock}}</div>
        <div class="dc-title">${{p.codename}}</div>
      </div>
      <div class="dc-grid">
        <div class="dc-stat"><div class="dc-k">持续时长</div><div class="dc-v mono">${{p.duration_hours}} 小时</div></div>
        <div class="dc-stat"><div class="dc-k">单役消耗</div><div class="dc-v mono">${{p.tokens_fmt}}</div></div>
        <div class="dc-stat"><div class="dc-k">红字报错信号</div><div class="dc-v mono">${{p.error_hits}} 次</div></div>
        <div class="dc-stat"><div class="dc-k">出动模型 / ESC</div><div class="dc-v mono">${{p.models_count}} 款 / ${{p.interrupt_hits}} 次</div></div>
      </div>
    `;
  }}

  buttons.forEach((b) => b.addEventListener('click', () => selectRank(Number(b.dataset.rank))));
  document.querySelectorAll('.peak-node').forEach((n) => {{
    n.addEventListener('click', () => selectRank(Number(n.dataset.rank)));
  }});
  selectRank(1);
</script>
</body>
</html>
"""
