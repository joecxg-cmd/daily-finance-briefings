"""Send the daily financial morning briefing summary email via SMTP."""

import html
import json
import os
import pathlib
import smtplib
from email.message import EmailMessage

ROOT = pathlib.Path(__file__).resolve().parent.parent
META_PATH = ROOT / "docs" / "latest-email.json"


def build_email_bodies(meta: dict, base_url: str) -> tuple[str, str]:
    date_str = meta.get("date", "")
    edition = meta.get("edition", "morning")
    ed_label = meta.get("edition_label", "晚报" if edition == "evening" else "早报")
    weekday = meta.get("weekday", "")
    headline = meta.get("headline", f"每日全球财经{ed_label}已更新")
    benchmark = meta.get("benchmark", f"截至北京时间 {date_str}")
    highlights = meta.get("highlights", []) or []
    base = base_url.rstrip("/")
    page_url = f"{base}/?date={date_str}&edition={edition}"
    direct_url = f"{base}/{meta.get('file', f'{date_str}-briefing.html')}"

    plain_lines = [
        f"每日全球财经{ed_label} · {date_str}（{weekday}）",
        f"数据基准：{benchmark}",
        "",
        f"头版：{headline}",
        "",
        "核心要点：",
        *[f"- {item}" for item in highlights],
        "",
        f"打开完整交互式看板：{page_url}",
        f"直达单页版：{direct_url}",
        "",
        "免责声明：内容由公开财经信源自动整理，仅供参考，不构成投资建议。",
    ]
    plain = "\n".join(plain_lines)

    li_html = "".join(
        f'<li style="margin:6px 0;line-height:1.6;color:#334155;">{html.escape(str(item))}</li>'
        for item in highlights
    )
    rich = f"""<!DOCTYPE html>
<html lang="zh-CN"><body style="margin:0;padding:24px;background:#F7F8FA;font-family:'PingFang SC','Microsoft YaHei',sans-serif;color:#0F172A;">
  <div style="max-width:640px;margin:0 auto;background:#FFFFFF;border:1px solid #DCE2EA;border-top:4px solid #163A70;padding:24px 26px;">
    <div style="font-size:12px;color:#64748B;">每日全球财经{html.escape(ed_label)} · {html.escape(date_str)}（{html.escape(weekday)}） · {html.escape(benchmark)}</div>
    <h1 style="font-family:Georgia,'Songti SC',serif;font-size:21px;line-height:1.35;margin:10px 0 14px;color:#0F172A;">{html.escape(headline)}</h1>
    <ul style="margin:0 0 18px;padding-left:18px;font-size:13.5px;">{li_html}</ul>
    <div style="margin:20px 0 12px;">
      <a href="{html.escape(page_url)}" style="display:inline-block;padding:10px 18px;background:#163A70;color:#FFFFFF;text-decoration:none;font-size:13px;font-weight:600;border-radius:3px;margin-right:10px;">打开完整交互式看板</a>
      <a href="{html.escape(direct_url)}" style="display:inline-block;padding:9px 16px;border:1px solid #163A70;color:#163A70;text-decoration:none;font-size:13px;font-weight:600;border-radius:3px;">直达单页版</a>
    </div>
    <p style="font-size:11.5px;color:#64748B;border-top:1px solid #DCE2EA;padding-top:12px;margin:16px 0 0;line-height:1.6;">
      免责声明：本邮件由云端定时任务自动检索公开财经信源生成，仅作信息汇总与研究参考，不构成任何投资建议。
    </p>
  </div>
</body></html>"""
    return plain, rich


def main() -> int:
    smtp_user = os.getenv("SMTP_USER", "").strip()
    smtp_pass = os.getenv("SMTP_PASS", "").strip()
    email_to = os.getenv("EMAIL_TO", "").strip()
    smtp_host = os.getenv("SMTP_HOST", "smtp.qq.com").strip() or "smtp.qq.com"
    smtp_port = int(os.getenv("SMTP_PORT", "465").strip() or "465")
    base_url = os.getenv("SITE_BASE_URL", "https://joecxg-cmd.github.io/daily-finance-briefings").strip()

    if not (smtp_user and smtp_pass and email_to):
        print("[skip] SMTP_USER / SMTP_PASS / EMAIL_TO not fully configured; skipping email delivery.")
        return 0
    if not META_PATH.exists():
        print(f"[skip] {META_PATH} not found; skipping email delivery.")
        return 0

    meta = json.loads(META_PATH.read_text(encoding="utf-8"))
    plain, rich = build_email_bodies(meta, base_url)
    msg = EmailMessage()
    ed_label = meta.get("edition_label", "晚报" if meta.get("edition") == "evening" else "早报")
    msg["Subject"] = f"【每日全球财经{ed_label}】{meta.get('date','')} | {meta.get('headline','')}"
    msg["From"] = smtp_user
    msg["To"] = email_to
    msg.set_content(plain)
    msg.add_alternative(rich, subtype="html")

    if smtp_port == 465:
        with smtplib.SMTP_SSL(smtp_host, smtp_port, timeout=30) as server:
            server.login(smtp_user, smtp_pass)
            server.send_message(msg)
    else:
        with smtplib.SMTP(smtp_host, smtp_port, timeout=30) as server:
            server.starttls()
            server.login(smtp_user, smtp_pass)
            server.send_message(msg)

    print(f"[ok] Email sent successfully for {meta.get('date','')}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
