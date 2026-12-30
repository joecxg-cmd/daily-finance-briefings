"""100% free live financial quotes (Tencent + Sina batch + ^TNX) and RSS news collector."""

import datetime as dt
import json
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/126.0 Safari/537.36"}

QT_MAP = {
    "sh000001": ("sse", "上证指数"), "sz399001": ("szse", "深证成指"), "sz399006": ("chinext", "创业板指"),
    "hkHSI": ("hsi", "恒生指数"), "hkHSTECH": ("hstech", "恒生科技"),
    "hk00700": ("tencent", "腾讯控股"), "hk03690": ("meituan", "美团-W"),
    "hk09868": ("xpeng", "小鹏汽车-W"), "hk09988": ("baba", "阿里巴巴-W"),
    "usDJI": ("dji", "道琼斯工业"), "usINX": ("spx", "标普 500"), "usIXIC": ("ixic", "纳斯达克综合"),
    "usNVDA": ("nvda", "英伟达"), "usMSFT": ("msft", "微软"), "usAAPL": ("aapl", "苹果"),
    "usGOOGL": ("googl", "Alphabet"), "usMETA": ("meta", "Meta"), "usTSLA": ("tsla", "特斯拉"),
    "usMU": ("mu", "美光科技"), "usAVGO": ("avgo", "博通"),
}

RSS_FEEDS = [
    ("us_markets", "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=10000664", 8, 0.0),
    ("global_finance", "https://feeds.content.dowjones.io/public/rss/mw_topstories", 8, 0.0),
    ("ai_intl", "https://techcrunch.com/category/artificial-intelligence/feed/", 8, 0.0),
    ("cn_tech_ai", "https://www.ithome.com/rss/", 10, 0.0),
    ("gnews_us_fed", "https://news.google.com/rss/search?q=Fed+Treasury+Nasdaq+stock+market+when:2d&hl=en-US&gl=US&ceid=US:en", 8, 0.8),
    ("gnews_cn_ai", "https://news.google.com/rss/search?q=" + urllib.parse.quote("AI 大模型 DeepSeek 华为昇腾 A股 when:3d") + "&hl=zh-CN&gl=CN&ceid=CN:zh-Hans", 8, 1.2),
]


def _get_bytes(url: str, timeout: int = 10, extra_headers: dict | None = None) -> bytes:
    headers = dict(UA)
    if extra_headers:
        headers.update(extra_headers)
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=timeout) as resp:
        return resp.read()


def _mk(sym: str, label: str, price: float, prev: float, date_str: str) -> dict:
    chg_pts = price - prev
    chg_pct = (chg_pts / prev * 100.0) if prev else 0.0
    return {
        "sym": sym, "label": label, "price": round(price, 4),
        "prev": round(prev, 4), "chg_pts": round(chg_pts, 4),
        "chg_pct": round(chg_pct, 2), "date": date_str,
    }


def fetch_quotes() -> dict:
    quotes = {}
    # 1. Tencent Finance single batch call (A-share, HK, US)
    try:
        syms = ",".join(QT_MAP.keys())
        txt = _get_bytes(f"https://qt.gtimg.cn/q={syms}", timeout=10).decode("gbk", errors="replace")
        for line in txt.strip().splitlines():
            if "=" not in line:
                continue
            k, v = line.split("=", 1)
            code = k.strip().removeprefix("v_")
            if code not in QT_MAP:
                continue
            p = v.strip('";').split("~")
            if len(p) > 32 and p[3]:
                key, label = QT_MAP[code]
                price, prev = float(p[3]), float(p[4] or p[3])
                raw_t = p[30].replace("/", "").replace("-", "")
                dlabel = f"{raw_t[4:6]}-{raw_t[6:8]}" if len(raw_t) >= 8 else ""
                quotes[key] = _mk(code, label, price, prev, dlabel)
    except Exception as exc:
        print(f"[warn] Tencent batch failed: {exc}")

    # 2. Sina Finance single batch call (Brent, WTI, Gold, DXY, USD/CNH)
    try:
        txt = _get_bytes(
            "https://hq.sinajs.cn/list=hf_OIL,hf_CL,hf_GC,DINIW,fx_susdcnh",
            timeout=10,
            extra_headers={"Referer": "https://finance.sina.com.cn"},
        ).decode("gbk", errors="replace")
        for line in txt.strip().splitlines():
            if '="' not in line:
                continue
            k, v = line.split('="', 1)
            code = k.strip().removeprefix("var hq_str_")
            p = v.rstrip('";').split(",")
            if code == "hf_OIL" and len(p) > 12:
                quotes["brent"] = _mk("BZ=F", "布伦特原油", float(p[0]), float(p[7] or p[0]), p[12][5:10])
            elif code == "hf_CL" and len(p) > 12:
                quotes["wti"] = _mk("CL=F", "WTI原油", float(p[0]), float(p[7] or p[0]), p[12][5:10])
            elif code == "hf_GC" and len(p) > 12:
                quotes["gold"] = _mk("GC=F", "COMEX黄金", float(p[0]), float(p[7] or p[0]), p[12][5:10])
            elif code == "DINIW" and len(p) > 10:
                quotes["dxy"] = _mk("DXY", "美元指数", float(p[1]), float(p[3] or p[1]), p[10][5:10])
            elif code == "fx_susdcnh" and len(p) > 3:
                today_m = dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).strftime("%m-%d")
                quotes["usdcny"] = _mk("USDCNH", "离岸人民币", float(p[1]), float(p[3] or p[1]), today_m)
    except Exception as exc:
        print(f"[warn] Sina batch failed: {exc}")

    # 3. Single Yahoo chart call for US 10Y Treasury yield (^TNX)
    try:
        payload = json.loads(_get_bytes("https://query2.finance.yahoo.com/v8/finance/chart/%5ETNX?range=5d&interval=1d", timeout=8).decode())
        res = payload["chart"]["result"][0]
        meta = res["meta"]
        closes = [c for c in (res.get("indicators", {}).get("quote", [{}])[0].get("close") or []) if c is not None]
        price = float(meta.get("regularMarketPrice") or closes[-1])
        prev = float(closes[-2] if len(closes) >= 2 else (meta.get("chartPreviousClose") or price))
        ts = meta.get("regularMarketTime") or 0
        dl = dt.datetime.fromtimestamp(ts, dt.timezone(dt.timedelta(hours=8))).strftime("%m-%d") if ts else ""
        quotes["us10y"] = _mk("^TNX", "美国10Y国债", price, prev, dl)
    except Exception as exc:
        print(f"[warn] ^TNX fetch skipped: {exc}")
    return quotes


def fetch_free_news() -> dict:
    news = {}
    for cat, url, limit, delay in RSS_FEEDS:
        if delay > 0:
            time.sleep(delay)
        try:
            root = ET.fromstring(_get_bytes(url, timeout=10))
            items = root.findall(".//item") or root.findall(".//{http://www.w3.org/2005/Atom}entry")
            rows = []
            for it in items[:limit]:
                title = (it.findtext("title") or it.findtext("{http://www.w3.org/2005/Atom}title") or "").strip()
                pub = (it.findtext("pubDate") or it.findtext("{http://www.w3.org/2005/Atom}updated") or "").strip()
                if title:
                    rows.append({"title": title, "pub": pub[:22]})
            if rows:
                news[cat] = rows
        except Exception as exc:
            print(f"[warn] RSS {cat} failed: {exc}")
    return news


def collect_all() -> dict:
    return {"quotes": fetch_quotes(), "news": fetch_free_news()}


def format_context_for_llm(bundle: dict) -> str:
    lines = ["=== 实时行情快照（绝对禁止篡改数值） ==="]
    for q in bundle.get("quotes", {}).values():
        sign = "+" if q["chg_pct"] >= 0 else ""
        lines.append(f"- {q['label']} ({q['sym']}): {q['price']} | {sign}{q['chg_pts']} ({sign}{q['chg_pct']}%) | 更新:{q['date']}")
    lines.append("\n=== 最新权威财经与 AI 新闻标题（RSS 实时抓取） ===")
    for cat, items in bundle.get("news", {}).items():
        lines.append(f"[{cat}]")
        for it in items:
            lines.append(f"  * {it['title']} ({it['pub']})")
    return "\n".join(lines)
