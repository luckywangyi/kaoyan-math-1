from pathlib import Path
import re

import markdown

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "考研数学一复习资料"
RANGES = {
    1: (1, 75), 2: (76, 98), 3: (99, 118), 4: (119, 138), 5: (139, 163),
    6: (164, 185), 7: (186, 194), 8: (195, 229), 9: (230, 262), 10: (263, 281),
    11: (282, 293), 12: (294, 303), 13: (304, 337), 14: (338, 376), 15: (377, 408),
    16: (409, 463), 17: (464, 487), 18: (488, 545),
}
FORBIDDEN_SUMMARY = [
    "## 〇、教材原始框架",
    "## 一、核心知识点",
    "## 二、公式定理",
    "## 三、典型题型与解题思路",
    "## 四、复习重点",
    "## 五、易错点",
    "## 六、配套与自检",
    "识别特征",
    "易错关口",
]

errors = []
for path in sorted(DIR.glob("*.md")):
    data = path.read_bytes()
    if not data.startswith(b"\xef\xbb\xbf"):
        errors.append(f"{path.name}：缺少 UTF-8 BOM，Windows 按 GBK 打开会乱码")
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        errors.append(f"{path.name}：不是合法 UTF-8：{exc}")
        continue
    if "\ufffd" in text:
        errors.append(f"{path.name}：含 Unicode 替换字符")
    if any(ord(char) < 32 and char not in "\n\r\t" for char in text):
        errors.append(f"{path.name}：含异常控制字符")

for n, (lo, hi) in RANGES.items():
    path = next(DIR.glob(f"第{n:02d}讲_*.md"))
    text = path.read_text(encoding="utf-8-sig")
    if "（扫描PDF内容提取）" not in text.splitlines()[0]:
        errors.append(f"第{n}讲：标题未标明扫描PDF内容提取")
    if f"书内页{lo}—{hi}" not in text:
        errors.append(f"第{n}讲：缺少来源页码范围 {lo}—{hi}")
    pages = [int(value) for value in re.findall(r"^## 书内页\s*(\d+)", text, re.M)]
    expected = list(range(lo, hi + 1))
    if pages != expected:
        errors.append(f"第{n}讲：页标题不连续，应有 {lo}—{hi}，实际 {pages}")
    for heading in FORBIDDEN_SUMMARY:
        if heading in text:
            errors.append(f"第{n}讲：仍含概括性总结栏目或措辞 {heading}")
    if re.search(r"待填|TODO|TBD|待补充|留待后续", text, re.I):
        errors.append(f"第{n}讲：仍有占位符")
    if "【原扫描此处无法确认，未补写】" in text:
        errors.append(f"第{n}讲：仍有未确认的扫描内容")
    if len(text.splitlines()) < 65:
        errors.append(f"第{n}讲：正文可能过短（{len(text.splitlines())} 行）")
    refs = re.findall(r"书内(?:页|第)?\s*(\d+)\s*页?(?:\s*[–—-]\s*(\d+))?", text)
    if len(refs) < 3:
        errors.append(f"第{n}讲：书内页码引用过少（{len(refs)}）")
    for a, b in refs:
        start, end = int(a), int(b or a)
        if start < lo or end > hi or start > end:
            errors.append(f"第{n}讲：页码越界 {start}-{end}，应为 {lo}-{hi}")
    frequency_claims = re.findall(r"全讲必考|数一全考|数一本讲全考|几乎每年|分值最重|高频", text)
    if frequency_claims:
        errors.append(f"第{n}讲：出现未经核验的频次表述：{', '.join(sorted(set(frequency_claims)))}")
    if text.count("$$") % 2:
        errors.append(f"第{n}讲：$$ 定界符不成对")
    without_display = text.replace("$$", "")
    if len(re.findall(r"(?<!\\)\$", without_display)) % 2:
        errors.append(f"第{n}讲：$ 定界符不成对")

    html_source = text.replace(r"\{", r"\lbrace{}").replace(r"\}", r"\rbrace{}")
    rendered = markdown.markdown(
        html_source,
        extensions=["tables", "fenced_code", "toc", "sane_lists"],
    )
    broken_braces = re.findall(r"\\(?:left|right)\s*[{}]", rendered)
    if broken_braces:
        errors.append(
            f"第{n}讲：Markdown 转换后有 {len(broken_braces)} 处花括号定界符丢失反斜杠"
        )
    glued_delimiters = re.findall(
        r"\\(?:left|right)\\(?:lbrace|rbrace)[A-Za-z]", html_source
    )
    if glued_delimiters:
        errors.append(
            f"第{n}讲：有 {len(glued_delimiters)} 处花括号定界符与后续字母连写"
        )
    ungrouped_fraction = re.findall(
        r"\\frac\s+[A-Za-z]\s*\\mathrm\s+[A-Za-z]", text
    )
    if ungrouped_fraction:
        errors.append(
            f"第{n}讲：有 {len(ungrouped_fraction)} 处未分组分式使用 \\mathrm 作为分母"
        )

    print(f"第{n:02d}讲：{len(text.splitlines())} 行，{len(pages)} 个书内页标题，{len(refs)} 处页码引用")

if errors:
    print("\n校验失败：")
    print("\n".join(errors))
    raise SystemExit(1)
print("\n18 讲逐页提取结构、来源范围、占位符、频次措辞和公式定界符检查通过。")
