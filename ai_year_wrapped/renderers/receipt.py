"""Mode 02 renderer: Interactive 2026 AI Thermal Supermarket Receipt."""

from __future__ import annotations

from ..models import YearStats
from .common import BASE_CSS, build_barcode_svg, build_sawtooth_svg, fmt_tokens_short


def render_receipt_html(stats: YearStats) -> str:
    top_teeth = build_sawtooth_svg(620, 42, flip=False)
    bot_teeth = build_sawtooth_svg(620, 42, flip=True)
    code_str = f"{stats.year}-TOKEN-WRAPPED-{fmt_tokens_short(stats.total_tokens)}"
    barcode = build_barcode_svg(code_str)
    stamp_line1 = "以熬夜抵扣" if stats.late_night_prompts >= 10 else "全年已结清"
    stamp_line2 = "厂商已亏" if stats.roi_multiplier >= 2.0 else "理智消费"
    kettles = max(1, int(stats.total_tokens / 120_000_000))
    demo_badge = " · SAMPLE DATA" if stats.is_demo else ""

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>02 · {stats.year} AI 薅羊毛热敏小票</title>
<style>
{BASE_CSS}
  body {{
    min-height: 100vh;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 36px 20px;
  }}
  .wrap {{ width: 100%; max-width: 720px; display: flex; flex-direction: column; align-items: center; gap: 22px; }}
  .head {{ width: 100%; display: flex; justify-content: space-between; align-items: flex-end; }}
  .kicker {{ font-size: 13px; letter-spacing: 0.12em; color: #8B95A5; margin-bottom: 6px; }}
  .title {{ font-size: 28px; font-weight: 700; color: #F8FAFC; }}
  .btn {{
    background: #1E222B;
    border: 1px solid #303746;
    color: #E2E8F0;
    padding: 8px 14px;
    border-radius: 8px;
    font-size: 14px;
    cursor: pointer;
    font-weight: 600;
  }}
  .btn:hover {{ background: #272D39; }}
  .printer-slot {{
    width: 100%;
    max-width: 560px;
    height: 16px;
    background: #07080B;
    border: 1px solid #2A303C;
    border-radius: 999px;
    box-shadow: inset 0 4px 10px rgba(0,0,0,0.85);
    position: relative;
    z-index: 3;
  }}
  .feed-window {{
    width: 100%;
    max-width: 530px;
    overflow: hidden;
    margin-top: -10px;
    padding: 12px 16px 28px;
  }}
  .receipt-wrap {{
    position: relative;
    filter: drop-shadow(0 20px 32px rgba(0,0,0,0.62));
    transform: translateY(-100%);
    transition: transform 2.2s steps(26, end);
  }}
  .receipt-wrap.printed {{
    transform: translateY(0);
  }}
  .receipt-paper {{
    background: #F6F3EB;
    color: #1A1917;
    padding: 22px 30px 20px;
    position: relative;
  }}
  .rcpt-head {{
    text-align: center;
    border-bottom: 1.5px dashed #8C887D;
    padding-bottom: 12px;
    margin-bottom: 14px;
  }}
  .rcpt-store {{ font-size: 21px; font-weight: 800; letter-spacing: 0.08em; color: #111; }}
  .rcpt-meta {{ font-size: 12.5px; color: #57534E; margin-top: 4px; }}
  .rcpt-items {{
    display: flex;
    flex-direction: column;
    gap: 9px;
    padding-bottom: 14px;
    border-bottom: 1.5px dashed #8C887D;
    margin-bottom: 14px;
  }}
  .rcpt-row {{ display: flex; justify-content: space-between; align-items: baseline; font-size: 16px; }}
  .rcpt-row .k {{ color: #1F1E1B; font-weight: 600; }}
  .rcpt-row .k small {{ font-weight: 400; color: #6B665D; font-size: 13px; }}
  .rcpt-row .v {{ font-weight: 700; color: #111; }}
  .rcpt-totals {{
    display: flex;
    flex-direction: column;
    gap: 6px;
    padding-bottom: 12px;
    border-bottom: 1.5px dashed #8C887D;
  }}
  .rcpt-sub {{ display: flex; justify-content: space-between; font-size: 14px; color: #57534E; }}
  .rcpt-grand {{ display: flex; justify-content: space-between; align-items: baseline; margin-top: 6px; }}
  .rcpt-grand .gl {{ font-size: 19px; font-weight: 800; color: #111; }}
  .rcpt-grand .gv {{ font-size: 30px; font-weight: 900; color: #B91C1C; }}
  .rcpt-foot {{ margin-top: 14px; }}
  .rcpt-code {{ font-size: 12px; color: #6B665D; margin-top: 4px; letter-spacing: 0.12em; }}
  .stamp {{
    position: absolute;
    right: 26px;
    bottom: 24px;
    border: 3px solid rgba(196,40,32,0.85);
    border-radius: 8px;
    padding: 6px 12px;
    color: rgba(196,40,32,0.88);
    font-weight: 800;
    font-size: 16px;
    letter-spacing: 0.08em;
    transform: rotate(-11deg);
    background: rgba(246,243,235,0.84);
    box-shadow: inset 0 0 0 1.5px rgba(196,40,32,0.45);
    text-align: center;
    line-height: 1.25;
  }}
</style>
</head>
<body>
  <div class="wrap">
    <div class="head">
      <div>
        <div class="kicker mono">MODE 02 // THE {stats.year} COMPUTE RECEIPT{demo_badge}</div>
        <div class="title">{stats.year} AI 薅羊毛热敏小票</div>
      </div>
      <button class="btn" id="btnReprint">重新吐纸</button>
    </div>

    <div class="printer-slot"></div>
    <div class="feed-window">
      <div class="receipt-wrap" id="receipt">
        {top_teeth}
        <div class="receipt-paper">
          <div class="rcpt-head">
            <div class="rcpt-store mono">AI COMPUTE SUPERMART</div>
            <div class="rcpt-meta mono">{stats.year} 年度算力消费小票 · LOCAL LOGS ONLY</div>
          </div>
          <div class="rcpt-items">
            <div class="rcpt-row"><span class="k">凌晨急诊包 <small>(00:00–05:00 对话)</small></span><span class="v mono">× {stats.late_night_prompts:,}</span></div>
            <div class="rcpt-row"><span class="k">反悔退货券 <small>(ESC 中断与回滚)</small></span><span class="v mono">× {stats.interrupts:,}</span></div>
            <div class="rcpt-row"><span class="k">临时外包工 <small>(Subagents 雇佣)</small></span><span class="v mono">× {stats.subagents_spawned:,}</span></div>
            <div class="rcpt-row"><span class="k">情绪安抚费 <small>(AI 夸「好问题」)</small></span><span class="v mono">× {stats.ai_praise_count:,}</span></div>
            <div class="rcpt-row"><span class="k">礼貌返现券 <small>(你说「谢谢」)</small></span><span class="v mono">× {stats.user_thanks_count:,}</span></div>
            <div class="rcpt-row"><span class="k">算力烧水费 <small>(约烧开 {kettles:,} 壶热水)</small></span><span class="v mono">{fmt_tokens_short(stats.total_tokens)}</span></div>
          </div>
          <div class="rcpt-totals">
            <div class="rcpt-sub mono"><span>按 API 公开单价折算</span><span>${stats.estimated_api_usd:,.2f}</span></div>
            <div class="rcpt-sub mono"><span>实际全年包月订阅费</span><span>-${stats.annual_subscription_usd:,.2f}</span></div>
            <div class="rcpt-grand"><span class="gl">年度白嫖回本倍率</span><span class="gv mono">{stats.roi_multiplier:.1f}×</span></div>
          </div>
          <div class="rcpt-foot">
            {barcode}
            <div class="rcpt-code mono">{code_str}</div>
          </div>
          <div class="stamp">{stamp_line1}<br/>{stamp_line2}</div>
        </div>
        {bot_teeth}
      </div>
    </div>
  </div>

<script>
  const rcpt = document.getElementById('receipt');
  function printNow() {{
    rcpt.classList.remove('printed');
    void rcpt.offsetWidth;
    requestAnimationFrame(() => rcpt.classList.add('printed'));
  }}
  document.getElementById('btnReprint').addEventListener('click', printNow);
  setTimeout(printNow, 150);
</script>
</body>
</html>
"""
