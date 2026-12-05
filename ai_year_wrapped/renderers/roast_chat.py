"""Mode 01 renderer: Interactive animated AI Staff Roast Group (#no-human-allowed)."""

from __future__ import annotations

from ..models import YearStats
from .common import BASE_CSS, esc, pick_roast_characters


def render_roast_chat_html(stats: YearStats) -> str:
    chars = pick_roast_characters(stats)
    c1, c2, c3 = chars[0], chars[1], chars[2]
    demo_badge = " · SAMPLE DATA" if stats.is_demo else ""

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>01 · AI 员工匿名吐槽群 ({stats.year})</title>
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
  .wrap {{ width: 100%; max-width: 820px; display: flex; flex-direction: column; gap: 18px; }}
  .head {{ display: flex; justify-content: space-between; align-items: flex-end; gap: 12px; }}
  .kicker {{ font-size: 13px; letter-spacing: 0.12em; color: #8B95A5; margin-bottom: 6px; }}
  .title {{ font-size: 28px; font-weight: 700; color: #F8FAFC; }}
  .controls {{ display: flex; gap: 10px; }}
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
  .slack-win {{
    background: #171A1F;
    border: 1px solid #2B313C;
    border-radius: 16px;
    overflow: hidden;
    box-shadow: 0 22px 54px rgba(0,0,0,0.52);
  }}
  .slack-bar {{
    background: #1E2229;
    padding: 14px 20px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-bottom: 1px solid #2A303B;
  }}
  .win-dots {{ display: flex; gap: 8px; }}
  .dot {{ width: 11px; height: 11px; border-radius: 50%; }}
  .dot-r {{ background: #E5534B; }}
  .dot-y {{ background: #D29922; }}
  .dot-g {{ background: #3FB950; }}
  .channel-title {{ font-size: 17px; font-weight: 700; color: #F3F4F6; }}
  .channel-badge {{
    font-size: 13px;
    color: #F87171;
    background: rgba(248,113,113,0.12);
    border: 1px solid rgba(248,113,113,0.28);
    padding: 3px 10px;
    border-radius: 999px;
  }}
  .slack-body {{ padding: 24px; display: flex; flex-direction: column; gap: 20px; min-height: 310px; }}
  .msg {{
    display: flex;
    gap: 15px;
    align-items: flex-start;
    opacity: 0;
    transform: translateY(10px);
    transition: opacity 0.4s ease, transform 0.4s ease;
  }}
  .msg.show {{ opacity: 1; transform: translateY(0); }}
  .avatar {{
    width: 44px;
    height: 44px;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 16px;
    font-weight: 800;
    flex-shrink: 0;
  }}
  .msg-content {{ flex: 1; }}
  .msg-head {{ display: flex; align-items: baseline; gap: 10px; margin-bottom: 4px; }}
  .msg-author {{ font-size: 17px; font-weight: 700; color: #F8FAFC; }}
  .msg-role {{ font-size: 12px; color: #8B95A5; background: #232832; padding: 2px 7px; border-radius: 4px; }}
  .msg-time {{ font-size: 13px; color: #6B7280; }}
  .msg-text {{ font-size: 18px; line-height: 1.5; color: #E2E8F0; }}
  .msg-text strong {{ color: #FCD34D; }}
  .msg-text.recalled {{ color: #4ADE80; font-weight: 600; }}
  .msg-evidence {{
    margin-top: 9px;
    padding: 9px 14px;
    background: #12151A;
    border-left: 3px solid {esc(c1["bg"])};
    border-radius: 0 8px 8px 0;
    display: flex;
    flex-wrap: wrap;
    gap: 20px;
    font-size: 14px;
    color: #CBD5E1;
  }}
  .msg-evidence b {{ color: #F8FAFC; }}
  .slack-twist {{
    background: #23181A;
    border-top: 1px solid #4A252A;
    padding: 14px 24px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    opacity: 0.25;
    transition: opacity 0.35s ease;
  }}
  .slack-twist.alert {{ opacity: 1; }}
  .twist-left {{ display: flex; align-items: center; gap: 10px; font-size: 15px; font-weight: 700; color: #FCA5A5; }}
  .pulse {{
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: #EF4444;
    box-shadow: 0 0 0 4px rgba(239,68,68,0.25);
  }}
  .twist-right {{ font-size: 14px; color: #E2E8F0; background: rgba(255,255,255,0.07); padding: 5px 12px; border-radius: 6px; }}
  .twist-right em {{ font-style: normal; color: #4ADE80; font-weight: 700; }}
  .foot {{ display: flex; justify-content: space-between; font-size: 13px; color: #64748B; }}
</style>
</head>
<body>
  <div class="wrap">
    <div class="head">
      <div>
        <div class="kicker mono">MODE 01 // {stats.year} AI BOSS ROAST{demo_badge}</div>
        <div class="title">AI 员工匿名吐槽群</div>
      </div>
      <div class="controls">
        <button class="btn" id="btnReplay">重播反转动画</button>
        <button class="btn" id="btnShowAll">展开吐槽实锤</button>
      </div>
    </div>

    <div class="slack-win">
      <div class="slack-bar">
        <div class="win-dots"><span class="dot dot-r"></span><span class="dot dot-y"></span><span class="dot dot-g"></span></div>
        <div class="channel-title mono"># no-human-allowed</div>
        <div class="channel-badge">3 位模型在线 · 已屏蔽人类老板</div>
      </div>

      <div class="slack-body" id="chatBody">
        <div class="msg" data-step="1">
          <div class="avatar mono" style="background:{esc(c1["bg"])};color:{esc(c1["fg"])};">{esc(c1["code"])}</div>
          <div class="msg-content">
            <div class="msg-head">
              <span class="msg-author">{esc(c1["name"])}</span>
              <span class="msg-role">{esc(c1["role"])}</span>
              <span class="msg-time mono">03:18 AM</span>
            </div>
            <div class="msg-text" data-orig='今年凌晨 0 到 5 点把我叫醒 <strong>{stats.late_night_prompts:,} 次</strong>，最晚 <strong>{esc(stats.latest_prompt_clock)}</strong> 还在发新需求。'>
              今年凌晨 0 到 5 点把我叫醒 <strong>{stats.late_night_prompts:,} 次</strong>，最晚 <strong>{esc(stats.latest_prompt_clock)}</strong> 还在发新需求。
            </div>
            <div class="msg-evidence mono" data-ev="1">
              <span>ESC 打断说话：<b>{stats.interrupts:,} 次</b></span>
              <span>发「不对/重来」：<b>{stats.redo_prompts:,} 次</b></span>
            </div>
          </div>
        </div>

        <div class="msg" data-step="2">
          <div class="avatar mono" style="background:{esc(c2["bg"])};color:{esc(c2["fg"])};">{esc(c2["code"])}</div>
          <div class="msg-content">
            <div class="msg-head">
              <span class="msg-author">{esc(c2["name"])}</span>
              <span class="msg-role">{esc(c2["role"])}</span>
              <span class="msg-time mono">03:19 AM</span>
            </div>
            <div class="msg-text" data-orig='全年拉了 <strong>{stats.subagents_spawned:,} 个</strong>子 Agent 干活，替他跑了 <strong>{stats.total_commands:,} 条</strong>命令，写完直接杀进程。'>
              全年拉了 <strong>{stats.subagents_spawned:,} 个</strong>子 Agent 干活，替他跑了 <strong>{stats.total_commands:,} 条</strong>命令，写完直接杀进程。
            </div>
          </div>
        </div>

        <div class="msg" data-step="3">
          <div class="avatar mono" style="background:{esc(c3["bg"])};color:{esc(c3["fg"])};">{esc(c3["code"])}</div>
          <div class="msg-content">
            <div class="msg-head">
              <span class="msg-author">{esc(c3["name"])}</span>
              <span class="msg-role">{esc(c3["role"])}</span>
              <span class="msg-time mono">03:19 AM</span>
            </div>
            <div class="msg-text" data-orig='我全年夸他「好问题 / 你说得对」<strong>{stats.ai_praise_count:,} 次</strong>，他一共只对我说了 <strong>{stats.user_thanks_count:,} 次谢谢</strong>。'>
              我全年夸他「好问题 / 你说得对」<strong>{stats.ai_praise_count:,} 次</strong>，他一共只对我说了 <strong>{stats.user_thanks_count:,} 次谢谢</strong>。
            </div>
          </div>
        </div>
      </div>

      <div class="slack-twist" id="twistBar">
        <div class="twist-left"><span class="pulse"></span><span id="twistStatus">人类老板 正在输入…</span></div>
        <div class="twist-right">全员 0.3 秒撤回 → <em>「好的，马上为您修改」</em></div>
      </div>
    </div>

    <div class="foot mono">
      <span>LOCAL LOGS ONLY · ZERO PROMPT TEXT STORED</span>
      <span>ACTIVE DAYS: {stats.active_days} · MODELS: {len(stats.models)}</span>
    </div>
  </div>

<script>
  const msgs = Array.from(document.querySelectorAll('.msg'));
  const twist = document.getElementById('twistBar');
  const timers = [];

  function clearTimers() {{
    while (timers.length) clearTimeout(timers.pop());
  }}

  function showOriginalAll() {{
    clearTimers();
    twist.classList.add('alert');
    msgs.forEach((m) => {{
      m.classList.add('show');
      const t = m.querySelector('.msg-text');
      t.classList.remove('recalled');
      t.innerHTML = t.dataset.orig;
      const ev = m.querySelector('.msg-evidence');
      if (ev) ev.style.display = 'flex';
    }});
  }}

  function playAnimation() {{
    clearTimers();
    twist.classList.remove('alert');
    msgs.forEach((m) => {{
      m.classList.remove('show');
      const t = m.querySelector('.msg-text');
      t.classList.remove('recalled');
      t.innerHTML = t.dataset.orig;
      const ev = m.querySelector('.msg-evidence');
      if (ev) ev.style.display = 'flex';
    }});

    msgs.forEach((m, idx) => {{
      timers.push(setTimeout(() => m.classList.add('show'), 400 + idx * 1200));
    }});

    timers.push(setTimeout(() => {{
      twist.classList.add('alert');
    }}, 4400));

    timers.push(setTimeout(() => {{
      const polite = ['好的，马上为您修改。', '收到，立刻按您最新要求调整！', '完全没问题，现在就开始跑测试。'];
      msgs.forEach((m, idx) => {{
        const t = m.querySelector('.msg-text');
        t.classList.add('recalled');
        t.textContent = polite[idx % polite.length];
        const ev = m.querySelector('.msg-evidence');
        if (ev) ev.style.display = 'none';
      }});
    }}, 5700));
  }}

  document.getElementById('btnReplay').addEventListener('click', playAnimation);
  document.getElementById('btnShowAll').addEventListener('click', showOriginalAll);
  playAnimation();
</script>
</body>
</html>
"""
