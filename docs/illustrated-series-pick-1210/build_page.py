#!/usr/bin/env python3
"""scripts.md -> index.html（插画风新剧选剧页）。只用标准库。

用法：python3 build_page.py
页面结构：标题 → 默认前提 → 结论（5 条 + 3 推荐 + 一览）→ 8 张候选卡（摘要常显，完整剧本折叠）
→ 调研摘要（折叠）→ 撞车核对 → 没把握的地方 → 调研来源。
"""
import html
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "scripts.md"
OUT = HERE / "index.html"


def inline(text: str) -> str:
    """转义后处理 **粗体**、`code`、[t](u)、裸链接。"""
    codes = []

    def keep_code(m):
        codes.append(html.escape(m.group(1)))
        return f"\x00{len(codes) - 1}\x00"

    text = re.sub(r"`([^`]+)`", keep_code, text)
    links = []

    def keep_link(m):
        links.append((html.escape(m.group(1)), html.escape(m.group(2), quote=True)))
        return f"\x01{len(links) - 1}\x01"

    text = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", keep_link, text)
    text = html.escape(text, quote=False)
    text = re.sub(
        r"(https?://[^\s，、）)]+)",
        lambda m: f'<a href="{m.group(1)}" target="_blank" rel="noopener">{m.group(1)}</a>',
        text,
    )
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\x01(\d+)\x01",
                  lambda m: '<a href="{1}" target="_blank" rel="noopener">{0}</a>'.format(*links[int(m.group(1))]),
                  text)
    text = re.sub(r"\x00(\d+)\x00", lambda m: f"<code>{codes[int(m.group(1))]}</code>", text)
    return text


def render(lines):
    """渲染一段 markdown 行（不含 h1/h2）。支持 h3/h4、段落、引用、表格、嵌套列表。"""
    out = []
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        s = line.strip()
        if not s:
            i += 1
            continue
        if s.startswith("#### "):
            out.append(f"<h4>{inline(s[5:])}</h4>")
            i += 1
        elif s.startswith("### "):
            out.append(f"<h3>{inline(s[4:])}</h3>")
            i += 1
        elif s.startswith(">"):
            buf = []
            while i < n and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip()[1:].strip())
                i += 1
            out.append(f"<blockquote>{inline(' '.join(buf))}</blockquote>")
        elif s.startswith("|"):
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                rows.append(lines[i].strip())
                i += 1
            out.append(table(rows))
        elif re.match(r"^(\s*)([-*]|\d+\.)\s", line):
            block = []
            while i < n and lines[i].strip() and (re.match(r"^(\s*)([-*]|\d+\.)\s", lines[i]) or lines[i].startswith("  ")):
                block.append(lines[i])
                i += 1
            out.append(listing(block))
        else:
            buf = []
            while i < n and lines[i].strip() and not re.match(r"^(#|>|\||\s*([-*]|\d+\.)\s)", lines[i].strip()):
                buf.append(lines[i].strip())
                i += 1
            out.append(f"<p>{inline(' '.join(buf))}</p>")
    return "\n".join(out)


def table(rows):
    cells = [[c.strip() for c in r.strip("|").split("|")] for r in rows]
    head, body = cells[0], [r for r in cells[1:] if not all(re.fullmatch(r":?-{3,}:?", c) for c in r)]
    th = "".join(f"<th>{inline(c)}</th>" for c in head)
    trs = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body)
    return f'<div class="tw"><table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>'


def listing(block):
    """按缩进生成嵌套 ul/ol。"""
    items = []  # (indent, ordered, text)
    for ln in block:
        m = re.match(r"^(\s*)([-*]|\d+\.)\s+(.*)$", ln)
        if m:
            items.append([len(m.group(1)), m.group(2)[0].isdigit(), m.group(3)])
        elif items:
            items[-1][2] += " " + ln.strip()

    def build(idx, indent):
        ordered = items[idx][1]
        tag = "ol" if ordered else "ul"
        parts = [f"<{tag}>"]
        while idx < len(items) and items[idx][0] >= indent:
            if items[idx][0] > indent:
                sub, idx = build(idx, items[idx][0])
                parts[-1] = parts[-1].replace("</li>", sub + "</li>")
                continue
            parts.append(f"<li>{inline(items[idx][2])}</li>")
            idx += 1
        parts.append(f"</{tag}>")
        return "".join(parts), idx

    html_out, _ = build(0, items[0][0])
    return html_out


def split_h2(text):
    title, intro, sections = "", [], []
    cur = None
    for ln in text.splitlines():
        if ln.startswith("# "):
            title = ln[2:].strip()
        elif ln.startswith("## "):
            cur = [ln[3:].strip(), []]
            sections.append(cur)
        elif cur is None:
            intro.append(ln)
        else:
            cur[1].append(ln)
    return title, intro, sections


def card(head, body):
    m = re.match(r"候选\s*(\d+)\s*·\s*(.*)$", head)
    num, name = m.group(1), m.group(2)
    zh = re.search(r"《(.+?)》", name)
    en = name.split("》", 1)[1].strip() if "》" in name else ""
    # 摘要 = 第一个 ### 之前；推荐标记来自引用行
    first_h3 = next((k for k, ln in enumerate(body) if ln.startswith("### ")), len(body))
    summary, rest = body[:first_h3], body[first_h3:]
    badge = ""
    keep = []
    for ln in summary:
        if ln.strip().startswith("> 推荐"):
            badge = f'<span class="badge">{html.escape(ln.strip()[1:].strip())}</span>'
        else:
            keep.append(ln)
    rec = " rec" if badge else ""
    return f'''<section class="card{rec}" id="c{num}">
  <div class="chead"><span class="num">{num}</span>
    <div class="titles"><div class="zh">《{html.escape(zh.group(1) if zh else name)}》{badge}</div>
    <div class="en">{html.escape(en)}</div></div></div>
  <div class="csum">{render(keep)}</div>
  <details><summary>展开完整剧本（人物 · 场景 · 第 1 集分镜 · 台词 · 分集 · 风险）</summary>
  <div class="cbody">{render(rest)}</div></details>
</section>'''


CSS = """
:root{--bg:#121014;--panel:#1c1920;--panel2:#24202a;--line:#3a3340;--text:#ece6ee;--mute:#a89fae;--gold:#e0b96a;--rose:#e58fa6;--teal:#7cc7c0}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--text);font:15px/1.75 -apple-system,"PingFang SC","Helvetica Neue",sans-serif}
.wrap{max-width:980px;margin:0 auto;padding:28px 18px 80px}
h1{font-size:26px;margin:0 0 6px;letter-spacing:.5px}
h2{font-size:20px;margin:40px 0 14px;padding-bottom:6px;border-bottom:1px solid var(--line);color:var(--gold)}
h3{font-size:16.5px;margin:22px 0 8px;color:var(--teal)}
h4{font-size:15px;margin:16px 0 6px}
p{margin:8px 0}a{color:var(--teal);word-break:break-all}
code{background:#2b2631;padding:1px 5px;border-radius:4px;font-size:13px}
strong{color:#fff}
blockquote{margin:10px 0;padding:8px 14px;border-left:3px solid var(--gold);background:var(--panel);color:var(--mute);border-radius:0 6px 6px 0}
ul,ol{padding-left:22px;margin:6px 0}li{margin:3px 0}
.tw{overflow-x:auto;margin:10px 0}
table{border-collapse:collapse;width:100%;font-size:13.5px;line-height:1.6}
th,td{border:1px solid var(--line);padding:6px 8px;vertical-align:top;text-align:left}
th{background:var(--panel2);color:var(--gold);font-weight:600;white-space:nowrap}
tr:nth-child(even) td{background:#18151b}
.box{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:6px 18px 12px;margin:14px 0}
.box.premise{font-size:14px;color:var(--mute)}
.box.premise strong{color:var(--text)}
.ask{background:#2a2117;border:1px solid #5a4528;border-radius:10px;padding:10px 16px;margin:14px 0;color:#f3dcae}
.card{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:16px 18px;margin:18px 0}
.card.rec{border-color:#7a6236;box-shadow:0 0 0 1px #4a3c22 inset}
.chead{display:flex;gap:14px;align-items:center}
.num{flex:0 0 auto;width:42px;height:42px;border-radius:50%;background:var(--gold);color:#1b1610;font-weight:800;font-size:20px;display:flex;align-items:center;justify-content:center}
.titles .zh{font-size:18.5px;font-weight:700}
.titles .en{font-size:13px;letter-spacing:1.2px;color:var(--rose);font-weight:600}
.badge{display:inline-block;margin-left:10px;font-size:12px;font-weight:700;color:#1b1610;background:var(--rose);border-radius:20px;padding:1px 10px;vertical-align:3px}
.csum{margin-top:8px}
details{margin-top:10px;border-top:1px dashed var(--line);padding-top:8px}
summary{cursor:pointer;color:var(--gold);font-weight:600;padding:4px 0;list-style:none}
summary::-webkit-details-marker{display:none}
summary:before{content:"▸ ";}details[open] summary:before{content:"▾ "}
.cbody{padding-top:4px}
.toc{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}
.toc a{background:var(--panel2);border:1px solid var(--line);border-radius:20px;padding:3px 12px;font-size:13px;color:var(--text);text-decoration:none;word-break:normal}
.toc a.rec{border-color:#7a6236;color:var(--gold)}
.foot{color:var(--mute);font-size:12.5px;margin-top:40px}
"""


def main():
    title, intro, sections = split_h2(SRC.read_text(encoding="utf-8"))
    by = {h: b for h, b in sections}
    cards = [(h, b) for h, b in sections if h.startswith("候选")]
    get = lambda key: next((b for h, b in sections if h.startswith(key)), [])

    toc = []
    for h, b in cards:
        num = re.match(r"候选\s*(\d+)", h).group(1)
        zh = re.search(r"《(.+?)》", h).group(1)
        rec = any(ln.strip().startswith("> 推荐") for ln in b)
        toc.append(f'<a class="{"rec" if rec else ""}" href="#c{num}">{num} · {html.escape(zh)}{" ★" if rec else ""}</a>')

    parts = [
        "<!DOCTYPE html><html lang=\"zh-CN\"><head><meta charset=\"utf-8\">",
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        f"<title>{html.escape(title)}</title><style>{CSS}</style></head><body><div class=\"wrap\">",
        f"<h1>{html.escape(title)}</h1>",
        render(intro),
        '<div class="ask">回编号就行：想做哪一部（或哪几部组合），回 1–8 的编号；带 ★ 的是推荐。</div>',
        f'<div class="box premise"><h3>默认前提（可改）</h3>{render(get("默认前提"))}</div>',
        f"<h2>结论</h2>{render(get('结论'))}",
        f'<h2>8 个剧本候选</h2><div class="toc">{"".join(toc)}</div>',
        "\n".join(card(h, b) for h, b in cards),
        f'<h2>调研摘要：爆款共有的东西，和插画风擅长拍什么</h2><details><summary>展开调研摘要</summary>{render(get("调研摘要"))}</details>',
        f"<h2>避开已有内容的核对</h2>{render(get('避开已有内容'))}",
        f"<h2>没把握的地方</h2>{render(get('没把握'))}",
        f"<h2>调研来源</h2>{render(get('调研来源'))}",
        '<div class="foot">本页由 scripts.md 生成（build_page.py）。这一轮没有生成图片、视频、音频。2026-12-10。</div>',
        "</div></body></html>",
    ]
    OUT.write_text("\n".join(parts), encoding="utf-8")
    print(OUT, OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
