"""Generate the daily global financial briefing using free live data + Free-Tier Gemini."""

import argparse
import datetime as dt
import json
import os
import pathlib
import re
import sys

from fallback_builder import build_fallback_json
from fetch_free_data import collect_all, format_context_for_llm
from prompt_schema import SYSTEM_PROMPT, build_user_prompt
from render_briefing import write_outputs

WEEKDAYS_ZH = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]
CST = dt.timezone(dt.timedelta(hours=8))
FREE_MODELS = ["gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemini-4-hydrogen"]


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


def generate_with_free_gemini(date_str: str, weekday_str: str, live_context: str, edition: str = "morning") -> dict:
    from google import genai

    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY not set")
    env_model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()
    candidates = [env_model] + [m for m in FREE_MODELS if m != env_model]
    client = genai.Client(api_key=api_key)
    prompt = build_user_prompt(date_str, weekday_str, live_context, edition=edition)

    last_err = None
    for model in candidates:
        try:
            print(f"[info] Calling Free-Tier model={model} edition={edition} (no paid search tool)...")
            interaction = client.interactions.create(
                model=model,
                system_instruction=SYSTEM_PROMPT,
                input=prompt,
                store=False,
            )
            data = extract_json(interaction.output_text or "")
            data["edition"] = edition
            data.setdefault("date", date_str)
            data.setdefault("weekday", weekday_str)
            print(f"[ok] Gemini synthesis succeeded with model={model}")
            return data
        except Exception as exc:
            last_err = exc
            print(f"[warn] Model {model} failed: {exc}", file=sys.stderr)
    raise RuntimeError(f"All Free-Tier Gemini models failed: {last_err}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate daily finance briefing HTML.")
    parser.add_argument("--sample-json", type=pathlib.Path, help="Render from local JSON instead of fetching.")
    parser.add_argument("--fallback-only", action="store_true", help="Use live free quotes/RSS + deterministic builder.")
    parser.add_argument("--out", type=pathlib.Path, help="Optional output HTML path (disables archive update).")
    parser.add_argument("--date", type=str, help="Override Beijing date YYYY-MM-DD.")
    parser.add_argument("--edition", choices=["auto", "morning", "evening"], default=os.getenv("BRIEFING_EDITION", "auto"))
    args = parser.parse_args()

    now_bj = dt.datetime.now(CST)
    date_str = args.date or now_bj.strftime("%Y-%m-%d")
    weekday_str = WEEKDAYS_ZH[dt.date.fromisoformat(date_str).weekday()]
    edition = ("evening" if now_bj.hour >= 14 else "morning") if args.edition == "auto" else args.edition

    if args.sample_json:
        data = json.loads(args.sample_json.read_text(encoding="utf-8"))
        data["edition"] = edition
        data.setdefault("date", date_str)
        data.setdefault("weekday", weekday_str)
    else:
        bundle = collect_all()
        print(f"[info] Collected {len(bundle.get('quotes', {}))} quotes and {sum(len(v) for v in bundle.get('news', {}).values())} news items (edition={edition}).")
        if args.fallback_only:
            data = build_fallback_json(date_str, weekday_str, bundle, edition=edition)
        else:
            try:
                live_ctx = format_context_for_llm(bundle)
                data = generate_with_free_gemini(date_str, weekday_str, live_ctx, edition=edition)
            except Exception as exc:
                print(f"[warn] Falling back to deterministic builder: {exc}", file=sys.stderr)
                data = build_fallback_json(date_str, weekday_str, bundle, edition=edition)

    out_file = write_outputs(data, out_path=args.out, update_archive=(args.out is None))
    print(f"[ok] Generated briefing: {out_file} (archive_updated={args.out is None})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
