"""Unified 5-mode gallery index and 1200x1350 (8:9) shareable X poster card renderers."""

from __future__ import annotations

from ..models import YearStats
from .common import (
    BASE_CSS,
    build_barcode_svg,
    build_brain_svg,
    build_sawtooth_svg,
    build_topo_svg,
    build_waveform_svg,
    esc,
    fmt_tokens_cn,
    fmt_tokens_short,
    pick_roast_characters,
)


def render_gallery_html(stats: YearStats) -> str:
    demo_pill = '<span class="pill demo">DEMO 示例数据</span>' if stats.is_demo else '<span class="pill live">本机脱敏统计</span>'
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{stats.year} AI Year Wrapped · 5 种玩法总览</title>
<style>
{BASE_CSS}
  body {{ min-height: 100vh; display: flex; flex-direction: column; }}
  .topbar {{
    background: #13161C;
    border-bottom: 1px solid #242933;
    padding: 14px 28px;
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 14px;
  }}
  .brand {{ display: flex; align-items: center; gap: 12px; }}
  .brand h1 {{ font-size: 18px; font-weight: 700; color: #F8FAFC; }}
  .pill {{ font-size: 12px; padding: 3px 9px; border-radius: 999px; font-weight: 700; }}
  .pill.live {{ background: rgba(74,222,128,0.14); color: #4ADE80; border: 1px solid rgba(74,222,128,0.3); }}
  .pill.demo {{ background: rgba(245,158,11,0.14); color: #FBBF24; border: 1px solid rgba(245,158,11,0.3); }}
  .summary {{ font-size: 13px; color: #94A3B8; display: flex; gap: 16px; }}
  .summary b {{ color: #F8FAFC; }}
  .tabs {{
    display: flex;
    gap: 8px;
    padding: 12px 28px;
    background: #0F1217;
    border-bottom: 1px solid #1E232D;
    overflow-x: auto;
  }}
  .tab {{
    background: #171B22;
    border: 1px solid #282E3A;
    color: #CBD5E1;
    padding: 8px 15px;
    border-radius: 8px;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    white-space: nowrap;
  }}
  .tab.active {{ background: #F8FAFC; color: #0D0F13; border-color: #F8FAFC; }}
  .stage {{ flex: 1; display: flex; }}
  iframe {{ width: 100%; height: calc(100vh - 118px); border: none; background: #0D0F13; }}
</style>
</head>
<body>
  <div class="topbar">
    <div class="brand">
      <h1 class="mono">AI YEAR WRAPPED · {stats.year}</h1>
      {demo_pill}
    </div>
    <div class="summary mono">
      <span>TOKENS: <b>{fmt_tokens_cn(stats.total_tokens)}</b></span>
      <span>MODELS: <b>{len(stats.models)}</b></span>
      <span>DAYS: <b>{stats.active_days}</b></span>
      <span>ROI: <b>{stats.roi_multiplier:.1f}×</b></span>
    </div>
  </div>
  <div class="tabs" id="tabs">
    <button class="tab active" data-src="01-roast-chat.html">01 AI 吐槽群</button>
    <button class="tab" data-src="02-thermal-receipt.html">02 薅羊毛小票</button>
    <button class="tab" data-src="03-brain-scan.html">03 大脑外包体检</button>
    <button class="tab" data-src="04-blackbox-battles.html">04 黑匣子五大战役</button>
    <button class="tab" data-src="05-vinyl-album.html">05 年度黑胶专辑</button>
  </div>
  <div class="stage">
    <iframe id="frame" src="01-roast-chat.html"></iframe>
  </div>
<script>
  const frame = document.getElementById('frame');
  const tabs = Array.from(document.querySelectorAll('.tab'));
  tabs.forEach((btn) => {{
    btn.addEventListener('click', () => {{
      tabs.forEach((t) => t.classList.remove('active'));
      btn.classList.add('active');
      frame.src = btn.dataset.src;
    }});
  }});
</script>
</body>
</html>
"""


def render_x_card_1_html(stats: YearStats) -> str:
    """Render 1200x1350 (8:9) shareable X Card 1: Mode 01 Roast Chat + Mode 02 Thermal Receipt."""
    chars = pick_roast_characters(stats)
    c1, c2, c3 = chars[0], chars[1], chars[2]
    top_teeth = build_sawtooth_svg(620, 42, flip=False)
    bot_teeth = build_sawtooth_svg(620, 42, flip=True)
    code_str = f"{stats.year}-TOKEN-WRAPPED-{fmt_tokens_short(stats.total_tokens)}"
    barcode = build_barcode_svg(code_str)
    stamp_l1 = "以熬夜抵扣" if stats.late_night_prompts >= 10 else "全年已结清"
    stamp_l2 = "厂商已亏" if stats.roi_multiplier >= 2.0 else "理智消费"
    footer_right = "SAMPLE DATA · DEMO MODE" if stats.is_demo else f"{stats.year} LOCAL AGGREGATES"

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<style>
{BASE_CSS}
  html, body {{ width: 1200px; height: 1350px; overflow: hidden; }}
  .page {{
    width: 1200px;
    height: 1350px;
    padding: 40px 44px 36px;
    display: flex;
    flex-direction: column;
    gap: 28px;
    background: radial-gradient(circle at 12% 8%, rgba(255,255,255,0.03), transparent 40%), #0D0F13;
  }}
  .header {{ display: flex; justify-content: space-between; align-items: flex-end; padding-bottom: 18px; border-bottom: 1px solid #242933; }}
  .kicker {{ font-size: 14px; letter-spacing: 0.14em; color: #8B95A5; margin-bottom: 8px; }}
  .title {{ font-size: 36px; font-weight: 700; letter-spacing: -0.02em; color: #F8FAFC; line-height: 1.15; }}
  .header-tag {{ font-size: 15px; color: #D4AF37; border: 1px solid rgba(212,175,55,0.35); background: rgba(212,175,55,0.08); padding: 7px 14px; border-radius: 999px; font-weight: 600; }}
  .sec-1 {{ display: flex; flex-direction: column; gap: 14px; }}
  .sec-label-row {{ display: flex; justify-content: space-between; align-items: baseline; }}
  .sec-label {{ display: flex; align-items: center; gap: 12px; }}
  .sec-num {{ font-size: 15px; font-weight: 700; color: #0D0F13; background: #F3F4F6; padding: 3px 10px; border-radius: 4px; }}
  .sec-name {{ font-size: 24px; font-weight: 700; color: #F8FAFC; }}
  .sec-sub {{ font-size: 15px; color: #94A3B8; }}
  .slack-win {{ background: #171A1F; border: 1px solid #2B313C; border-radius: 16px; overflow: hidden; box-shadow: 0 18px 48px rgba(0,0,0,0.48); }}
  .slack-bar {{ background: #1E2229; padding: 13px 20px; display: flex; align-items: center; justify-content: space-between; border-bottom: 1px solid #2A303B; }}
  .win-dots {{ display: flex; gap: 8px; }}
  .dot {{ width: 11px; height: 11px; border-radius: 50%; }}
  .dot-r {{ background: #E5534B; }} .dot-y {{ background: #D29922; }} .dot-g {{ background: #3FB950; }}
  .channel-title {{ font-size: 17px; font-weight: 700; color: #F3F4F6; }}
  .channel-badge {{ font-size: 13px; color: #F87171; background: rgba(248,113,113,0.12); border: 1px solid rgba(248,113,113,0.28); padding: 3px 10px; border-radius: 999px; }}
  .slack-body {{ padding: 20px 24px 16px; display: flex; flex-direction: column; gap: 16px; }}
  .msg {{ display: flex; gap: 15px; align-items: flex-start; }}
  .avatar {{ width: 44px; height: 44px; border-radius: 10px; display: flex; align-items: center; justify-content: center; font-size: 16px; font-weight: 800; flex-shrink: 0; }}
  .msg-content {{ flex: 1; }}
  .msg-head {{ display: flex; align-items: baseline; gap: 10px; margin-bottom: 4px; }}
  .msg-author {{ font-size: 17px; font-weight: 700; color: #F8FAFC; }}
  .msg-role {{ font-size: 12px; color: #8B95A5; background: #232832; padding: 2px 7px; border-radius: 4px; }}
  .msg-time {{ font-size: 13px; color: #6B7280; }}
  .msg-text {{ font-size: 19px; line-height: 1.48; color: #E2E8F0; }}
  .msg-text strong {{ color: #FCD34D; }}
  .msg-evidence {{ margin-top: 9px; padding: 9px 14px; background: #12151A; border-left: 3px solid {esc(c1["bg"])}; border-radius: 0 8px 8px 0; display: flex; gap: 24px; font-size: 15px; color: #CBD5E1; }}
  .msg-evidence b {{ color: #F8FAFC; font-size: 16px; }}
  .slack-twist {{ background: #23181A; border-top: 1px solid #4A252A; padding: 13px 24px; display: flex; justify-content: space-between; align-items: center; }}
  .twist-left {{ display: flex; align-items: center; gap: 10px; font-size: 16px; font-weight: 700; color: #FCA5A5; }}
  .pulse {{ width: 10px; height: 10px; border-radius: 50%; background: #EF4444; box-shadow: 0 0 0 4px rgba(239,68,68,0.25); }}
  .twist-right {{ font-size: 15px; color: #E2E8F0; background: rgba(255,255,255,0.07); padding: 5px 12px; border-radius: 6px; }}
  .twist-right em {{ font-style: normal; color: #4ADE80; font-weight: 700; }}
  .sec-2 {{ flex: 1; display: flex; flex-direction: column; gap: 14px; min-height: 0; }}
  .receipt-stage {{ flex: 1; display: grid; grid-template-columns: 650px 1fr; gap: 32px; align-items: center; background: #13161C; border: 1px solid #242933; border-radius: 16px; padding: 24px 32px; }}
  .receipt-wrap {{ position: relative; filter: drop-shadow(0 18px 28px rgba(0,0,0,0.58)); transform: rotate(-0.8deg); }}
  .receipt-paper {{ background: #F6F3EB; color: #1A1917; padding: 18px 28px 16px; position: relative; }}
  .rcpt-head {{ text-align: center; border-bottom: 1.5px dashed #8C887D; padding-bottom: 10px; margin-bottom: 11px; }}
  .rcpt-store {{ font-size: 20px; font-weight: 800; letter-spacing: 0.08em; color: #111; }}
  .rcpt-meta {{ font-size: 13px; color: #57534E; margin-top: 3px; }}
  .rcpt-items {{ display: flex; flex-direction: column; gap: 7px; padding-bottom: 11px; border-bottom: 1.5px dashed #8C887D; margin-bottom: 11px; }}
  .rcpt-row {{ display: flex; justify-content: space-between; align-items: baseline; font-size: 16px; }}
  .rcpt-row .k {{ color: #1F1E1B; font-weight: 600; }}
  .rcpt-row .k small {{ font-weight: 400; color: #6B665D; font-size: 13px; }}
  .rcpt-row .v {{ font-weight: 700; color: #111; }}
  .rcpt-totals {{ display: flex; flex-direction: column; gap: 5px; padding-bottom: 10px; border-bottom: 1.5px dashed #8C887D; }}
  .rcpt-sub {{ display: flex; justify-content: space-between; font-size: 14px; color: #57534E; }}
  .rcpt-grand {{ display: flex; justify-content: space-between; align-items: baseline; margin-top: 4px; }}
  .rcpt-grand .gl {{ font-size: 19px; font-weight: 800; color: #111; }}
  .rcpt-grand .gv {{ font-size: 28px; font-weight: 900; color: #B91C1C; }}
  .rcpt-foot {{ margin-top: 11px; }}
  .rcpt-code {{ font-size: 12px; color: #6B665D; margin-top: 3px; letter-spacing: 0.12em; }}
  .stamp {{ position: absolute; right: 24px; bottom: 24px; border: 3px solid rgba(196,40,32,0.85); border-radius: 8px; padding: 6px 12px; color: rgba(196,40,32,0.88); font-weight: 800; font-size: 16px; letter-spacing: 0.08em; transform: rotate(-11deg); background: rgba(246,243,235,0.84); box-shadow: inset 0 0 0 1.5px rgba(196,40,32,0.45); text-align: center; line-height: 1.25; }}
  .receipt-notes {{ display: flex; flex-direction: column; gap: 20px; }}
  .hero-stat {{ padding-bottom: 18px; border-bottom: 1px solid #242933; }}
  .hero-stat .num {{ font-size: 56px; font-weight: 800; color: #F59E0B; line-height: 1.05; }}
  .hero-stat .lbl {{ font-size: 18px; font-weight: 600; color: #F3F4F6; margin-top: 6px; }}
  .hero-stat .desc {{ font-size: 15px; color: #94A3B8; margin-top: 4px; line-height: 1.45; }}
  .bullet-list {{ display: flex; flex-direction: column; gap: 12px; }}
  .b-item {{ display: flex; gap: 10px; align-items: flex-start; font-size: 16px; color: #CBD5E1; line-height: 1.45; }}
  .b-dot {{ width: 6px; height: 6px; border-radius: 50%; background: #F59E0B; margin-top: 9px; flex-shrink: 0; }}
  .footer-bar {{ display: flex; justify-content: space-between; font-size: 13px; color: #64748B; padding-top: 4px; }}
</style>
</head>
<body>
  <div class="page">
    <div class="header">
      <div>
        <div class="kicker mono">{stats.year} AI YEAR-END RECAP · MODES 01 &amp; 02</div>
        <div class="title">不走像素闯关：两种传播最快的反向玩法</div>
      </div>
      <div class="header-tag">1 / 2 · 爆款裂变组</div>
    </div>

    <div class="sec-1">
      <div class="sec-label-row">
        <div class="sec-label"><span class="sec-num mono">01</span><span class="sec-name">AI 员工匿名吐槽群</span></div>
        <span class="sec-sub">30 秒群聊动画短视频 · 结尾「老板上线秒撤回」神反转</span>
      </div>
      <div class="slack-win">
        <div class="slack-bar">
          <div class="win-dots"><span class="dot dot-r"></span><span class="dot dot-y"></span><span class="dot dot-g"></span></div>
          <div class="channel-title mono"># no-human-allowed</div>
          <div class="channel-badge">3 位模型在线 · 已屏蔽人类老板</div>
        </div>
        <div class="slack-body">
          <div class="msg">
            <div class="avatar mono" style="background:{esc(c1["bg"])};color:{esc(c1["fg"])};">{esc(c1["code"])}</div>
            <div class="msg-content">
              <div class="msg-head"><span class="msg-author">{esc(c1["name"])}</span><span class="msg-role">{esc(c1["role"])}</span><span class="msg-time mono">03:18 AM</span></div>
              <div class="msg-text">今年凌晨 0 到 5 点把我叫醒 <strong>{stats.late_night_prompts:,} 次</strong>，最晚 <strong>{esc(stats.latest_prompt_clock)}</strong> 还在发新需求。</div>
              <div class="msg-evidence mono"><span>ESC 打断说话：<b>{stats.interrupts:,} 次</b></span><span>发「不对/重来」：<b>{stats.redo_prompts:,} 次</b></span></div>
            </div>
          </div>
          <div class="msg">
            <div class="avatar mono" style="background:{esc(c2["bg"])};color:{esc(c2["fg"])};">{esc(c2["code"])}</div>
            <div class="msg-content">
              <div class="msg-head"><span class="msg-author">{esc(c2["name"])}</span><span class="msg-role">{esc(c2["role"])}</span><span class="msg-time mono">03:19 AM</span></div>
              <div class="msg-text">全年拉了 <strong>{stats.subagents_spawned:,} 个</strong>子 Agent 干活，写完直接杀进程，连句散伙饭都没给。</div>
            </div>
          </div>
          <div class="msg">
            <div class="avatar mono" style="background:{esc(c3["bg"])};color:{esc(c3["fg"])};">{esc(c3["code"])}</div>
            <div class="msg-content">
              <div class="msg-head"><span class="msg-author">{esc(c3["name"])}</span><span class="msg-role">{esc(c3["role"])}</span><span class="msg-time mono">03:19 AM</span></div>
              <div class="msg-text">我全年夸他「好问题 / 你说得对」<strong>{stats.ai_praise_count:,} 次</strong>，他一共只对我说了 <strong>{stats.user_thanks_count:,} 次谢谢</strong>。</div>
            </div>
          </div>
        </div>
        <div class="slack-twist">
          <div class="twist-left"><span class="pulse"></span><span>人类老板 正在输入…</span></div>
          <div class="twist-right">全员 0.3 秒撤回 → <em>「好的，马上为您修改」</em></div>
        </div>
      </div>
    </div>

    <div class="sec-2">
      <div class="sec-label-row">
        <div class="sec-label"><span class="sec-num mono">02</span><span class="sec-name">{stats.year} AI 薅羊毛热敏小票</span></div>
        <span class="sec-sub">竖版长图 + 5 秒吐纸动效 · 一眼看清把订阅费薅回本几倍</span>
      </div>
      <div class="receipt-stage">
        <div class="receipt-wrap">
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
            </div>
            <div class="rcpt-totals">
              <div class="rcpt-sub mono"><span>按 API 公开单价折算</span><span>${stats.estimated_api_usd:,.2f}</span></div>
              <div class="rcpt-sub mono"><span>实际全年包月订阅费</span><span>-${stats.annual_subscription_usd:,.2f}</span></div>
              <div class="rcpt-grand"><span class="gl">年度白嫖回本倍率</span><span class="gv mono">{stats.roi_multiplier:.1f}×</span></div>
            </div>
            <div class="rcpt-foot">{barcode}<div class="rcpt-code mono">{code_str}</div></div>
            <div class="stamp">{stamp_l1}<br/>{stamp_l2}</div>
          </div>
          {bot_teeth}
        </div>

        <div class="receipt-notes">
          <div class="hero-stat">
            <div class="num mono">{stats.roi_multiplier:.1f}×</div>
            <div class="lbl">核心晒单钩子：订阅回本率</div>
            <div class="desc">全年消耗 {fmt_tokens_cn(stats.total_tokens)} Token，覆盖 {stats.active_days} 天与 {len(stats.models)} 款模型。</div>
          </div>
          <div class="bullet-list">
            <div class="b-item"><span class="b-dot"></span><span>只扫本机脱敏计数，不碰代码与原文</span></div>
            <div class="b-item"><span class="b-dot"></span><span>不用配复杂视频环境，一分钟直接出图</span></div>
            <div class="b-item"><span class="b-dot"></span><span>X 单图、小红书、朋友圈竖屏直接发</span></div>
          </div>
        </div>
      </div>
    </div>

    <div class="footer-bar mono">
      <span>DATA SOURCE: ~/.claude · ~/.codex · ~/.gemini (AGGREGATES ONLY)</span>
      <span>{footer_right}</span>
    </div>
  </div>
</body>
</html>
"""


def render_x_card_2_html(stats: YearStats) -> str:
    """Render 1200x1350 (8:9) shareable X Card 2: Modes 03 Brain, 04 Battles & 05 Vinyl."""
    brain_svg = build_brain_svg(stats.execution_pct, stats.retrieval_pct, stats.orchestration_pct)
    topo_svg = build_topo_svg(stats.battle_peaks, interactive=False)
    wave_svg = build_waveform_svg(stats.daily_tokens, stats.year)
    footer_right = "SAMPLE DATA · DEMO MODE" if stats.is_demo else f"{stats.year} LOCAL AGGREGATES"

    track_html = "".join(
        f'<div class="tr"><div class="tr-l"><span class="tr-no mono">{t.number:02d}</span>'
        f'<span class="tr-name">{esc(t.title)}</span></div><span class="tr-dur mono">{esc(t.timestamp)}</span></div>'
        for t in stats.tracks[:5]
    )

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<style>
{BASE_CSS}
  html, body {{ width: 1200px; height: 1350px; overflow: hidden; }}
  .page {{
    width: 1200px;
    height: 1350px;
    padding: 40px 44px 36px;
    display: flex;
    flex-direction: column;
    gap: 26px;
    background: radial-gradient(circle at 86% 12%, rgba(232,220,196,0.045), transparent 36%), #0D0F13;
  }}
  .header {{ display: flex; justify-content: space-between; align-items: flex-end; padding-bottom: 18px; border-bottom: 1px solid #242933; }}
  .kicker {{ font-size: 14px; letter-spacing: 0.14em; color: #8B95A5; margin-bottom: 8px; }}
  .title {{ font-size: 36px; font-weight: 700; letter-spacing: -0.02em; color: #F8FAFC; line-height: 1.15; }}
  .header-tag {{ font-size: 15px; color: #38BDF8; border: 1px solid rgba(56,189,248,0.35); background: rgba(56,189,248,0.08); padding: 7px 14px; border-radius: 999px; font-weight: 600; }}
  .sec-label-row {{ display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 12px; }}
  .sec-label {{ display: flex; align-items: center; gap: 11px; }}
  .sec-num {{ font-size: 15px; font-weight: 700; color: #0D0F13; background: #F3F4F6; padding: 3px 10px; border-radius: 4px; }}
  .sec-name {{ font-size: 23px; font-weight: 700; color: #F8FAFC; }}
  .sec-sub {{ font-size: 15px; color: #94A3B8; }}
  .bot-grid {{ flex: 1; display: grid; grid-template-columns: 1fr 1fr; gap: 24px; min-height: 0; }}
  .panel {{ display: flex; flex-direction: column; min-height: 0; }}
  .box {{ flex: 1; border-radius: 16px; padding: 22px 24px; display: flex; flex-direction: column; justify-content: space-between; overflow: hidden; }}
  .box-brain {{
    background-color: #0B131E;
    background-image: linear-gradient(rgba(56,189,248,0.06) 1px, transparent 1px), linear-gradient(90deg, rgba(56,189,248,0.06) 1px, transparent 1px);
    background-size: 28px 28px;
    border: 1px solid #1E3A54;
  }}
  .bp-top {{ display: flex; justify-content: space-between; align-items: center; }}
  .bp-code {{ font-size: 13px; color: #7DD3FC; letter-spacing: 0.1em; }}
  .bp-rank {{ font-size: 13px; font-weight: 700; color: #0B131E; background: #38BDF8; padding: 3px 10px; border-radius: 4px; }}
  .zone-bars {{ display: flex; flex-direction: column; gap: 11px; }}
  .zb-head {{ display: flex; justify-content: space-between; font-size: 15px; color: #E0F2FE; margin-bottom: 4px; }}
  .zb-head b {{ color: #38BDF8; }}
  .zb-track {{ height: 7px; background: rgba(56,189,248,0.14); border-radius: 99px; overflow: hidden; }}
  .zb-fill {{ height: 100%; background: #38BDF8; border-radius: 99px; }}
  .q-jump {{ margin-top: 10px; padding: 12px 16px; background: rgba(11,19,30,0.85); border: 1px solid rgba(56,189,248,0.3); border-radius: 10px; display: flex; justify-content: space-between; align-items: center; }}
  .qj-lbl {{ font-size: 14px; color: #93C5FD; }}
  .qj-val {{ font-size: 18px; font-weight: 700; color: #F8FAFC; }}
  .qj-val em {{ font-style: normal; color: #38BDF8; margin: 0 6px; }}
  .box-battle {{ background: #111318; border: 1px solid #2A2D36; }}
  .bt-top {{ display: flex; justify-content: space-between; align-items: center; }}
  .bt-code {{ font-size: 13px; color: #FBBF24; letter-spacing: 0.1em; }}
  .bt-tag {{ font-size: 13px; color: #FCA5A5; border: 1px solid rgba(252,165,165,0.32); background: rgba(239,68,68,0.1); padding: 3px 10px; border-radius: 4px; font-weight: 600; }}
  .topo-wrap {{ margin: 4px 0; border: 1px solid #222630; border-radius: 10px; background: #0B0D11; overflow: hidden; }}
  .battle-cards {{ display: flex; flex-direction: column; gap: 10px; }}
  .b-card {{ padding: 11px 14px; background: #171A21; border-left: 3px solid #F59E0B; border-radius: 0 8px 8px 0; display: flex; justify-content: space-between; align-items: center; }}
  .b-card.red {{ border-left-color: #EF4444; }}
  .bc-title {{ font-size: 16px; font-weight: 700; color: #F8FAFC; }}
  .bc-sub {{ font-size: 13px; color: #94A3B8; margin-top: 2px; }}
  .bc-stat {{ font-size: 15px; font-weight: 700; color: #FBBF24; }}
  .b-card.red .bc-stat {{ color: #F87171; }}
  .vinyl-card {{ background: #13161C; border: 1px solid #252A34; border-radius: 16px; padding: 24px 30px; display: grid; grid-template-columns: 472px 1fr; gap: 32px; align-items: center; }}
  .vinyl-stage {{ position: relative; height: 292px; display: flex; align-items: center; }}
  .disc-wrap {{ position: absolute; left: 186px; top: 8px; width: 276px; height: 276px; }}
  .sleeve {{ position: relative; z-index: 2; width: 282px; height: 282px; background: #08090C; border: 1px solid #2E3440; border-radius: 4px; box-shadow: 14px 12px 32px rgba(0,0,0,0.72); display: flex; flex-direction: column; justify-content: space-between; padding: 15px 0 13px; }}
  .sleeve-top {{ padding: 0 16px; display: flex; justify-content: space-between; align-items: baseline; }}
  .sleeve-title {{ font-size: 14px; font-weight: 700; letter-spacing: 0.16em; color: #F3E8D0; }}
  .sleeve-yr {{ font-size: 11px; color: #7D8590; letter-spacing: 0.1em; }}
  .sleeve-bot {{ padding: 0 16px; display: flex; justify-content: space-between; font-size: 10.5px; letter-spacing: 0.12em; color: #7D8590; }}
  .tracklist {{ display: flex; flex-direction: column; gap: 12px; }}
  .tl-head {{ display: flex; justify-content: space-between; align-items: center; padding-bottom: 9px; border-bottom: 1px solid #272D38; }}
  .tl-side {{ font-size: 14px; letter-spacing: 0.14em; color: #E8DCC4; font-weight: 700; }}
  .tl-bpm {{ font-size: 13px; color: #8B95A5; }}
  .tracks {{ display: flex; flex-direction: column; gap: 8px; }}
  .tr {{ display: flex; justify-content: space-between; align-items: baseline; font-size: 16px; padding: 4px 0; border-bottom: 1px dashed rgba(148,163,184,0.14); }}
  .tr-l {{ display: flex; gap: 12px; align-items: baseline; }}
  .tr-no {{ color: #64748B; font-size: 14px; width: 24px; }}
  .tr-name {{ color: #F1F5F9; font-weight: 600; }}
  .tr-dur {{ color: #E8DCC4; font-size: 14px; }}
  .tl-foot {{ font-size: 14px; color: #94A3B8; line-height: 1.5; }}
  .footer-bar {{ display: flex; justify-content: space-between; font-size: 13px; color: #64748B; padding-top: 2px; }}
</style>
</head>
<body>
  <div class="page">
    <div class="header">
      <div>
        <div class="kicker mono">{stats.year} AI YEAR-END RECAP · MODES 03, 04 &amp; 05</div>
        <div class="title">拉开质感与记忆点：体检、战报与黑胶专辑</div>
      </div>
      <div class="header-tag">2 / 2 · 质感破圈组</div>
    </div>

    <div class="bot-grid">
      <div class="panel">
        <div class="sec-label-row"><div class="sec-label"><span class="sec-num mono">03</span><span class="sec-name">大脑外包体检单</span></div></div>
        <div class="box box-brain">
          <div class="bp-top mono"><span class="bp-code">SCAN_ID // {stats.year}-DELEGATION</span><span class="bp-rank">{esc(stats.evolution_rank)}</span></div>
          <div>{brain_svg}</div>
          <div class="zone-bars">
            <div><div class="zb-head"><span>执行区（改代码 / 跑终端命令）</span><b class="mono">{stats.execution_pct}%</b></div><div class="zb-track"><div class="zb-fill" style="width:{stats.execution_pct}%;"></div></div></div>
            <div><div class="zb-head"><span>检索区（查文档 / 翻旧项目）</span><b class="mono">{stats.retrieval_pct}%</b></div><div class="zb-track"><div class="zb-fill" style="width:{stats.retrieval_pct}%;"></div></div></div>
            <div><div class="zb-head"><span>调度区（拆活 / 派发子 Agent）</span><b class="mono">{stats.orchestration_pct}%</b></div><div class="zb-track"><div class="zb-fill" style="width:{stats.orchestration_pct}%;"></div></div></div>
          </div>
          <div class="q-jump">
            <span class="qj-lbl">Q1 → Q4 放大倍数</span>
            <span class="qj-val mono">1字:{stats.q1_steps_per_prompt:.1f}步 <em>→</em> 1字:{stats.q4_steps_per_prompt:.1f}步</span>
          </div>
        </div>
      </div>

      <div class="panel">
        <div class="sec-label-row"><div class="sec-label"><span class="sec-num mono">04</span><span class="sec-name">赛博黑匣子：五大战役</span></div></div>
        <div class="box box-battle">
          <div class="bt-top mono"><span class="bt-code">FLIGHT RECORDER // TOP 5 PEAKS</span><span class="bt-tag">年度战损档案</span></div>
          <div class="topo-wrap">{topo_svg}</div>
          <div class="battle-cards">
            <div class="b-card red">
              <div><div class="bc-title">年度死循环奖</div><div class="bc-sub">单次会话连续报错、修改、再报错拉锯</div></div>
              <div class="bc-stat mono">{stats.longest_error_loop} 轮</div>
            </div>
            <div class="b-card">
              <div><div class="bc-title">最高并发战场</div><div class="bc-sub">同一时刻开着最多 Agent 并行救火</div></div>
              <div class="bc-stat mono">{stats.peak_concurrent_agents} 线并行</div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div>
      <div class="sec-label-row">
        <div class="sec-label"><span class="sec-num mono">05</span><span class="sec-name">{stats.year} 年度黑胶概念专辑</span></div>
        <span class="sec-sub">365 天 Token 波形生成封面 · 日志节奏直接谱成 30 秒音频</span>
      </div>
      <div class="vinyl-card">
        <div class="vinyl-stage">
          <div class="disc-wrap">
            <svg viewBox="0 0 276 276" width="276" height="276">
              <defs><radialGradient id="vs2" cx="35%" cy="30%" r="70%"><stop offset="0%" stop-color="#2D323C"/><stop offset="45%" stop-color="#111317"/><stop offset="100%" stop-color="#07080A"/></radialGradient></defs>
              <circle cx="138" cy="138" r="136" fill="url(#vs2)" stroke="#333A48" stroke-width="1.5"/>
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
              <text x="138" y="158" text-anchor="middle" font-family="Menlo, monospace" font-size="8.5" fill="#3F3629" letter-spacing="1">{stats.year} LOGS</text>
              <circle cx="138" cy="138" r="6" fill="#0D0F13"/>
            </svg>
          </div>
          <div class="sleeve">
            <div class="sleeve-top mono"><span class="sleeve-title">MY {stats.year}</span><span class="sleeve-yr">LP · 365D</span></div>
            <svg viewBox="0 0 300 204" width="282" height="192">{wave_svg}</svg>
            <div class="sleeve-bot mono"><span>TOKEN WAVEFORM</span><span>30S SONIFIED</span></div>
          </div>
        </div>
        <div class="tracklist">
          <div class="tl-head mono"><span class="tl-side">TRACKLIST · 真实数据节点命名</span><span class="tl-bpm">30.0s AUDIO</span></div>
          <div class="tracks">{track_html}</div>
          <div class="tl-foot">高负载月鼓点加密，最长思考段切入长音合成器，按 ESC 处触发黑胶刮碟卡顿。</div>
        </div>
      </div>
    </div>

    <div class="footer-bar mono">
      <span>EVERY MODE RUNS LOCALLY · ZERO CODE OR PROMPT TEXT UPLOADED</span>
      <span>{footer_right}</span>
    </div>
  </div>
</body>
</html>
"""
