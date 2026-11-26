from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "考研数学一复习资料"
RANGES = {
    1: (1, 75), 2: (76, 98), 3: (99, 118), 4: (119, 138), 5: (139, 163),
    6: (164, 185), 7: (186, 194), 8: (195, 229), 9: (230, 262), 10: (263, 281),
    11: (282, 293), 12: (294, 303), 13: (304, 337), 14: (338, 376), 15: (377, 408),
    16: (409, 463), 17: (464, 487), 18: (488, 545),
}
REQUIRED = [
    "## 〇、教材原始框架",
    "## 一、核心知识点",
    "## 二、公式定理",
    "## 三、典型题型与解题思路",
    "## 四、复习重点",
    "## 五、易错点",
    "## 六、配套与自检",
]

errors = []
for n, (lo, hi) in RANGES.items():
    path = next(DIR.glob(f"第{n:02d}讲_*.md"))
    text = path.read_text(encoding="utf-8")
    for heading in REQUIRED:
        if text.count(heading) != 1:
            errors.append(f"第{n}讲：标题 {heading} 数量={text.count(heading)}")
    if "✅ 正文已按拆分 PDF 填写" not in text:
        errors.append(f"第{n}讲：缺少完成状态")
    if re.search(r"待填|TODO|TBD|待补充|留待后续", text, re.I):
        errors.append(f"第{n}讲：仍有占位符")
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
    print(f"第{n:02d}讲：{len(text.splitlines())} 行，{len(refs)} 处书内页码引用")

if errors:
    print("\n校验失败：")
    print("\n".join(errors))
    raise SystemExit(1)
print("\n18 讲结构、状态、占位符、页码范围和公式定界符检查通过。")
