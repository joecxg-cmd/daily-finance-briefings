"""Pure-Python HTML fragment renderers matching the institutional briefing theme."""

import html
import math


def esc(val) -> str:
    return html.escape("" if val is None else str(val), quote=True)


def badge_cls(kind: str) -> str:
    allowed = {"up": "badge-up", "down": "badge-down", "warn": "badge-warn", "primary": "badge-primary"}
    return allowed.get(str(kind).lower(), "badge-neutral")


def dir_cls(d: str) -> str:
    return "up" if d == "up" else ("down" if d == "down" else "muted")


def pct_pos(val, lo, hi) -> float:
    try:
        v, a, b = float(val), float(lo), float(hi)
        if b <= a:
            return 50.0
        return max(2.0, min(98.0, (v - a) / (b - a) * 100.0))
    except (TypeError, ValueError):
        return 50.0


def render_hero_and_tape(d: dict) -> str:
    prob = max(0, min(100, float(d.get("fed_hike_prob", 50) or 0)))
    ang = math.radians(180.0 - (prob / 100.0) * 180.0)
    ax, ay = 60.0 + 46.0 * math.cos(ang), 60.0 - 46.0 * math.sin(ang)
    arc = (
        f'<path d="M 14 60 A 46 46 0 0 1 {ax:.1f} {ay:.1f}" fill="none" '
        'stroke="var(--color-primary)" stroke-width="11" stroke-linecap="butt" />'
        if prob > 0.5 else ""
    )
    pts = "".join(
        f'<div class="lead-point"><span class="badge {badge_cls(p.get("badge_type",""))}">{esc(p.get("badge",""))}</span>'
        f'<span>{esc(p.get("text",""))}</span></div>'
        for p in d.get("lead_points", [])[:3]
    )
    tape_html = "".join(
        f'<div class="tape-cell"><div class="tape-label"><span>{esc(t.get("label"))}</span><span>{esc(t.get("sub"))}</span></div>'
        f'<div class="tape-val">{esc(t.get("val"))}</div>'
        f'<div class="tape-delta {dir_cls(t.get("dir"))}">{esc(t.get("delta"))}</div></div>'
        for t in d.get("tape", [])[:6]
    )
    return f"""    <section class="sheet" data-searchable>
      <div class="lead-grid">
        <div>
          <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
            <span class="badge badge-primary">头版核心研判</span>
            <span class="badge badge-neutral num">{esc(d.get("a50_note",""))}</span>
            <span class="card-meta">第 {esc(d.get("date",""))} 期 · 跨市场晨会纪要</span>
          </div>
          <h2 class="lead-headline">{esc(d.get("headline",""))}</h2>
          <div class="lead-points">{pts}</div>
        </div>
        <div class="gauge-panel">
          <div>
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:4px;">
              <span class="card-title">{esc(d.get("fed_label","美联储下次会议利率预期"))}</span>
              <span class="card-meta">CME FedWatch</span>
            </div>
            <div class="gauge-row">
              <svg width="118" height="70" viewBox="0 0 120 72" aria-label="利率预期概率{prob:.0f}%">
                <path d="M 14 60 A 46 46 0 0 1 106 60" fill="none" stroke="var(--color-border)" stroke-width="11" stroke-linecap="butt" />
                {arc}
                <text x="60" y="54" text-anchor="middle" fill="var(--color-foreground)" font-size="22" font-weight="700" font-family="var(--font-mono)">{prob:.0f}%</text>
                <text x="60" y="68" text-anchor="middle" fill="var(--color-muted-foreground)" font-size="9.5">{esc(d.get("fed_prob_sub","预期概率"))}</text>
              </svg>
              <div style="font-size:12px;color:var(--color-secondary-ink);line-height:1.5;">
                <div>当前联邦基金利率区间：<strong class="num">{esc(d.get("fed_rate_range",""))}</strong></div>
                <div class="muted" style="font-size:11px;margin-top:3px;">{esc(d.get("fed_note",""))}</div>
              </div>
            </div>
          </div>
          <div style="border-top:1px solid var(--color-border);padding-top:10px;">
            <div style="display:flex;justify-content:space-between;font-size:11.5px;">
              <span style="font-weight:600;">中美 10Y 国债利差</span>
              <span class="mono num" style="font-weight:700;color:var(--color-primary);">{esc(d.get("spread_bp",""))}</span>
            </div>
            <div class="spread-track"><div class="spread-us" style="width:84%;"></div><div class="spread-cn" style="width:26%;"></div></div>
            <div style="display:flex;justify-content:space-between;font-size:11px;color:var(--color-muted-foreground);" class="num">
              <span>中国 10Y：<strong style="color:var(--color-warn);">{esc(d.get("cn10y",""))}</strong>（{esc(d.get("cn10y_range",""))}）</span>
              <span>美国 10Y：<strong style="color:var(--color-primary);">{esc(d.get("us10y",""))}</strong></span>
            </div>
          </div>
        </div>
      </div>
    </section>
    <section class="tape-grid num" data-searchable>{tape_html}</section>"""


def render_us_cn(d: dict) -> str:
    us_rows = "".join(
        f'<tr><td><strong>{esc(r.get("name"))}</strong> <span class="mono muted" style="font-size:11px;">{esc(r.get("sym"))}</span></td>'
        f'<td class="tr-right"><strong>{esc(r.get("close"))}</strong></td>'
        f'<td class="tr-right {dir_cls(r.get("dir"))}">{esc(r.get("chg_pts"))}</td>'
        f'<td class="tr-right"><span class="badge {badge_cls(r.get("dir"))}">{esc(r.get("chg_pct"))}</span></td></tr>'
        for r in d.get("us_indices", [])
    )
    us_bullets = "".join(
        f'<li><strong style="color:var(--color-foreground);">{esc(b.get("lead"))}</strong>{esc(b.get("text"))}</li>'
        for b in d.get("us_bullets", [])
    )
    cn_rows = "".join(
        f'<tr><td><strong>{esc(r.get("name"))}</strong></td>'
        f'<td class="tr-right"><strong>{esc(r.get("close"))}</strong></td>'
        f'<td class="tr-right"><span class="badge {badge_cls(r.get("dir"))}">{esc(r.get("chg_pct"))}</span></td></tr>'
        for r in d.get("cn_indices", [])
    )
    cn_liq = "".join(
        f'<div style="border:1px solid var(--color-border);padding:9px 6px;border-radius:2px;">'
        f'<div class="card-meta">{esc(x.get("label"))}</div><div style="font-size:16px;font-weight:700;margin-top:2px;">{esc(x.get("val"))}</div>'
        f'<div class="{dir_cls(x.get("dir"))}" style="font-size:11px;">{esc(x.get("sub"))}</div></div>'
        for x in d.get("cn_liquidity", [])[:3]
    )
    policies = "".join(
        f'<details class="policy-item"{" open" if i < 3 else ""}>'
        f'<summary><span>{esc(p.get("title"))}</span><span class="badge {badge_cls(p.get("badge_type",""))}">{esc(p.get("badge",""))}</span></summary>'
        f'<div class="policy-body">{esc(p.get("body"))}'
        f'<div class="tag-row">{"".join(f"<span class=\"badge badge-neutral\">{esc(t)}</span>" for t in p.get("tags", []))}</div></div></details>'
        for i, p in enumerate(d.get("cn_policies", []))
    )
    return f"""    <section id="sec-us" data-section="us" class="brief-section">
      <div class="section-head"><h2 class="section-title">{esc(d.get("us_title","一、美国市场"))}</h2><span class="section-sub num">时间基准：{esc(d.get("us_benchmark",""))}</span></div>
      <div class="grid grid-12">
        <div class="col-5" style="display:flex;flex-direction:column;gap:16px;">
          <div class="sheet sheet-tight" data-searchable>
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;"><h3 class="card-title">隔夜美股三大指数收盘</h3><span class="badge {badge_cls(d.get("us_badge_type","down"))}">{esc(d.get("us_badge",""))}</span></div>
            <table class="ledger num"><thead><tr><th>指数名称</th><th class="tr-right">收盘点位</th><th class="tr-right">涨跌额</th><th class="tr-right">涨跌幅</th></tr></thead><tbody>{us_rows}</tbody></table>
          </div>
          <div class="sheet sheet-tight" data-searchable><h3 class="card-title" style="margin-bottom:10px;">美债收益率、美联储与隔夜扰动</h3><ul style="display:flex;flex-direction:column;gap:9px;font-size:12.5px;color:var(--color-secondary-ink);line-height:1.58;">{us_bullets}</ul></div>
        </div>
        <div class="col-7 sheet sheet-tight" data-searchable>
          <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:8px;margin-bottom:10px;">
            <div><h3 class="card-title">核心 AI 与科技权重股收盘对比</h3><span class="card-meta">点击任意条目查看催化逻辑 · {esc(d.get("us_tech_note_extra",""))}</span></div>
            <div class="pill-group no-print" id="usSortBtns"><button data-sort="chg" class="pill-btn active">按跌幅排序</button><button data-sort="price" class="pill-btn">按股价排序</button></div>
          </div>
          <div id="usTechChart"></div>
          <div id="usTechNote" class="bar-note">点击上方任意股票行查看今日核心催化与异动点评。</div>
        </div>
      </div>
    </section>
    <section id="sec-cn" data-section="cn" class="brief-section">
      <div class="section-head"><h2 class="section-title">{esc(d.get("cn_title","二、国内市场"))}</h2><span class="section-sub num">时间基准：{esc(d.get("cn_benchmark",""))}</span></div>
      <div class="grid grid-12">
        <div class="col-5" style="display:flex;flex-direction:column;gap:16px;">
          <div class="sheet sheet-tight" data-searchable>
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;"><h3 class="card-title">A股三大指数与盘面宽度</h3><span class="badge {badge_cls(d.get("cn_advancers_type","up"))} num">{esc(d.get("cn_advancers",""))}</span></div>
            <table class="ledger num"><thead><tr><th>指数</th><th class="tr-right">最新收盘</th><th class="tr-right">涨跌幅</th></tr></thead><tbody>{cn_rows}<tr><td class="muted">两市成交额</td><td colspan="2" class="tr-right"><strong>{esc(d.get("cn_volume",""))}</strong> <span class="muted">{esc(d.get("cn_volume_note",""))}</span></td></tr></tbody></table>
            <div class="grid grid-2" style="margin-top:10px;gap:8px;font-size:11.5px;">
              <div style="padding:8px 10px;background:var(--color-up-soft);border-radius:2px;"><div class="up" style="font-weight:700;">领涨主线</div><div style="margin-top:2px;color:var(--color-secondary-ink);">{esc(d.get("cn_up_sectors",""))}</div></div>
              <div style="padding:8px 10px;background:var(--color-down-soft);border-radius:2px;"><div class="down" style="font-weight:700;">领跌板块</div><div style="margin-top:2px;color:var(--color-secondary-ink);">{esc(d.get("cn_down_sectors",""))}</div></div>
            </div>
          </div>
          <div class="sheet sheet-tight" data-searchable><h3 class="card-title" style="margin-bottom:10px;">汇率、国债与央行流动性</h3><div class="grid grid-3 num" style="gap:8px;text-align:center;">{cn_liq}</div></div>
        </div>
        <div class="col-7 sheet sheet-tight" data-searchable>
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:10px;"><div><h3 class="card-title">盘前重磅政策与行业催化</h3><span class="card-meta">点击标题可展开/收起细则及板块映射</span></div><button id="togglePoliciesBtn" type="button" class="btn no-print">全部折叠</button></div>
          {policies}
        </div>
      </div>
    </section>"""


def render_hk_and_ai(d: dict) -> str:
    hk_sum = "".join(
        f'<div class="sheet sheet-tight" data-searchable><div class="card-meta">{esc(s.get("label"))}</div>'
        f'<div style="margin-top:4px;display:flex;align-items:baseline;gap:8px;"><span style="font-size:20px;font-weight:700;">{esc(s.get("val"))}</span>'
        f'<span class="badge {badge_cls(s.get("badge_type",""))}">{esc(s.get("badge",""))}</span></div></div>'
        for s in d.get("hk_summary", [])[:3]
    )
    hk_cards, hk_rows = [], []
    for c in d.get("hk_companies", []):
        lo, hi = c.get("scale_min", 0), c.get("scale_max", 100)
        cur_p = pct_pos(c.get("cur_val"), lo, hi)
        tl = pct_pos(c.get("target_low"), lo, hi)
        th = pct_pos(c.get("target_high"), lo, hi)
        bw = max(4.0, th - tl)
        hk_cards.append(f"""<article class="sheet sheet-tight hk-card" data-hk-card="{esc(c.get("id"))}" data-searchable>
          <div style="display:flex;justify-content:space-between;align-items:flex-start;border-bottom:1px solid var(--color-border);padding-bottom:9px;">
            <div><h3 style="font-size:15px;font-weight:700;">{esc(c.get("name"))} <span class="mono muted" style="font-size:11.5px;font-weight:500;">{esc(c.get("code"))}</span></h3><div class="card-meta">{esc(c.get("meta"))}</div></div>
            <div style="text-align:right;" class="num"><div style="font-size:18px;font-weight:700;">{esc(c.get("price_display"))} <span style="font-size:11px;font-weight:500;">{esc(c.get("unit","HKD"))}</span></div><span class="badge {badge_cls(c.get("dir"))}">{esc(c.get("delta_display"))}</span></div>
          </div>
          <div style="margin-top:10px;font-size:12.5px;color:var(--color-secondary-ink);display:flex;flex-direction:column;gap:6px;">
            <div><strong style="color:var(--color-foreground);">最新财报：</strong>{esc(c.get("earnings"))}</div>
            <div><strong style="color:var(--color-foreground);">最新公告/催化：</strong>{esc(c.get("news"))}</div>
            <div><strong style="color:var(--color-primary);">机构观点：</strong>{esc(c.get("analyst"))}</div>
          </div>
          <div class="range-wrap num">
            <div class="range-labels"><span>现价 {esc(c.get("price_display"))}</span><span>目标价 {esc(c.get("target_label"))} <strong class="up">({esc(c.get("upside_label"))})</strong></span></div>
            <div class="range-track"><div class="range-band" style="left:{tl:.1f}%;width:{bw:.1f}%;"></div><div class="range-dot navy" style="left:{cur_p:.1f}%;"></div></div>
            <div class="range-labels"><span>{esc(lo)}</span><span>标尺参考（HKD）</span><span>{esc(hi)}</span></div>
          </div>
        </article>""")
        hk_rows.append(
            f'<tr><td><strong>{esc(c.get("name"))}</strong><br/><span class="mono muted">{esc(c.get("code"))}</span></td>'
            f'<td class="tr-right">{esc(c.get("price_display"))}</td><td class="tr-right {dir_cls(c.get("dir"))}">{esc(c.get("delta_display"))}</td>'
            f'<td>{esc(c.get("tbl_rev"))}</td><td>{esc(c.get("tbl_profit"))}</td><td>{esc(c.get("tbl_catalyst"))}</td><td>{esc(c.get("tbl_target"))}</td></tr>'
        )
    ai_kpis = "".join(
        f'<div class="sheet sheet-tight" data-searchable><div class="card-meta">{esc(m.get("label"))}</div>'
        f'<div style="font-size:20px;font-weight:700;margin-top:4px;{"color:var(--color-primary);" if m.get("tone")=="primary" else ("color:var(--color-warn);" if m.get("tone")=="warn" else "")}">{esc(m.get("val"))}</div>'
        f'<div class="muted" style="font-size:11px;margin-top:2px;">{esc(m.get("sub"))}</div></div>'
        for m in d.get("ai_metrics", [])[:4]
    )
    def ai_rows_html(items):
        return "".join(
            f'<tr><td><span class="badge {badge_cls(r.get("tag_type",""))}">{esc(r.get("tag"))}</span></td>'
            f'<td style="line-height:1.6;"><strong>{esc(r.get("title"))}：</strong>{esc(r.get("body"))}</td></tr>'
            for r in items
        )
    return f"""    <section id="sec-hk" data-section="hk" class="brief-section">
      <div class="section-head"><h2 class="section-title">{esc(d.get("hk_title","三、港股科技板块"))}</h2><span class="section-sub num">时间基准：{esc(d.get("hk_benchmark",""))}</span></div>
      <div class="grid grid-3 num" style="margin-bottom:14px;">{hk_sum}</div>
      <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:8px;margin-bottom:12px;" class="no-print">
        <div class="pill-group" id="hkFilterBtns"><span class="card-meta" style="margin-right:2px;">标的筛选：</span><button data-hk="all" class="pill-btn active">全部 4 家</button><button data-hk="00700" class="pill-btn">腾讯 00700</button><button data-hk="03690" class="pill-btn">美团 03690</button><button data-hk="09868" class="pill-btn">小鹏 09868</button><button data-hk="09988" class="pill-btn">阿里 09988</button></div>
        <button id="hkViewToggle" type="button" class="btn">切换：横向对比表格</button>
      </div>
      <div id="hkCardsView" class="grid grid-2">{"".join(hk_cards)}</div>
      <div id="hkTableView" class="sheet sheet-tight hidden" style="overflow-x:auto;" data-searchable><table class="ledger num"><thead><tr><th>公司 / 代码</th><th class="tr-right">收盘</th><th class="tr-right">日涨跌</th><th>最新营收</th><th>核心利润 / 指引</th><th>最新催化</th><th>机构目标价</th></tr></thead><tbody>{"".join(hk_rows)}</tbody></table></div>
    </section>
    <section id="sec-ai" data-section="ai" class="brief-section">
      <div class="section-head"><h2 class="section-title">{esc(d.get("ai_title","四、AI 产业与前沿动态"))}</h2><span class="section-sub num">时间基准：{esc(d.get("benchmark",""))} · 国内外双轨追踪</span></div>
      <div class="grid grid-4 num" style="margin-bottom:14px;">{ai_kpis}</div>
      <div style="display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin-bottom:12px;" class="no-print"><div class="pill-group" id="aiRegionBtns"><span class="card-meta" style="margin-right:2px;">追踪范围：</span><button data-ai="all" class="pill-btn active">全部动态</button><button data-ai="cn" class="pill-btn">国内 AI 生态</button><button data-ai="intl" class="pill-btn">海外 AI 前沿</button></div></div>
      <div id="aiGrid" class="grid grid-2">
        <div class="sheet sheet-tight" data-ai-col="cn" data-searchable><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;"><h3 class="card-title">国内 AI 核心动态 · 政策、算力与具身智能</h3><span class="badge badge-up">{esc(d.get("ai_cn_badge","自主可控"))}</span></div><table class="ledger"><thead><tr><th style="width:86px;">主题</th><th>核心进展与产业链含义</th></tr></thead><tbody>{ai_rows_html(d.get("ai_cn",[]))}</tbody></table></div>
        <div class="sheet sheet-tight" data-ai-col="intl" data-searchable><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;"><h3 class="card-title">海外 AI 前沿动态 · 监管、安全与商业检验</h3><span class="badge badge-warn">{esc(d.get("ai_intl_badge","前沿追踪"))}</span></div><table class="ledger"><thead><tr><th style="width:86px;">主题</th><th>核心进展与产业链含义</th></tr></thead><tbody>{ai_rows_html(d.get("ai_intl",[]))}</tbody></table></div>
      </div>
    </section>"""


def render_global_and_watch(d: dict) -> str:
    g_rows = "".join(
        f'<tr><td><span class="badge {badge_cls(r.get("tag_type",""))}">{esc(r.get("tag"))}</span></td>'
        f'<td style="line-height:1.6;"><strong>{esc(r.get("title"))}：</strong>{esc(r.get("body"))}</td></tr>'
        for r in d.get("global_rows", [])
    )
    comm_blocks = []
    for i, c in enumerate(d.get("commodities", [])[:2]):
        lo, hi = c.get("scale_min", 0), c.get("scale_max", 100)
        cur_p = pct_pos(c.get("cur_val"), lo, hi)
        pl = pct_pos(c.get("peak_low"), lo, hi)
        ph = pct_pos(c.get("peak_high"), lo, hi)
        bw = max(3.0, ph - pl)
        border = "padding-bottom:12px;border-bottom:1px solid var(--color-border);" if i == 0 else "padding-top:12px;"
        comm_blocks.append(f"""<div style="{border}">
          <div style="display:flex;justify-content:space-between;align-items:baseline;" class="num"><strong style="font-size:13px;">{esc(c.get("name"))}</strong><span><strong style="font-size:15px;">{esc(c.get("price_display"))}</strong> <span class="{dir_cls(c.get("dir"))}" style="font-size:11.5px;font-weight:600;">{esc(c.get("delta_display"))}</span></span></div>
          <div class="range-track"><div class="range-band" style="left:{pl:.1f}%;width:{bw:.1f}%;"></div><div class="range-dot" style="left:{cur_p:.1f}%;"></div></div>
          <div class="range-labels num"><span>{esc(lo)}</span><span>{esc(c.get("peak_label"))}</span><span>{esc(hi)}</span></div>
          <p class="card-meta" style="margin-top:5px;line-height:1.5;">{esc(c.get("note"))}</p>
        </div>""")
    tl_html = "".join(
        f'<div class="timeline-item" data-start="{esc(t.get("start_hour",0))}" data-end="{esc(t.get("end_hour",24))}">'
        f'<div class="mono num" style="font-weight:700;font-size:12.5px;{"color:var(--color-up);" if t.get("highlight") else ""}">{esc(t.get("time_label"))}</div>'
        f'<span class="badge status-upcoming tl-status">待开启</span>'
        f'<div style="font-size:12.5px;color:var(--color-secondary-ink);"><strong style="color:var(--color-foreground);">{esc(t.get("title"))}：</strong>{esc(t.get("detail"))}</div></div>'
        for t in d.get("watch_timeline", [])
    )
    risks_html = "".join(
        f'<label class="risk-item"><input type="checkbox" /><span><strong>{esc(r.get("title"))}：</strong>{esc(r.get("detail"))}</span></label>'
        for r in d.get("risks", [])
    )
    return f"""    <section id="sec-global" data-section="global" class="brief-section">
      <div class="section-head"><h2 class="section-title">{esc(d.get("global_title","五、全球重大政治与经济事件"))}</h2><span class="section-sub num">时间基准：{esc(d.get("benchmark",""))}</span></div>
      <div class="grid grid-12">
        <div class="col-7 sheet sheet-tight" data-searchable><table class="ledger"><thead><tr><th style="width:94px;">宏观维度</th><th>核心事件与跨资产传导机制</th></tr></thead><tbody>{g_rows}</tbody></table></div>
        <div class="col-5 sheet sheet-tight" data-searchable><h3 class="card-title" style="margin-bottom:8px;">大宗商品关键点位与位置标尺</h3>{"".join(comm_blocks)}</div>
      </div>
    </section>
    <section id="sec-watch" data-section="watch" class="brief-section">
      <div class="section-head"><h2 class="section-title">六、今日核心盯盘日程与风险提示（{esc(d.get("date",""))} {esc(d.get("weekday",""))}）</h2><span class="section-sub num" id="bjClockLabel">均已换算为北京时间（CST / UTC+8）</span></div>
      <div class="grid grid-12">
        <div class="col-7 sheet sheet-tight" data-searchable><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;"><h3 class="card-title">今日关键时间节点（按北京时间动态状态）</h3><span class="card-meta">依据本机/UTC+8 当前时刻标注</span></div><div id="timelineList">{tl_html}</div></div>
        <div class="col-5 sheet sheet-tight" data-searchable><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;"><h3 class="card-title warn-text">今日风险核查清单</h3><span class="card-meta">可勾选标记已复核</span></div><div id="riskList">{risks_html}</div></div>
      </div>
    </section>"""
