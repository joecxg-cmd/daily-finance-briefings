# 每日全球财经早报 · 云端自动发布看板

纯云端、零服务器成本的《每日全球财经早报》交互式看板与自动发布系统（**投行研究晨报风 · 100% 离线自包含 HTML，零外部 CDN 依赖**）。

- **完全免费（\$0/月，无需绑卡）**：采用 **Yahoo Finance 免费实时行情 + 权威财经/AI RSS 新闻流 + Gemini Free Tier（`gemini-3.5-flash-lite`，纯文本整理，不调用付费搜索工具）**，并内置纯 Python 确定性兜底渲染器，确保每天早上 100% 稳定更新。
- **移动端深度适配**：桌面端保持投行晨报精排双栏/宽表，手机端自动切换防溢出弹性排版、触控横滑导航与 `100dvh` 视口。
- **在线访问地址**：`https://joecxg-cmd.github.io/daily-finance-briefings/`
- **更新计划**：共用同一个链接，内置 **早报 / 晚报** 一键切换 —— 每日北京时间 **08:55**（`cron: "55 0 * * *"` UTC）自动发布 **早报**，**17:55**（`cron: "55 9 * * *"` UTC）自动发布 **晚报**（18:00 前上线），**电脑关机也可稳定运行**。
- **覆盖六大板块**：
  1. 美国市场（三大指数、核心 AI 科技股交互排序、美债与美联储动态）
  2. 国内市场（A股收盘、流动性、盘前重磅政策可折叠卡片）
  3. 港股科技（恒生科技、腾讯 / 美团 / 小鹏 / 阿里财报与机构目标价区间标尺）
  4. AI 产业与前沿动态（国内生态与海外前沿双轨追踪）
  5. 全球宏观（地缘、关税、央行与大宗商品年内位置标尺）
  6. 今日盯盘日程（北京时间动态状态）与风险核查清单

## 启用自动更新与邮件推送（只需配置 3 个 Secrets）

进入仓库 **Settings → Secrets and variables → Actions → New repository secret**：

| Secret 名称 | 说明 |
| --- | --- |
| `GEMINI_API_KEY` | Google AI Studio 申请的 Gemini API Key（用于云端联网搜索与生成 JSON） |
| `SMTP_USER` | 发件邮箱账号（如 QQ 邮箱 `你的QQ号@qq.com`，或其他支持 SMTP 的邮箱） |
| `SMTP_PASS` | 邮箱 **SMTP 授权码**（非登录密码；QQ 邮箱在“设置 → 账户 → POP3/IMAP/SMTP服务”中开启获取） |
| `EMAIL_TO` | 收件邮箱（已通过安全 Secret 预配置，不在公开代码中明文保存） |

> 可选：`SMTP_HOST`（默认 `smtp.qq.com`）、`SMTP_PORT`（默认 `465`）、Repository Variable `GEMINI_MODEL`（默认 `gemini-helium`）。

## 手动测试运行

进入仓库 **Actions → Daily Global Finance Briefing → Run workflow** 即可立即触发一次云端生成、GitHub Pages 发布与邮件推送。

## 本地离线测试渲染

```bash
python3 scripts/generate_briefing.py --sample-json path/to/sample.json --out /tmp/preview.html
```

---

> 免责声明：本看板所有内容均由公开权威财经信源整理生成，仅作信息汇总与研究参考，不构成任何投资建议。
