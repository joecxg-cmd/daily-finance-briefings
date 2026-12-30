"""Generate the daily global financial briefing using Gemini API with Google Search."""

import argparse
import datetime as dt
import json
import os
import pathlib
import re
import sys

from prompt_schema import SYSTEM_PROMPT, build_user_prompt
from render_briefing import write_outputs

WEEKDAYS_ZH = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]
CST = dt.timezone(dt.timedelta(hours=8))


def extract_json(raw_text: str) -> dict:
    text = (raw_text or "").strip()
    fence = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.S)
    if fence:
        text = fence.group(1)
    else:
        start, end = text.find("{"), text.rfind("}")
        if start != -1 and end > start:
            text = text[start:end + 1]
    return json.loads(text)


def fetch_briefing_json(date_str: str, weekday_str: str) -> dict:
    from google import genai

    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY environment variable.")
    model = os.getenv("GEMINI_MODEL", "gemini-helium").strip() or "gemini-helium"
    client = genai.Client(api_key=api_key)
    prompt = build_user_prompt(date_str, weekday_str)

    last_err = None
    for attempt in range(2):
        interaction = client.interactions.create(
            model=model,
            system_instruction=SYSTEM_PROMPT,
            input=prompt if attempt == 0 else (prompt + "\n\n注意：上次输出未能解析为合法 JSON，请严格只输出纯 JSON 对象。"),
            tools=[{"type": "google_search"}],
            store=False,
        )
        raw = interaction.output_text or ""
        try:
            data = extract_json(raw)
            data.setdefault("date", date_str)
            data.setdefault("weekday", weekday_str)
            return data
        except Exception as exc:
            last_err = exc
            print(f"[warn] JSON parse failed on attempt {attempt + 1}: {exc}", file=sys.stderr)
    raise RuntimeError(f"Failed to parse briefing JSON from Gemini response: {last_err}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate daily finance briefing HTML.")
    parser.add_argument("--sample-json", type=pathlib.Path, help="Render from local JSON instead of calling API.")
    parser.add_argument("--out", type=pathlib.Path, help="Optional output HTML path (disables archive update).")
    parser.add_argument("--date", type=str, help="Override Beijing date YYYY-MM-DD.")
    args = parser.parse_args()

    now_bj = dt.datetime.now(CST)
    date_str = args.date or now_bj.strftime("%Y-%m-%d")
    parsed_date = dt.date.fromisoformat(date_str)
    weekday_str = WEEKDAYS_ZH[parsed_date.weekday()]

    if args.sample_json:
        data = json.loads(args.sample_json.read_text(encoding="utf-8"))
        data.setdefault("date", date_str)
        data.setdefault("weekday", weekday_str)
    else:
        data = fetch_briefing_json(date_str, weekday_str)

    update_archive = args.out is None
    out_file = write_outputs(data, out_path=args.out, update_archive=update_archive)
    print(f"[ok] Generated briefing: {out_file} (archive_updated={update_archive})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
