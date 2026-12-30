"""Prompt template and JSON schema specification for daily financial briefings."""

SYSTEM_PROMPT = (
    "你是资深投行宏观与科技研究总监。请严格基于用户提供的【实时行情快照】与【最新 RSS 新闻标题】整理并撰写当日《每日全球财经早报》JSON。"
    "行情价格、涨跌幅、日期必须忠实于提供的实时快照，绝对禁止篡改或编造具体报价。"
    "对于新闻背景、政策解读、财报要点及 AI 行业动态，请以专业简体中文凝练总结，并标注对应数据基准日期。"
    "最终只输出一个合法 JSON 对象，不要包含 Markdown 代码块或任何多余说明文字。"
)


def build_user_prompt(date_str: str, weekday_str: str, live_context: str = "", edition: str = "morning") -> str:
    is_eve = edition == "evening"
    ed_name = "晚报" if is_eve else "早报"
    cutoff = "18:00" if is_eve else "09:00"
    focus_note = (
        "本期为【18:00 财经晚报】，请重点突出：今日 A 股 15:00 收盘复盘、今日港股 16:00 收盘与四大龙头实盘表现、"
        "欧洲盘与美股盘前风向、日内国内外 AI 动态、大宗商品日内变化，以及今晚 20:30–次日 05:00 欧美盘核心盯盘日程与风险。"
        if is_eve else
        "本期为【09:00 财经早报】，请重点突出：隔夜美股三大指数与核心 AI 股收盘、美债与美联储动态、"
        "A股与港股最新收盘及盘前重磅政策催化、国内外 AI 产业动态，以及今日全天盯盘日程与风险。"
    )
    ctx_block = f"\n\n【今日实时采集数据（请严格据此填写行情与要闻）】\n{live_context}\n" if live_context else ""
    return f"""请整理截至北京时间 {date_str}（{weekday_str}）{cutoff} 的全球财经与 AI 产业{ed_name}。
{focus_note}
严格按以下 JSON 结构输出（简体中文，数值与下方实时行情保持一致）：{ctx_block}

{{
  "date": "{date_str}",
  "edition": "{edition}",
  "weekday": "{weekday_str}",
  "benchmark": "截至北京时间 {date_str} {cutoff}",
  "issue_note": "例如：跨年周交易日 / 常规交易日 / 周末盘点",
  "headline": "25-35字投行晨报风格主标题",
  "a50_note": "例如：富时A50期指夜盘 -0.1%（或最新期指状态）",
  "lead_points": [
    {{"badge": "海外承压", "badge_type": "down", "text": "一句核心摘要，含关键数据"}},
    {{"badge": "国内托底", "badge_type": "up", "text": "一句核心摘要"}},
    {{"badge": "跨年风控", "badge_type": "warn", "text": "一句核心摘要"}}
  ],
  "fed_hike_prob": 50,
  "fed_label": "美联储下次会议利率预期（如再加息/维持/降息概率）",
  "fed_prob_sub": "如 +25bp 预期概率 或 维持不变概率",
  "fed_rate_range": "如 4.00%–4.25%",
  "fed_note": "一句话说明最新美联储动态",
  "us10y": "5.06%",
  "cn10y": "1.54%",
  "cn10y_range": "1.52%–1.54%",
  "spread_bp": "约 -352 bp",
  "tape": [
    {{"label": "标普 500", "sub": "MM-DD", "val": "7,393.40", "delta": "-0.34%", "dir": "down"}},
    {{"label": "纳斯达克", "sub": "MM-DD", "val": "24,936.33", "delta": "-0.61%", "dir": "down"}},
    {{"label": "上证指数", "sub": "MM-DD", "val": "3,562.50", "delta": "+0.25%", "dir": "up"}},
    {{"label": "恒生科技", "sub": "MM-DD", "val": "3,512.56", "delta": "+0.48%", "dir": "up"}},
    {{"label": "美元指数", "sub": "CNH 6.67", "val": "106.81", "delta": "+0.38%", "dir": "up"}},
    {{"label": "现货黄金", "sub": "布油 $89.4", "val": "$3,542", "delta": "-1.4%", "dir": "down"}}
  ],
  "us_title": "一、美国市场 · 简短副标题",
  "us_benchmark": "美东最近交易日收盘（北京时间 MM-DD 05:00）",
  "us_badge": "如 连跌两日 / 震荡收涨",
  "us_badge_type": "down",
  "us_indices": [
    {{"name": "道琼斯工业", "sym": "DJI", "close": "50,455.94", "chg_pts": "-25.98", "chg_pct": "-0.05%", "dir": "down"}},
    {{"name": "标普 500", "sym": "SPX", "close": "7,393.40", "chg_pts": "-25.57", "chg_pct": "-0.34%", "dir": "down"}},
    {{"name": "纳斯达克综合", "sym": "IXIC", "close": "24,936.33", "chg_pts": "-154.30", "chg_pct": "-0.61%", "dir": "down"}}
  ],
  "us_bullets": [
    {{"lead": "长端美债：", "text": "..."}},
    {{"lead": "美联储政策：", "text": "..."}},
    {{"lead": "板块与扰动：", "text": "..."}}
  ],
  "us_tech_note_extra": "如 博通 AVGO 收报 $398.91",
  "us_tech_stocks": [
    {{"sym": "NVDA", "name": "英伟达", "price": 140.11, "chg": -1.23, "note": "最新催化说明"}},
    {{"sym": "MSFT", "name": "微软", "price": 461.84, "chg": -0.41, "note": "..."}},
    {{"sym": "AAPL", "name": "苹果", "price": 343.40, "chg": -0.10, "note": "..."}},
    {{"sym": "GOOGL", "name": "Alphabet", "price": 285.11, "chg": -1.59, "note": "..."}},
    {{"sym": "META", "name": "Meta", "price": 722.07, "chg": -0.97, "note": "..."}},
    {{"sym": "TSLA", "name": "特斯拉", "price": 384.24, "chg": -0.41, "note": "..."}},
    {{"sym": "MU", "name": "美光科技", "price": 712.35, "chg": -4.54, "note": "..."}}
  ],
  "cn_title": "二、国内市场 · 简短副标题",
  "cn_benchmark": "最近交易日收盘 / {date_str[5:]} 09:00 盘前要闻",
  "cn_advancers": "超 3,400 股上涨",
  "cn_advancers_type": "up",
  "cn_indices": [
    {{"name": "上证指数", "close": "3,562.50", "chg_pct": "+0.25%", "dir": "up"}},
    {{"name": "深证成指", "close": "10,317.81", "chg_pct": "+0.42%", "dir": "up"}},
    {{"name": "创业板指", "close": "2,199.48", "chg_pct": "+0.23%", "dir": "up"}}
  ],
  "cn_volume": "约 1.17 万亿元",
  "cn_volume_note": "（放量 +305亿）",
  "cn_up_sectors": "计算机 · 通信 · 汽车",
  "cn_down_sectors": "电池 · 煤炭",
  "cn_liquidity": [
    {{"label": "CNY 中间价", "val": "6.7002", "sub": "+15点", "dir": "up"}},
    {{"label": "中国 10Y 国债", "val": "1.54%", "sub": "1.52%–1.54%", "dir": "neutral"}},
    {{"label": "央行逆回购", "val": "1,030亿", "sub": "利率 1.25%", "dir": "neutral"}}
  ],
  "cn_policies": [
    {{"title": "1. 政策标题", "badge": "重大利好", "badge_type": "up", "body": "要点详情", "tags": ["板块A", "板块B"]}}
  ],
  "hk_title": "三、港股科技板块 · 简短副标题",
  "hk_benchmark": "港股最近交易日收盘 · 财报采用最新季报",
  "hk_summary": [
    {{"label": "恒生指数 (HSI)", "val": "22,496.09", "badge": "+0.50%", "badge_type": "up"}},
    {{"label": "恒生科技指数 (HSTECH)", "val": "3,512.56", "badge": "+0.48%", "badge_type": "up"}},
    {{"label": "南向资金净流向", "val": "-24.21 亿港元", "badge": "净卖出", "badge_type": "neutral"}}
  ],
  "hk_companies": [
    {{"code": "00700.HK", "id": "00700", "name": "腾讯控股", "meta": "资金/盘面备注", "price_display": "348.20", "unit": "HKD", "delta_display": "-1.02%", "dir": "down", "earnings": "最新季报核心数据", "news": "最新公告与AI动态", "analyst": "机构评级与目标价", "scale_min": 300, "scale_max": 560, "cur_val": 348.2, "target_low": 450, "target_high": 520, "target_label": "450–520 HKD", "upside_label": "+29%~+49%", "tbl_rev": "营收及增速", "tbl_profit": "核心利润", "tbl_catalyst": "最新催化", "tbl_target": "450–520 HKD"}},
    {{"code": "03690.HK", "id": "03690", "name": "美团-W", "meta": "...", "price_display": "68.80", "unit": "HKD", "delta_display": "-1.43%", "dir": "down", "earnings": "...", "news": "...", "analyst": "...", "scale_min": 50, "scale_max": 155, "cur_val": 68.8, "target_low": 105, "target_high": 138, "target_label": "105–138 HKD", "upside_label": "+53%~+101%", "tbl_rev": "...", "tbl_profit": "...", "tbl_catalyst": "...", "tbl_target": "..."}},
    {{"code": "09868.HK", "id": "09868", "name": "小鹏汽车-W", "meta": "...", "price_display": "36.06", "unit": "HKD", "delta_display": "逆势活跃", "dir": "up", "earnings": "...", "news": "...", "analyst": "...", "scale_min": 25, "scale_max": 90, "cur_val": 36.06, "target_low": 50, "target_high": 80, "target_label": "50–80+ HKD", "upside_label": "+39%~+122%", "tbl_rev": "...", "tbl_profit": "...", "tbl_catalyst": "...", "tbl_target": "..."}},
    {{"code": "09988.HK", "id": "09988", "name": "阿里巴巴-W", "meta": "...", "price_display": "80.90", "unit": "HKD", "delta_display": "-0.37%", "dir": "down", "earnings": "...", "news": "...", "analyst": "...", "scale_min": 60, "scale_max": 210, "cur_val": 80.9, "target_low": 186, "target_high": 192, "target_label": "花旗 189.00 HKD", "upside_label": "+134%", "tbl_rev": "...", "tbl_profit": "...", "tbl_catalyst": "...", "tbl_target": "..."}}
  ],
  "ai_title": "四、AI 产业与前沿动态 · 简短副标题",
  "ai_metrics": [
    {{"label": "指标名1", "val": "数值1", "sub": "备注1", "tone": "default"}},
    {{"label": "指标名2", "val": "数值2", "sub": "备注2", "tone": "default"}},
    {{"label": "指标名3", "val": "数值3", "sub": "备注3", "tone": "warn"}},
    {{"label": "指标名4", "val": "数值4", "sub": "备注4", "tone": "primary"}}
  ],
  "ai_cn_badge": "自主可控提速",
  "ai_cn": [{{"tag": "工信部政策", "tag_type": "primary", "title": "标题", "body": "详情"}}],
  "ai_intl_badge": "前沿与监管",
  "ai_intl": [{{"tag": "美国监管", "tag_type": "down", "title": "标题", "body": "详情"}}],
  "global_title": "五、全球重大政治与经济事件 · 简短副标题",
  "global_rows": [
    {{"tag": "地缘局势", "tag_type": "warn", "title": "标题", "body": "详情"}},
    {{"tag": "贸易与关税", "tag_type": "primary", "title": "标题", "body": "详情"}},
    {{"tag": "主要央行", "tag_type": "neutral", "title": "标题", "body": "详情"}}
  ],
  "commodities": [
    {{"name": "布伦特原油 (Brent)", "price_display": "$89.37", "delta_display": "-0.87%", "dir": "down", "scale_min": 55, "scale_max": 145, "cur_val": 89.37, "peak_low": 126, "peak_high": 138, "peak_label": "年内峰值 $126–138", "note": "WTI 及供需点评"}},
    {{"name": "现货黄金 (Spot Gold)", "price_display": "~$3,542", "delta_display": "-1.4%", "dir": "down", "scale_min": 3000, "scale_max": 5800, "cur_val": 3542, "peak_low": 5595, "peak_high": 5650, "peak_label": "历史高点 ~$5,600", "note": "COMEX 与央行购金点评"}}
  ],
  "watch_timeline": [
    {{"time_label": "09:30 今日", "start_hour": 9.5, "end_hour": 15, "highlight": false, "title": "A股开盘", "detail": "核心关注事件"}}
  ],
  "risks": [{{"title": "1. 风险标题", "detail": "简要说明"}}],
  "email_highlights": ["美国市场摘要", "国内市场摘要", "港股科技摘要", "AI产业动态摘要", "全球宏观摘要", "今日盯盘重点"]
}}

要求：cn_policies 给 4–5 条；ai_cn 和 ai_intl 各给 4 条（涵盖 DeepSeek/豆包/千问/混元/昇腾/具身智能 及 OpenAI/Anthropic/Google/Meta/xAI/Nvidia）；watch_timeline 给 4–5 条（北京时间，若次日凌晨用 start_hour=27）；risks 给 4 条；email_highlights 给 6 条。"""
