"""Assemble standalone HTML briefing from structured JSON data and update archive."""

import json
import pathlib
import re
from render_sections import esc, render_hero_and_tape, render_us_cn, render_hk_and_ai, render_global_and_watch

ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "scripts" / "assets"
DOCS_DIR = ROOT / "docs"


def render_html(data: dict) -> str:
    theme_css = (ASSETS_DIR / "theme.css").read_text(encoding="utf-8")
    app_js = (ASSETS_DIR / "app.js").read_text(encoding="utf-8")
    date_str = str(data.get("date", "2026-12-30"))
    edition = "evening" if str(data.get("edition", "morning")).lower() == "evening" else "morning"
    is_eve = edition == "evening"
    ed_label = "晚报" if is_eve else "早报"
    ed_time = "18:00" if is_eve else "09:00"
    brand_title = f"每日全球财经{ed_label}"
    brand_sub = (
        "Global Financial Evening Research Briefing · 18:00 Close Edition"
        if is_eve else
        "Global Financial Morning Research Briefing · Institutional Edition"
    )
    ed_badge_cls = "badge-warn" if is_eve else "badge-primary"
    parts = date_str.split("-")
    year, month, day = int(parts[0]), int(parts[1]), int(parts[2])
    us_stocks = data.get("us_tech_stocks", [])
    app_js = app_js.replace("__US_DATA_JSON__", json.dumps(us_stocks, ensure_ascii=False))
    app_js = app_js.replace("__YEAR__", str(year)).replace("__MONTH__", str(month)).replace("__DAY__", str(day))

    body_sections = "\n".join([
        render_hero_and_tape(data),
        render_us_cn(data),
        render_hk_and_ai(data),
        render_global_and_watch(data),
    ])
    benchmark = esc(data.get("benchmark", f"截至北京时间 {date_str} {ed_time}"))
    weekday = esc(data.get("weekday", ""))
    issue_note = esc(data.get("issue_note", f"每日{ed_label}自动更新版"))

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{brand_title} · {esc(date_str)} | 投行{ed_label}版</title>
  <meta name="theme-color" content="#163A70" />
  <meta name="apple-mobile-web-app-capable" content="yes" />
  <meta name="apple-mobile-web-app-title" content="财经早报" />
  <link rel="icon" href="favicon.ico?v=2" sizes="any" />
  <link rel="icon" type="image/svg+xml" href="icon.svg?v=2" />
  <link rel="icon" type="image/png" sizes="32x32" href="favicon-32.png?v=2" />
  <link rel="apple-touch-icon" sizes="180x180" href="apple-touch-icon.png?v=2" />
  <link rel="manifest" href="site.webmanifest?v=2" />
  <style>
{theme_css}
  </style>
</head>
<body>
  <header class="masthead">
    <div class="container">
      <div class="masthead-top">
        <div>
          <h1 class="brand-title">{brand_title}</h1>
          <div class="brand-sub">{brand_sub}</div>
          <div class="brand-meta num">
            <span class="badge {ed_badge_cls}">{ed_label} · {ed_time}</span>
            <span class="badge badge-primary">{esc(date_str)} · {weekday}</span>
            <span>数据基准：{benchmark}</span>
            <span>{issue_note}</span>
          </div>
        </div>
        <div class="toolbar no-print">
          <input id="searchInput" class="search-input" type="search" placeholder="筛选标的 / 政策 / 关键词…" />
          <span id="searchCount" class="search-count"></span>
          <button id="colorToggle" type="button" class="btn">红涨绿跌</button>
          <button id="themeToggle" type="button" class="btn">深色终端</button>
          <button id="printBtn" type="button" class="btn btn-primary">打印 / PDF</button>
        </div>
      </div>
      <nav class="nav-bar no-print" id="sectionNav">
        <button data-filter="all" class="nav-tab active">全部版面</button>
        <button data-filter="us" class="nav-tab">一、美国市场</button>
        <button data-filter="cn" class="nav-tab">二、国内市场</button>
        <button data-filter="hk" class="nav-tab">三、港股科技</button>
        <button data-filter="ai" class="nav-tab">四、AI 产业动态</button>
        <button data-filter="global" class="nav-tab">五、全球宏观</button>
        <button data-filter="watch" class="nav-tab">六、盯盘与风控</button>
      </nav>
    </div>
  </header>
  <main class="container stack">
{body_sections}
    <footer class="footer">
      <p><strong>非投资建议声明（Disclaimer）：</strong>本看板所载行情、财报摘要、政策条款、AI 动态及机构观点均由云端自动检索自 {benchmark} 的公开财经信源，仅作跨市场信息汇总与研究参考，不构成任何证券买卖建议、投资邀约或收益承诺。本文件为 <strong>100% 离线自包含版本</strong>（零外部 CDN 依赖）。市场有风险，决策请以交易所官方公告及持牌机构正式研报为准。</p>
    </footer>
  </main>
  <script>
{app_js}
  </script>
</body>
</html>
"""


def write_outputs(data: dict, out_path: pathlib.Path | None = None, update_archive: bool = True) -> pathlib.Path:
    date_str = str(data["date"])
    edition = "evening" if str(data.get("edition", "morning")).lower() == "evening" else "morning"
    ed_label = "晚报" if edition == "evening" else "早报"
    ed_time = "18:00" if edition == "evening" else "09:00"
    filename = f"{date_str}-evening.html" if edition == "evening" else f"{date_str}-briefing.html"
    target = out_path if out_path else (DOCS_DIR / filename)
    target.parent.mkdir(parents=True, exist_ok=True)
    html_text = render_html(data)
    target.write_text(html_text, encoding="utf-8")

    if update_archive:
        manifest_path = DOCS_DIR / "manifest.json"
        items = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else []
        for x in items:
            if "edition" not in x:
                x["edition"] = "evening" if "-evening." in str(x.get("file", "")) else "morning"
            x.setdefault("edition_label", "晚报" if x["edition"] == "evening" else "早报")
        items = [x for x in items if not (x.get("date") == date_str and x.get("edition") == edition)]
        items.append({
            "date": date_str,
            "edition": edition,
            "edition_label": ed_label,
            "weekday": data.get("weekday", ""),
            "file": filename,
            "headline": data.get("headline", ""),
            "benchmark": data.get("benchmark", f"截至北京时间 {date_str} {ed_time}"),
        })
        items.sort(key=lambda x: (x.get("date", ""), 1 if x.get("edition") == "evening" else 0), reverse=True)
        manifest_path.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        index_path = DOCS_DIR / "index.html"
        if index_path.exists() and items:
            latest = items[0]["file"]
            idx = index_path.read_text(encoding="utf-8")
            idx = re.sub(r'src="\d{4}-\d{2}-\d{2}-(?:briefing|evening)\.html"', f'src="{latest}"', idx, count=1)
            idx = re.sub(r'href="\d{4}-\d{2}-\d{2}-(?:briefing|evening)\.html"', f'href="{latest}"', idx, count=1)
            index_path.write_text(idx, encoding="utf-8")

        (DOCS_DIR / "latest-email.json").write_text(
            json.dumps({
                "date": date_str,
                "edition": edition,
                "edition_label": ed_label,
                "weekday": data.get("weekday", ""),
                "file": filename,
                "headline": data.get("headline", ""),
                "benchmark": data.get("benchmark", ""),
                "highlights": data.get("email_highlights", []),
            }, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    return target
