#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
font_auditor.py - 字体审查脚本
支持 .docx 和 .pdf 文件的字体提取与商业授权检查

用法:
  python font_auditor.py <文件路径> [--output report.md] [--json]
"""

import sys
import os
import json
import argparse
import re
from pathlib import Path


# ─────────────────────────────────────────────
#  字体数据库加载
# ─────────────────────────────────────────────

def load_font_db():
    script_dir = Path(__file__).parent
    db_path = script_dir.parent / "references" / "font_license_db.json"
    if not db_path.exists():
        # 尝试相对路径
        db_path = Path(__file__).parent.parent / "references" / "font_license_db.json"
    if db_path.exists():
        with open(db_path, encoding="utf-8") as f:
            data = json.load(f)
        return data.get("fonts", {})
    return {}


# ─────────────────────────────────────────────
#  字体名模糊匹配
# ─────────────────────────────────────────────

def normalize_font_name(name: str) -> str:
    """统一字体名：去掉粗细修饰词、空格、大小写统一"""
    name = name.strip()
    # 移除常见修饰词
    patterns = [
        r"\b(Bold|Italic|Regular|Light|Medium|Thin|Black|Heavy|"
        r"Condensed|Extended|Narrow|SemiBold|ExtraBold|ExtraLight|"
        r"UltraLight|UltraBold|Normal|Oblique|Mono|SC|TC|CJK|"
        r"Simplified|Traditional|Chinese)\b",
        r"[-_ ]+$",  # 末尾连字符/空格
    ]
    result = name
    for p in patterns:
        result = re.sub(p, "", result, flags=re.IGNORECASE).strip()
    return result.strip(" -_")


def lookup_font(font_name: str, db: dict) -> dict:
    """在数据库中查找字体信息（精确→前缀→模糊）"""
    # 1. 精确匹配
    if font_name in db:
        return db[font_name]
    # 2. 不区分大小写精确
    lower = font_name.lower()
    for k, v in db.items():
        if k.lower() == lower:
            return v
    # 3. 规范化后匹配
    norm = normalize_font_name(font_name)
    if norm and norm in db:
        return db[norm]
    norm_lower = norm.lower()
    for k, v in db.items():
        if normalize_font_name(k).lower() == norm_lower:
            return v
    # 4. 前缀匹配（处理"方正黑体_GBK"等变体）
    for k, v in db.items():
        if norm_lower.startswith(k.lower()) or k.lower().startswith(norm_lower):
            return v
    return None


# ─────────────────────────────────────────────
#  Word (.docx) 字体提取
# ─────────────────────────────────────────────

def extract_fonts_from_docx(filepath: str) -> set:
    """从 .docx 文件提取所有使用的字体名"""
    try:
        import zipfile
        from xml.etree import ElementTree as ET
    except ImportError:
        return set(), "zipfile/ElementTree 不可用"

    fonts = set()
    ns = {
        "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
        "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    }

    try:
        with zipfile.ZipFile(filepath, "r") as z:
            names = z.namelist()

            # 从 word/fontTable.xml 获取字体表（最全）
            if "word/fontTable.xml" in names:
                with z.open("word/fontTable.xml") as f:
                    tree = ET.parse(f)
                    for elem in tree.iter():
                        name_attr = elem.get("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}name")
                        if name_attr:
                            fonts.add(name_attr)

            # 从 document.xml 补充内嵌字体
            for target in ["word/document.xml", "word/styles.xml"]:
                if target in names:
                    with z.open(target) as f:
                        content = f.read().decode("utf-8", errors="ignore")
                    for tag in ["w:rFonts", "w:font"]:
                        pattern = rf'<{tag}[^>]*?w:(?:ascii|hAnsi|eastAsia|cs|name)="([^"]+)"'
                        for m in re.finditer(pattern, content):
                            fonts.add(m.group(1))

        return fonts, None
    except Exception as e:
        return set(), str(e)


# ─────────────────────────────────────────────
#  PDF 字体提取
# ─────────────────────────────────────────────

def extract_fonts_from_pdf(filepath: str) -> tuple:
    """从 PDF 文件提取所有使用的字体名"""
    # 方法 1：pdfplumber / pdfminer
    try:
        import pdfplumber
        fonts = set()
        with pdfplumber.open(filepath) as pdf:
            for page in pdf.pages:
                for char in page.chars:
                    fn = char.get("fontname", "")
                    if fn:
                        fonts.add(fn)
        if fonts:
            return fonts, None
    except ImportError:
        pass
    except Exception as e:
        pass

    # 方法 2：PyMuPDF (fitz)
    try:
        import fitz
        fonts = set()
        doc = fitz.open(filepath)
        for page in doc:
            for block in page.get_text("dict")["blocks"]:
                for line in block.get("lines", []):
                    for span in line.get("spans", []):
                        fn = span.get("font", "")
                        if fn:
                            fonts.add(fn)
        doc.close()
        if fonts:
            return fonts, None
    except ImportError:
        pass
    except Exception as e:
        pass

    # 方法 3：pypdf
    try:
        from pypdf import PdfReader
        fonts = set()
        reader = PdfReader(filepath)
        for page in reader.pages:
            resources = page.get("/Resources", {})
            font_dict = resources.get("/Font", {})
            for font_ref in font_dict.values():
                try:
                    font_obj = font_ref.get_object()
                    base = font_obj.get("/BaseFont", "")
                    if base:
                        fonts.add(str(base).lstrip("/"))
                except Exception:
                    pass
        if fonts:
            return fonts, None
    except ImportError:
        pass
    except Exception as e:
        pass

    # 方法 4：纯正则从二进制流匹配字体名（兜底）
    try:
        with open(filepath, "rb") as f:
            content = f.read().decode("latin-1", errors="ignore")
        fonts = set()
        for m in re.finditer(r"/BaseFont\s*/([A-Za-z0-9+\-_.]+)", content):
            name = m.group(1)
            # 去掉 PDF 字体子集前缀 "ABCDEF+"
            name = re.sub(r"^[A-Z]{6}\+", "", name)
            if name:
                fonts.add(name)
        for m in re.finditer(r"/FontName\s*/([A-Za-z0-9+\-_.]+)", content):
            name = re.sub(r"^[A-Z]{6}\+", "", m.group(1))
            if name:
                fonts.add(name)
        if fonts:
            return fonts, None
    except Exception as e:
        return set(), str(e)

    return set(), "无法解析该 PDF（请安装 pdfplumber 或 PyMuPDF）"


# ─────────────────────────────────────────────
#  主审查逻辑
# ─────────────────────────────────────────────

def audit_fonts(filepath: str) -> dict:
    filepath = os.path.abspath(filepath)
    if not os.path.exists(filepath):
        return {"error": f"文件不存在: {filepath}"}

    ext = Path(filepath).suffix.lower()
    fonts = set()
    extract_error = None

    if ext == ".docx":
        fonts, extract_error = extract_fonts_from_docx(filepath)
    elif ext == ".pdf":
        fonts, extract_error = extract_fonts_from_pdf(filepath)
    else:
        return {"error": f"不支持的文件类型 '{ext}'，仅支持 .docx 和 .pdf"}

    db = load_font_db()

    results = []
    paid_count = 0
    free_count = 0
    unknown_count = 0

    for font in sorted(fonts):
        if not font.strip():
            continue
        info = lookup_font(font, db)
        if info:
            license_type = info.get("license", "unknown")
            entry = {
                "font": font,
                "license": license_type,
                "vendor": info.get("vendor", "-"),
                "note": info.get("note", "-"),
                "chinese_name": info.get("chinese_name", font),
                "in_db": True,
            }
            if license_type == "paid":
                paid_count += 1
            elif license_type == "free":
                free_count += 1
            else:
                unknown_count += 1
        else:
            entry = {
                "font": font,
                "license": "unknown",
                "vendor": "未知",
                "note": "数据库中无此字体，请手动核查",
                "chinese_name": font,
                "in_db": False,
            }
            unknown_count += 1
        results.append(entry)

    return {
        "file": filepath,
        "file_type": ext,
        "total_fonts": len(results),
        "paid_count": paid_count,
        "free_count": free_count,
        "unknown_count": unknown_count,
        "extract_error": extract_error,
        "fonts": results,
    }


# ─────────────────────────────────────────────
#  报告渲染
# ─────────────────────────────────────────────

ICON = {"paid": "🔴", "free": "🟢", "free_with_conditions": "🟡", "unknown": "⚪"}
LABEL = {"paid": "商业收费", "free": "免费商用", "free_with_conditions": "有条件免费", "unknown": "待核查"}


def render_markdown_report(result: dict) -> str:
    if "error" in result:
        return f"# 字体审查报告\n\n**错误**: {result['error']}\n"

    lines = [
        "# 字体审查报告",
        "",
        f"**文件**: `{result['file']}`",
        f"**类型**: {result['file_type'].upper()}",
        f"**检测字体数**: {result['total_fonts']}",
        "",
        "## 汇总",
        "",
        f"| 状态 | 数量 |",
        f"|------|------|",
        f"| 🔴 商业收费 | {result['paid_count']} |",
        f"| 🟢 免费商用 | {result['free_count']} |",
        f"| ⚪ 待核查 | {result['unknown_count']} |",
        "",
    ]

    if result.get("extract_error"):
        lines += [f"> ⚠️ 提取过程有警告: {result['extract_error']}", ""]

    # 按授权状态分组展示
    for status in ["paid", "free", "free_with_conditions", "unknown"]:
        group = [f for f in result["fonts"] if f["license"] == status]
        if not group:
            continue
        icon = ICON.get(status, "⚪")
        label = LABEL.get(status, status)
        lines.append(f"## {icon} {label} ({len(group)} 款)")
        lines.append("")
        lines.append("| 字体名 | 中文名 | 厂商 | 说明 |")
        lines.append("|--------|--------|------|------|")
        for f in group:
            lines.append(f"| `{f['font']}` | {f['chinese_name']} | {f['vendor']} | {f['note']} |")
        lines.append("")

    lines += [
        "---",
        "",
        "> **免责声明**: 本报告基于公开信息整理，字体授权条款可能随时变更，建议在商业使用前以各字体官网最新授权条款为准。",
        "",
    ]
    return "\n".join(lines)


def render_console_report(result: dict):
    if "error" in result:
        print(f"[错误] {result['error']}")
        return

    print("=" * 60)
    print("字体审查报告")
    print("=" * 60)
    print(f"文件: {result['file']}")
    print(f"检测字体: {result['total_fonts']} 款")
    print(f"  🔴 商业收费: {result['paid_count']}")
    print(f"  🟢 免费商用: {result['free_count']}")
    print(f"  ⚪ 待核查:   {result['unknown_count']}")
    print()

    for status in ["paid", "unknown", "free", "free_with_conditions"]:
        group = [f for f in result["fonts"] if f["license"] == status]
        if not group:
            continue
        icon = ICON.get(status, "⚪")
        label = LABEL.get(status, status)
        print(f"{icon} {label} ({len(group)} 款)")
        for f in group:
            marker = "" if f["in_db"] else " [未收录]"
            print(f"  • {f['font']}{marker}")
            print(f"    厂商: {f['vendor']}  |  {f['note']}")
        print()

    if result.get("extract_error"):
        print(f"⚠️  提取警告: {result['extract_error']}")


# ─────────────────────────────────────────────
#  CLI 入口
# ─────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="字体审查工具 - 检查 Word/PDF 文件中的字体授权情况"
    )
    parser.add_argument("file", help="要审查的 .docx 或 .pdf 文件路径")
    parser.add_argument("--output", "-o", help="将报告保存为 Markdown 文件")
    parser.add_argument("--json", action="store_true", help="以 JSON 格式输出原始数据")
    args = parser.parse_args()

    result = audit_fonts(args.file)

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return

    if args.output:
        report_md = render_markdown_report(result)
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(report_md)
        print(f"报告已保存: {args.output}")
        render_console_report(result)
    else:
        render_console_report(result)
        if "error" not in result:
            print("提示: 使用 --output report.md 可生成完整 Markdown 报告")


if __name__ == "__main__":
    main()
