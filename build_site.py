#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""生成 GitHub Pages 站点入口 index.html。

以 考研数学一复习资料/提纲总览.html 为内容源，前置加入首屏、分讲导航卡片
与分章 PDF 在线阅读区，输出到仓库根目录，供 Pages 以 main 分支根目录部署。
"""
import os
import re
import csv
from urllib.parse import quote

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, '考研数学一复习资料', '提纲总览.html')
OUT = os.path.join(ROOT, 'index.html')
CSV_PATH = os.path.join(ROOT, '分章PDF', '_拆分清单.csv')

# 讲次与短名（用于卡片），顺序与 PDF 一致
CHAPTERS = [
    ('01', '函数极限与连续', '1', '75'),
    ('02', '数列极限', '76', '23'),
    ('03', '一元函数微分学的概念', '99', '20'),
    ('04', '一元函数微分学的计算', '119', '20'),
    ('05', '微分学的应用（一）几何应用', '139', '25'),
    ('06', '微分学的应用（二）中值定理与微分不等式', '164', '22'),
    ('07', '微分学的应用（三）物理与经济应用', '186', '9'),
    ('08', '积分学的概念与性质', '195', '35'),
    ('09', '积分学的计算', '230', '33'),
    ('10', '积分学的应用（一）几何应用', '263', '19'),
    ('11', '积分学的应用（二）积分等式与不等式', '282', '12'),
    ('12', '积分学的应用（三）物理与经济应用', '294', '10'),
    ('13', '多元函数微分学', '304', '34'),
    ('14', '二重积分', '338', '39'),
    ('15', '微分方程', '377', '32'),
    ('16', '无穷级数（仅数一、数三）', '409', '55'),
    ('17', '多元函数积分学的预备知识（仅数一）', '464', '24'),
    ('18', '多元函数积分学（仅数一）', '488', '58'),
]

EXTRA_CSS = """
.hero{margin:0 0 30px;padding:6px 0 4px}
.hero .kicker{margin:0 0 8px;font-size:12.5px;letter-spacing:.14em;color:var(--accent);font-weight:600}
.hero h1.hero-title{font-size:29px;line-height:1.4;margin:0 0 12px;border:0;padding:0}
.hero .lead{margin:0 0 20px;color:var(--sub);font-size:15px;max-width:760px}
.stats{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 22px}
.stat{flex:1 1 120px;min-width:110px;background:#f6f9ff;border:1px solid #dbe6fb;border-radius:10px;padding:11px 14px}
.stat b{display:block;font-size:21px;color:var(--accent);line-height:1.3}
.stat span{font-size:12px;color:var(--sub)}
.quick{display:flex;flex-wrap:wrap;gap:10px}
.btn{display:inline-block;padding:8px 16px;border-radius:8px;font-size:13.5px;text-decoration:none;border:1px solid var(--accent);color:var(--accent);background:#fff;transition:.15s}
.btn:hover{background:var(--accent);color:#fff}
.btn.solid{background:var(--accent);color:#fff}
.btn.solid:hover{background:#1d4ed8}
.sec-title{font-size:19px;margin:34px 0 6px;padding-left:12px;border-left:4px solid var(--accent)}
.sec-desc{margin:0 0 16px;color:var(--sub);font-size:13.5px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:10px;margin:14px 0 8px}
.chip{display:block;padding:12px 14px;background:#fff;border:1px solid var(--line);border-radius:10px;text-decoration:none;color:var(--ink);transition:.15s}
.chip:hover{border-color:var(--accent);box-shadow:0 2px 10px rgba(37,99,235,.09);transform:translateY(-1px)}
.chip b{display:block;font-size:13.5px;margin-bottom:3px}
.chip .no{color:var(--accent);font-weight:600;margin-right:5px}
.chip small{color:var(--sub);font-size:11.5px}
.pdftable td:first-child{white-space:nowrap}
.pdftable .act{white-space:nowrap;font-size:12.5px}
.tag{display:inline-block;padding:1px 7px;border-radius:4px;background:#eef3ff;color:#1e40af;font-size:11px;margin-left:6px;vertical-align:1px}
.note{background:#fffdf5;border:1px solid #f2e2b8;border-radius:8px;padding:12px 16px;margin:18px 0;font-size:13.5px;color:#7c5a13}
@media(max-width:900px){.hero h1.hero-title{font-size:23px}.grid{grid-template-columns:1fr 1fr}}
"""


def load_pdf_rows():
    """读取拆分清单，构造 PDF 行；文件体积用实际值。"""
    rows = []
    if not os.path.exists(CSV_PATH):
        return rows
    with open(CSV_PATH, encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            fname = (r.get('文件名') or '').strip()
            if not fname.lower().endswith('.pdf'):
                continue
            path = os.path.join(ROOT, '分章PDF', fname)
            size_mb = os.path.getsize(path) / 1024 / 1024 if os.path.exists(path) else 0
            rows.append({
                'file': fname,
                'url': '分章PDF/' + quote(fname),
                'title': r.get('完整标题', '') or fname,
                'kind': r.get('类别', '') or '',
                'pages': r.get('页数', '') or '',
                'size': f'{size_mb:.1f} MB' if size_mb else '—',
            })
    return rows


def build_hero():
    return f"""<section class="hero" id="top">
<p class="kicker">考研数学一 · 高等数学</p>
<h1 class="hero-title">张宇《基础 30 讲》高数分册 · 分章复习资料</h1>
<p class="lead">全书 586 页已按「讲」拆分为 25 份独立 PDF，并为 18 讲各建一份按扫描页核验的复习资料。
页码映射关系为 <code>PDF 页 = 书内页 + 6</code>（前置 6 页为封面、前言与目录）。</p>
<div class="stats">
  <div class="stat"><b>18</b><span>讲，另含 6 个附录</span></div>
  <div class="stat"><b>25</b><span>份分章 PDF</span></div>
  <div class="stat"><b>586</b><span>页全覆盖</span></div>
  <div class="stat"><b>数学一</b><span>考纲取舍已标注</span></div>
</div>
<div class="quick">
  <a class="btn solid" href="#chapters">分讲导航</a>
  <a class="btn" href="#pdflist">分章 PDF</a>
  <a class="btn" href="考研数学一复习资料/00_总纲_识别依据与拆分方案.md" target="_blank" rel="noopener">总纲与识别依据</a>
  <a class="btn" href="https://github.com/luckywangyi/kaoyan-math-1">GitHub 仓库</a>
</div>
</section>
<hr />
<h2 class="sec-title" id="chapters">分讲导航</h2>
<p class="sec-desc">点击进入该讲复习资料。每讲均按「教材原始框架 + 核心知识点 / 公式定理 / 典型题型与解题思路 / 复习重点 / 易错点」组织。</p>
<div class="grid">
"""


def build_chips():
    out = []
    for no, name, start, pages in CHAPTERS:
        out.append(
            f'<a class="chip" href="#lec{no}"><b><span class="no">第 {int(no)} 讲</span>{name}</b>'
            f'<small>书内 p{start} · 共 {pages} 页</small></a>'
        )
    return '\n'.join(out) + '\n</div>\n'


def build_pdf_section(rows):
    trs = []
    for r in rows:
        tag = ''
        if '前置页' in r['file']:
            tag = '<span class="tag">前置</span>'
        elif '附录' in r['file']:
            tag = '<span class="tag">附录</span>'
        trs.append(
            f'<tr><td>{r["file"].replace(".pdf", "")}{tag}</td>'
            f'<td>{r["pages"]}</td><td>{r["size"]}</td>'
            f'<td class="act"><a href="{r["url"]}" target="_blank" rel="noopener">在线阅读</a></td></tr>'
        )
    return (
        '<h2 class="sec-title" id="pdflist">分章 PDF（25 份）</h2>\n'
        '<p class="sec-desc">按「讲」拆分，未压缩降采样，原图清晰度保留。点击「在线阅读」直接在浏览器中打开。</p>\n'
        '<table class="pdftable"><thead><tr>'
        '<th>文件</th><th>页数</th><th>体积</th><th>操作</th>'
        '</tr></thead><tbody>\n' + '\n'.join(trs) + '\n</tbody></table>\n'
        '<div class="note">附录 1–6 分别为：图像变换、常用平面图形、常用空间图形、重要公式、'
        '从指数函数到双曲函数、变形技巧，可在对应章节复习时随手查阅。</div>\n<hr />\n'
    )


def main():
    html = open(SRC, encoding='utf-8').read()

    # 1) 公开页面上隐去本地绝对路径
    html = re.sub(
        r'C:\\Users\\[^\s<]*?27张宇基础30讲（高数）\.pdf',
        '…/27张宇基础30讲（高数）.pdf',
        html,
    )

    # 2) 侧栏加“首页”入口
    html = html.replace(
        '<nav id="side"><h3>目录导航</h3>',
        '<nav id="side"><h3>目录导航</h3>\n<a class="lv1" href="#top">首页 · 资料总览</a>\n'
        '<a class="lv2" href="#chapters">分讲导航</a>\n<a class="lv2" href="#pdflist">分章 PDF</a>',
        1,
    )

    # 3) 追加站点样式
    html = html.replace('</style>', EXTRA_CSS + '</style>', 1)

    # 4) 在 <main> 之后插入首屏、卡片、PDF 区
    rows = load_pdf_rows()
    inject = build_hero() + build_chips() + build_pdf_section(rows)
    html = html.replace('<main>', '<main>' + inject, 1)

    # 5) 标题与描述
    html = re.sub(
        r'<title>.*?</title>',
        '<title>考研数学一 · 高数分章复习资料 | 张宇基础30讲拆分</title>',
        html,
        count=1,
        flags=re.S,
    )
    html = html.replace(
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
        '<meta name="description" content="张宇《基础30讲》高数分册 586 页按讲拆分为 25 份 PDF，'
        '并附按扫描页核验的 18 讲考研数学一复习资料。">',
        1,
    )

    open(OUT, 'w', encoding='utf-8').write(html)
    print('已生成:', OUT)
    print('体积: %.1f KB' % (os.path.getsize(OUT) / 1024))
    print('PDF 行数:', len(rows))


if __name__ == '__main__':
    main()
