from pathlib import Path
import re

import markdown

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "考研数学一复习资料"

paths = sorted(DIR.glob("第??讲_*.md"), key=lambda p: int(p.name[1:3]))
if len(paths) != 18:
    raise SystemExit(f"应有 18 讲，实际 {len(paths)} 讲")

parts = [p.read_text(encoding="utf-8").strip() for p in paths]
merged = [
    "# 考研数学一 · 高等数学｜分章复习资料（正文版）",
    "",
    "> 依据《考研数学基础30讲·高等数学分册》拆分后的 18 讲逐讲整理；定义、公式、题型均回查对应扫描页。",
    "> 总纲、页码映射与数一取舍见 `00_总纲_识别依据与拆分方案.md`。",
    "> 各讲「复习重点」中的 ★ 为编辑复习建议，不代表教材考频、真题频次或分值。",
    "",
    "---",
    "",
]
for part in parts:
    merged.extend([part, "", "---", ""])
(DIR / "考研数学一_高数_分章复习提纲_汇总.md").write_text("\n".join(merged), encoding="utf-8")

body = markdown.markdown(
    "\n".join(merged),
    extensions=["tables", "fenced_code", "toc", "sane_lists"],
)
h1_count = 0

def assign_h1_id(_match):
    global h1_count
    h1_count += 1
    if h1_count == 1:
        return '<h1 id="overview">'
    return f'<h1 id="lec{h1_count - 1:02d}">'

body = re.sub(r'<h1 id="[^"]+">', assign_h1_id, body)
if h1_count != 19:
    raise SystemExit(f"应有 19 个一级标题，实际 {h1_count} 个")
heads = re.findall(r'<h([12]) id="([^"]+)">(.*?)</h[12]>', body)
nav = "\n".join(
    f'<a class="lv{h}" href="#{i}">{re.sub("<[^>]+>", "", t)}</a>'
    for h, i, t in heads
)
html = f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>考研数学一 · 高数分章复习资料</title>
<script>
window.MathJax = {{tex: {{inlineMath: [['$', '$'], ['\\\\(', '\\\\)']], displayMath: [['$$', '$$'], ['\\\\[', '\\\\]']]}}}};
</script>
<script async src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>
<style>
:root{{--bg:#f7f9fc;--card:#fff;--ink:#1f2937;--sub:#5b6675;--line:#e3e9f2;--accent:#2563eb;--accent2:#e8f0ff}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.85 -apple-system,"Segoe UI","Microsoft YaHei",sans-serif}}
#wrap{{display:flex;max-width:1400px;margin:0 auto;gap:28px;padding:28px}}
#side{{width:270px;flex:none;position:sticky;top:20px;align-self:flex-start;max-height:calc(100vh - 40px);overflow:auto;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px}}
#side h3{{margin:0 0 12px;font-size:15px;color:var(--accent)}}
#side a{{display:block;color:var(--sub);text-decoration:none;font-size:12.5px;padding:3px 6px;border-radius:6px;line-height:1.5}}
#side a:hover{{background:var(--accent2);color:var(--accent)}}
#side a.lv1{{font-weight:600;color:var(--ink);margin-top:8px}}#side a.lv2{{padding-left:16px}}
main{{flex:1;min-width:0;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:34px 44px}}
h1{{font-size:27px;border-bottom:2px solid var(--accent);padding-bottom:12px;margin:0 0 22px}}
h2{{font-size:21px;margin:38px 0 14px;padding-left:12px;border-left:4px solid var(--accent)}}
h3{{font-size:17px;margin:26px 0 10px;color:#1e40af}}
blockquote{{margin:14px 0;padding:10px 16px;background:#f3f7ff;border-left:3px solid #93b4f7;border-radius:0 8px 8px 0;color:var(--sub)}}
blockquote p{{margin:4px 0}}table{{border-collapse:collapse;width:100%;margin:16px 0;font-size:13.5px;display:block;overflow-x:auto}}
th,td{{border:1px solid var(--line);padding:8px 11px;text-align:left;vertical-align:top}}th{{background:var(--accent2);color:#1e40af;font-weight:600}}
tr:nth-child(even) td{{background:#fafcff}}code{{background:#f1f4f9;padding:1px 5px;border-radius:4px;font-size:12.5px;color:#b45309}}
pre{{background:#f6f8fb;border:1px solid var(--line);border-radius:9px;padding:14px;overflow:auto}}li{{margin:4px 0}}hr{{border:0;border-top:1px solid var(--line);margin:30px 0}}
details{{background:#fafcff;border:1px solid var(--line);border-radius:8px;padding:8px 14px;margin:12px 0}}summary{{cursor:pointer;color:var(--accent);font-size:13.5px}}
input[type=checkbox]{{accent-color:var(--accent)}}@media(max-width:900px){{#wrap{{flex-direction:column;padding:14px}}#side{{position:static;width:100%;max-height:220px}}main{{padding:20px}}}}
</style></head><body><div id="wrap"><nav id="side"><h3>目录导航</h3>{nav}</nav><main>{body}</main></div></body></html>"""
(DIR / "提纲总览.html").write_text(html, encoding="utf-8")
print("已同步汇总 Markdown 与 HTML，共", len(paths), "讲")
