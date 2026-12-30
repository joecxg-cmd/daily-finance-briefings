"""Pure-Python deterministic fallback briefing builder from live quotes and RSS."""


def _fmt(q: dict, decimals: int = 2, prefix: str = "") -> str:
    if not q:
        return "—"
    return f"{prefix}{q['price']:,.{decimals}f}"


def _pct(q: dict) -> str:
    if not q:
        return "0.00%"
    return f"{'+' if q['chg_pct'] >= 0 else ''}{q['chg_pct']:.2f}%"


def _pts(q: dict, decimals: int = 2) -> str:
    if not q:
        return "0.00"
    return f"{'+' if q['chg_pts'] >= 0 else ''}{q['chg_pts']:,.{decimals}f}"


def _dir(q: dict) -> str:
    if not q:
        return "neutral"
    return "up" if q["chg_pct"] >= 0 else "down"


def _titles(news: dict, *cats, limit: int = 4) -> list[dict]:
    out = []
    for c in cats:
        for it in news.get(c, []):
            out.append({"title": it["title"], "pub": it.get("pub", "")})
            if len(out) >= limit:
                return out
    return out


def build_fallback_json(date_str: str, weekday_str: str, bundle: dict, edition: str = "morning") -> dict:
    is_eve = edition == "evening"
    ed_label = "晚报" if is_eve else "早报"
    ed_time = "18:00" if is_eve else "09:00"
    q = bundle.get("quotes", {})
    n = bundle.get("news", {})
    spx, dji, ixic, tnx = q.get("spx"), q.get("dji"), q.get("ixic"), q.get("us10y")
    sse, szse, chinext = q.get("sse"), q.get("szse"), q.get("chinext")
    hsi, hstech = q.get("hsi"), q.get("hstech")
    dxy, cny, brent, wti, gold = q.get("dxy"), q.get("usdcny"), q.get("brent"), q.get("wti"), q.get("gold")

    us_news = _titles(n, "us_markets", "gnews_us_fed", "global_finance", limit=3)
    cn_news = _titles(n, "cn_tech_ai", "gnews_cn_ai", limit=5)
    ai_cn_news = _titles(n, "gnews_cn_ai", "cn_tech_ai", limit=4)
    ai_intl_news = _titles(n, "ai_intl", "global_finance", limit=4)

    us10y_str = f"{tnx['price']:.2f}%" if tnx else "—"
    tech_keys = [("mu", "MU", "美光科技"), ("googl", "GOOGL", "Alphabet"), ("nvda", "NVDA", "英伟达"),
                 ("meta", "META", "Meta"), ("msft", "MSFT", "微软"), ("tsla", "TSLA", "特斯拉"), ("aapl", "AAPL", "苹果")]
    us_tech = [
        {"sym": sym, "name": name, "price": round(q[k]["price"], 2), "chg": round(q[k]["chg_pct"], 2),
         "note": f"最新收盘报 ${q[k]['price']:.2f}，涨跌幅 {_pct(q[k])}（数据日期 {q[k].get('date','')}）。"}
        for k, sym, name in tech_keys if k in q
    ]

    hk_defs = [("tencent", "00700.HK", "00700", "腾讯控股"), ("meituan", "03690.HK", "03690", "美团-W"),
               ("xpeng", "09868.HK", "09868", "小鹏汽车-W"), ("baba", "09988.HK", "09988", "阿里巴巴-W")]
    hk_companies = []
    for k, code, cid, name in hk_defs:
        item = q.get(k)
        p = item["price"] if item else 0
        hk_companies.append({
            "code": code, "id": cid, "name": name, "meta": f"Yahoo 实时快照 · {item.get('date','') if item else ''}",
            "price_display": f"{p:.2f}" if item else "—", "unit": "HKD", "delta_display": _pct(item), "dir": _dir(item),
            "earnings": "请结合最新季报公告跟踪核心营收与盈利拐点。",
            "news": "今日行情数据已自动更新，重点关注科技板块与 AI 商业化催化。",
            "analyst": "参考区间基于最新收盘价 ±15%～+40% 动态标尺展示（非投资建议）。",
            "scale_min": round(p * 0.8, 1) if p else 0, "scale_max": round(p * 1.45, 1) if p else 100,
            "cur_val": round(p, 2), "target_low": round(p * 1.15, 1) if p else 20, "target_high": round(p * 1.35, 1) if p else 50,
            "target_label": "机构参考关注区", "upside_label": "+15%~+35%",
            "tbl_rev": "详见季报", "tbl_profit": "详见季报", "tbl_catalyst": "AI与主业修复", "tbl_target": "动态关注区",
        })

    return {
        "date": date_str, "edition": edition, "weekday": weekday_str,
        "benchmark": f"截至北京时间 {date_str} {ed_time}（免费实时行情快照）",
        "issue_note": f"云端免费{ed_label}自动更新版",
        "headline": f"标普 {_pct(spx)}、上证 {_pct(sse)}、恒科 {_pct(hstech)}，美债 10Y 报 {us10y_str}",
        "a50_note": f"美元指数 {_fmt(dxy)} ({_pct(dxy)})",
        "lead_points": [
            {"badge": "海外市场", "badge_type": _dir(ixic), "text": f"标普500 报 {_fmt(spx)} ({_pct(spx)})，纳指报 {_fmt(ixic)} ({_pct(ixic)})，10Y美债 {us10y_str}。"},
            {"badge": "国内与港股", "badge_type": _dir(sse), "text": f"上证报 {_fmt(sse)} ({_pct(sse)})，恒生科技报 {_fmt(hstech)} ({_pct(hstech)})，美元/人民币 {_fmt(cny, 4)}。"},
            {"badge": "大宗与AI", "badge_type": "warn", "text": f"布伦特原油 {_fmt(brent, 2, '$')} ({_pct(brent)})，黄金 {_fmt(gold, 1, '$')} ({_pct(gold)})。"},
        ],
        "fed_hike_prob": 50, "fed_label": "美联储利率政策跟踪", "fed_prob_sub": "中性关注",
        "fed_rate_range": "待核实", "fed_note": "本版为免费 RSS + 实时行情快照兜底模式，请留意官方 FOMC 纪要。",
        "us10y": us10y_str, "cn10y": "—", "cn10y_range": "中国债市关注", "spread_bp": "美债基准实时",
        "tape": [
            {"label": "标普 500", "sub": spx.get("date", "") if spx else "", "val": _fmt(spx), "delta": _pct(spx), "dir": _dir(spx)},
            {"label": "纳斯达克", "sub": ixic.get("date", "") if ixic else "", "val": _fmt(ixic), "delta": _pct(ixic), "dir": _dir(ixic)},
            {"label": "上证指数", "sub": sse.get("date", "") if sse else "", "val": _fmt(sse), "delta": _pct(sse), "dir": _dir(sse)},
            {"label": "恒生科技", "sub": hstech.get("date", "") if hstech else "", "val": _fmt(hstech), "delta": _pct(hstech), "dir": _dir(hstech)},
            {"label": "美元指数", "sub": f"CNY {_fmt(cny, 2)}", "val": _fmt(dxy), "delta": _pct(dxy), "dir": _dir(dxy)},
            {"label": "COMEX黄金", "sub": f"布油 {_fmt(brent, 1, '$')}", "val": _fmt(gold, 0, "$"), "delta": _pct(gold), "dir": _dir(gold)},
        ],
        "us_title": "一、美国市场 · 实时收盘行情与隔夜焦点", "us_benchmark": f"美股最新收盘（{spx.get('date','') if spx else ''}）",
        "us_badge": "实时更新", "us_badge_type": _dir(spx),
        "us_indices": [
            {"name": "道琼斯工业", "sym": "DJI", "close": _fmt(dji), "chg_pts": _pts(dji), "chg_pct": _pct(dji), "dir": _dir(dji)},
            {"name": "标普 500", "sym": "SPX", "close": _fmt(spx), "chg_pts": _pts(spx), "chg_pct": _pct(spx), "dir": _dir(spx)},
            {"name": "纳斯达克综合", "sym": "IXIC", "close": _fmt(ixic), "chg_pts": _pts(ixic), "chg_pct": _pct(ixic), "dir": _dir(ixic)},
        ],
        "us_bullets": [{"lead": "市场要闻：", "text": it["title"]} for it in us_news] or [{"lead": "行情：", "text": "等待下一轮新闻更新。"}],
        "us_tech_note_extra": f"博通 AVGO {_fmt(q.get('avgo'), 2, '$')}",
        "us_tech_stocks": us_tech,
        "cn_title": "二、国内市场 · A股最新收盘与盘前资讯", "cn_benchmark": f"A股最新收盘（{sse.get('date','') if sse else ''}）",
        "cn_advancers": "实时快照", "cn_advancers_type": _dir(sse),
        "cn_indices": [
            {"name": "上证指数", "close": _fmt(sse), "chg_pct": _pct(sse), "dir": _dir(sse)},
            {"name": "深证成指", "close": _fmt(szse), "chg_pct": _pct(szse), "dir": _dir(szse)},
            {"name": "创业板指", "close": _fmt(chinext), "chg_pct": _pct(chinext), "dir": _dir(chinext)},
        ],
        "cn_volume": "—", "cn_volume_note": "（以交易所盘后公告为准）", "cn_up_sectors": "关注政策与科技主线", "cn_down_sectors": "注意轮动风险",
        "cn_liquidity": [
            {"label": "USD/CNY", "val": _fmt(cny, 4), "sub": _pct(cny), "dir": _dir(cny)},
            {"label": "美元指数 DXY", "val": _fmt(dxy), "sub": _pct(dxy), "dir": _dir(dxy)},
            {"label": "10Y 美债", "val": us10y_str, "sub": _pct(tnx), "dir": _dir(tnx)},
        ],
        "cn_policies": [{"title": f"{i+1}. {it['title'][:42]}", "badge": "资讯", "badge_type": "primary", "body": it["title"], "tags": ["国内财经"]} for i, it in enumerate(cn_news)] or [{"title": "1. 暂无最新抓取资讯", "badge": "待更新", "badge_type": "neutral", "body": "将在下次运行自动刷新。", "tags": []}],
        "hk_title": "三、港股科技板块 · 最新行情与重点公司", "hk_benchmark": f"港股最新收盘（{hsi.get('date','') if hsi else ''}）",
        "hk_summary": [
            {"label": "恒生指数 (HSI)", "val": _fmt(hsi), "badge": _pct(hsi), "badge_type": _dir(hsi)},
            {"label": "恒生科技 (HSTECH)", "val": _fmt(hstech), "badge": _pct(hstech), "badge_type": _dir(hstech)},
            {"label": "腾讯控股 (00700)", "val": _fmt(q.get("tencent")), "badge": _pct(q.get("tencent")), "badge_type": _dir(q.get("tencent"))},
        ],
        "hk_companies": hk_companies,
        "ai_title": "四、AI 产业与前沿动态 · 国内外实时追踪",
        "ai_metrics": [
            {"label": "国内 AI 资讯", "val": f"{len(ai_cn_news)} 条", "sub": "来自 36Kr / Google News", "tone": "default"},
            {"label": "海外 AI 资讯", "val": f"{len(ai_intl_news)} 条", "sub": "来自 TechCrunch / Yahoo", "tone": "primary"},
            {"label": "英伟达 NVDA", "val": _fmt(q.get("nvda"), 2, "$"), "sub": _pct(q.get("nvda")), "tone": "default"},
            {"label": "Alphabet GOOGL", "val": _fmt(q.get("googl"), 2, "$"), "sub": _pct(q.get("googl")), "tone": "warn"},
        ],
        "ai_cn": [{"tag": "国内AI", "tag_type": "primary", "title": "最新动态", "body": it["title"]} for it in ai_cn_news],
        "ai_intl": [{"tag": "海外AI", "tag_type": "warn", "title": "前沿资讯", "body": it["title"]} for it in ai_intl_news],
        "global_title": "五、全球宏观与大宗商品 · 实时点位追踪",
        "global_rows": [{"tag": "全球要闻", "tag_type": "neutral", "title": "市场焦点", "body": it["title"]} for it in us_news[:3]],
        "commodities": [
            {"name": "布伦特原油 (Brent)", "price_display": _fmt(brent, 2, "$"), "delta_display": _pct(brent), "dir": _dir(brent), "scale_min": 55, "scale_max": 145, "cur_val": brent["price"] if brent else 85, "peak_low": 120, "peak_high": 135, "peak_label": "参考压力区", "note": f"WTI 原油报 {_fmt(wti, 2, '$')}（{_pct(wti)}）。"},
            {"name": "COMEX 黄金 (Gold)", "price_display": _fmt(gold, 1, "$"), "delta_display": _pct(gold), "dir": _dir(gold), "scale_min": 3000, "scale_max": 5800, "cur_val": gold["price"] if gold else 3550, "peak_low": 5500, "peak_high": 5650, "peak_label": "历史峰值参考", "note": f"美元指数报 {_fmt(dxy)}（{_pct(dxy)}）。"},
        ],
        "watch_timeline": [
            {"time_label": "09:30 今日", "start_hour": 9.5, "end_hour": 15, "highlight": False, "title": "A股与港股开盘", "detail": "关注权重股与AI主线轮动。"},
            {"time_label": "22:30 今晚", "start_hour": 22.5, "end_hour": 24, "highlight": True, "title": "美股常规交易时段", "detail": "跟踪美债收益率与大型科技股表现。"},
        ],
        "risks": [
            {"title": "1. 数据源提示", "detail": "本期内容由免费实时行情 + RSS 新闻自动汇总生成，重要数据请以交易所官方公告为准。"},
            {"title": "2. 跨市场波动风险", "detail": "关注美债收益率、美元指数与大宗商品短线脉冲。"},
        ],
        "email_highlights": [f"美股标普500 {_fmt(spx)} ({_pct(spx)})", f"A股上证 {_fmt(sse)} ({_pct(sse)})", f"恒生科技 {_fmt(hstech)} ({_pct(hstech)})"],
    }
