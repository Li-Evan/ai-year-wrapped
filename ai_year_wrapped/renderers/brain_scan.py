"""Mode 03 renderer: Cybernetic Brain Outsourcing Medical Blueprint."""

from __future__ import annotations

from ..models import YearStats
from .common import BASE_CSS, build_brain_svg, esc


def render_brain_scan_html(stats: YearStats) -> str:
    brain_svg = build_brain_svg(stats.execution_pct, stats.retrieval_pct, stats.orchestration_pct)
    demo_badge = " · SAMPLE DATA" if stats.is_demo else ""

    q_bars = []
    max_s = max([q.steps_per_prompt for q in stats.quarters] + [1.0])
    for q in stats.quarters:
        h_pct = max(8, int(round((q.steps_per_prompt / max_s) * 100)))
        q_bars.append(
            f'<div class="q-col">'
            f'<div class="q-val mono">{q.steps_per_prompt:.1f}×</div>'
            f'<div class="q-bar-wrap"><div class="q-bar" style="height:{h_pct}%;"></div></div>'
            f'<div class="q-lbl mono">{esc(q.quarter)}</div>'
            f"</div>"
        )

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>03 · {stats.year} 大脑外包体检单</title>
<style>
{BASE_CSS}
  body {{
    min-height: 100vh;
    display: flex;
    justify-content: center;
    align-items: center;
    padding: 36px 20px;
  }}
  .wrap {{ width: 100%; max-width: 820px; display: flex; flex-direction: column; gap: 18px; }}
  .head {{ display: flex; justify-content: space-between; align-items: flex-end; }}
  .kicker {{ font-size: 13px; letter-spacing: 0.12em; color: #7DD3FC; margin-bottom: 6px; }}
  .title {{ font-size: 28px; font-weight: 700; color: #F8FAFC; }}
  .rank {{
    font-size: 14px;
    font-weight: 700;
    color: #0B131E;
    background: #38BDF8;
    padding: 6px 14px;
    border-radius: 6px;
  }}
  .panel {{
    background-color: #0B131E;
    background-image:
      linear-gradient(rgba(56,189,248,0.06) 1px, transparent 1px),
      linear-gradient(90deg, rgba(56,189,248,0.06) 1px, transparent 1px);
    background-size: 28px 28px;
    border: 1px solid #1E3A54;
    border-radius: 16px;
    padding: 28px;
    display: flex;
    flex-direction: column;
    gap: 24px;
  }}
  .grid-2 {{ display: grid; grid-template-columns: 1.15fr 0.85fr; gap: 26px; align-items: center; }}
  @media (max-width: 720px) {{ .grid-2 {{ grid-template-columns: 1fr; }} }}
  .zone-bars {{ display: flex; flex-direction: column; gap: 14px; }}
  .zb-head {{ display: flex; justify-content: space-between; font-size: 15px; color: #E0F2FE; margin-bottom: 6px; }}
  .zb-head b {{ color: #38BDF8; }}
  .zb-track {{ height: 8px; background: rgba(56,189,248,0.14); border-radius: 99px; overflow: hidden; }}
  .zb-fill {{ height: 100%; background: #38BDF8; border-radius: 99px; }}
  .q-box {{
    background: rgba(11,19,30,0.85);
    border: 1px solid rgba(56,189,248,0.28);
    border-radius: 12px;
    padding: 18px 20px;
  }}
  .q-head {{ display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 14px; }}
  .q-title {{ font-size: 15px; font-weight: 700; color: #E0F2FE; }}
  .q-jump {{ font-size: 17px; font-weight: 700; color: #F8FAFC; }}
  .q-jump em {{ font-style: normal; color: #38BDF8; margin: 0 6px; }}
  .q-chart {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; align-items: end; height: 130px; }}
  .q-col {{ display: flex; flex-direction: column; align-items: center; gap: 6px; height: 100%; justify-content: flex-end; }}
  .q-val {{ font-size: 13px; color: #7DD3FC; font-weight: 700; }}
  .q-bar-wrap {{ width: 38px; height: 82px; background: rgba(56,189,248,0.1); border-radius: 6px; display: flex; align-items: flex-end; overflow: hidden; }}
  .q-bar {{ width: 100%; background: linear-gradient(180deg, #7DD3FC, #0284C7); border-radius: 6px 6px 0 0; }}
  .q-lbl {{ font-size: 12px; color: #94A3B8; }}
  .metrics-strip {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; }}
  .m-card {{
    background: rgba(11,19,30,0.75);
    border: 1px solid rgba(56,189,248,0.2);
    border-radius: 10px;
    padding: 14px 16px;
  }}
  .m-k {{ font-size: 12.5px; color: #93C5FD; margin-bottom: 4px; }}
  .m-v {{ font-size: 22px; font-weight: 800; color: #F8FAFC; }}
</style>
</head>
<body>
  <div class="wrap">
    <div class="head">
      <div>
        <div class="kicker mono">MODE 03 // SCAN_ID {stats.year}-DELEGATION{demo_badge}</div>
        <div class="title">2026 大脑外包体检报告</div>
      </div>
      <div class="rank">{esc(stats.evolution_rank)}</div>
    </div>

    <div class="panel">
      <div class="grid-2">
        <div>{brain_svg}</div>
        <div class="zone-bars">
          <div>
            <div class="zb-head"><span>执行区（改代码 / 跑终端命令）</span><b class="mono">{stats.execution_pct}%</b></div>
            <div class="zb-track"><div class="zb-fill" style="width:{stats.execution_pct}%;"></div></div>
          </div>
          <div>
            <div class="zb-head"><span>检索区（查文档 / 翻旧项目）</span><b class="mono">{stats.retrieval_pct}%</b></div>
            <div class="zb-track"><div class="zb-fill" style="width:{stats.retrieval_pct}%;"></div></div>
          </div>
          <div>
            <div class="zb-head"><span>调度区（拆活 / 派发子 Agent）</span><b class="mono">{stats.orchestration_pct}%</b></div>
            <div class="zb-track"><div class="zb-fill" style="width:{stats.orchestration_pct}%;"></div></div>
          </div>
        </div>
      </div>

      <div class="q-box">
        <div class="q-head">
          <span class="q-title">Q1 → Q4 人机放大倍数进化（单次发问驱动 AI 自动执行的工具步数）</span>
          <span class="q-jump mono">1字:{stats.q1_steps_per_prompt:.1f}步 <em>→</em> 1字:{stats.q4_steps_per_prompt:.1f}步</span>
        </div>
        <div class="q-chart">{"".join(q_bars)}</div>
      </div>

      <div class="metrics-strip">
        <div class="m-card"><div class="m-k">最长无人干预连续执行</div><div class="m-v mono">{stats.max_autonomous_chain:,} 步</div></div>
        <div class="m-card"><div class="m-k">全年累计外包终端命令</div><div class="m-v mono">{stats.total_commands:,} 条</div></div>
        <div class="m-card"><div class="m-k">最长单次深度思考</div><div class="m-v mono">{stats.longest_thought_minutes:.1f} 分钟</div></div>
      </div>
    </div>
  </div>
</body>
</html>
"""
