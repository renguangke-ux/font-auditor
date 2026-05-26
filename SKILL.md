---
name: font-auditor
description: >
  字体版权审查 Skill。当用户需要检查 Word (.docx) 或 PDF 文件中使用了哪些字体、
  这些字体是否收费/需要商业授权时使用。
  触发词：字体审查、字体版权、字体收费、检查字体、字体商用、font audit、font license、
  这个文件用了什么字体、哪些字体需要授权。
agent_created: true
version: "1.0"
---

# 字体审查 Skill (Font Auditor)

## 能力说明

本 Skill 帮助用户审查 `.docx` 或 `.pdf` 文件中使用的全部字体，并对照**字体授权数据库**判断每款字体的商业使用授权情况，最终生成结构化报告。

**覆盖范围**：
- 中文字体：方正、汉仪、华文、微软、苹方、思源、霞鹜、阿里、华为、OPPO 等主流字体
- 英文字体：Adobe、Monotype、Linotype 商业字体及 Google Fonts 免费字体
- 授权状态分类：🔴 商业收费 / 🟢 免费商用 / 🟡 有条件免费 / ⚪ 待核查

---

## 工作流程

### Step 1 — 确认文件路径

用户需提供完整文件路径。若文件路径不明确，**先询问**：
> "请提供要审查的 Word 或 PDF 文件的完整路径，例如 `C:\Users\xxx\文件.docx`"

### Step 2 — 安装依赖（首次运行）

首次使用时需安装 Python 依赖，运行：

```bash
"C:\Users\zyrenguangke\.workbuddy\binaries\python\versions\3.13.12\python.exe" \
  "C:\Users\zyrenguangke\.workbuddy\skills\font-auditor\scripts\install_deps.py"
```

判断是否需要安装：检查 `pdfplumber` 是否已在 venv 中可用：
```bash
"C:\Users\zyrenguangke\.workbuddy\binaries\python\envs\default\Scripts\python.exe" \
  -c "import pdfplumber; print('ok')" 2>&1
```
输出 `ok` 则跳过安装；报 `ModuleNotFoundError` 则运行安装脚本。

### Step 3 — 执行字体提取与审查

```bash
"C:\Users\zyrenguangke\.workbuddy\binaries\python\envs\default\Scripts\python.exe" \
  "C:\Users\zyrenguangke\.workbuddy\skills\font-auditor\scripts\font_auditor.py" \
  "<用户提供的文件路径>" \
  --output "<输出报告路径>.md"
```

**说明**：
- `<用户提供的文件路径>` 替换为实际文件路径，使用引号包裹（路径含空格时尤为重要）
- `--output` 可选；若用户未指定输出位置，默认输出到文件同目录下的 `font_audit_report.md`
- 若仅需在对话中查看，去掉 `--output` 参数，改用 `--json` 获取结构化数据后在对话中渲染

### Step 4 — 展示结果

执行完毕后，**在对话中以表格形式展示**审查结果摘要：

```
## 字体审查结果

文件：xxx.docx
检测字体：N 款

| 状态 | 数量 |
|------|------|
| 🔴 商业收费 | X |
| 🟢 免费商用 | Y |
| ⚪ 待核查   | Z |

### 🔴 商业收费字体（需注意版权）
| 字体名 | 中文名 | 厂商 | 说明 |
...

### 🟢 免费商用字体
...

### ⚪ 待核查字体
...
```

若生成了 Markdown 报告文件，使用 `deliver_attachments` 工具将报告文件发送给用户。

---

## 特殊场景处理

### 场景 A：PDF 提取失败
- 原因：某些 PDF 字体嵌入方式特殊（图片 PDF、加密 PDF）
- 处理：提示用户"该 PDF 可能是扫描版图片或加密文件，无法提取嵌入字体信息"

### 场景 B：字体显示为 subset 名称（如 `ABCDEF+MicrosoftYaHei`）
- 说明：PDF 常对嵌入字体做子集化处理，前缀 6 大写字母是标识符
- 处理：脚本已自动去除前缀，正常匹配

### 场景 C：字体未在数据库中收录（显示"待核查"）
- 处理：告知用户字体名称，建议前往该字体官网或 [字体授权查询参考](#参考资源) 核查

### 场景 D：用户想查询某个具体字体是否收费
- 处理：直接在对话中引用数据库 `references/font_license_db.json` 中的信息，无需运行脚本

---

## 数据库维护说明

字体授权数据库位于：
```
scripts/../references/font_license_db.json
```

字段格式：
```json
"字体名": {
  "license": "paid|free|free_with_conditions|unknown",
  "vendor": "厂商名",
  "note": "说明（授权细节、购买链接等）",
  "chinese_name": "中文名"
}
```

如需添加新字体，可直接编辑 JSON 文件。

---

## 参考资源

- [方正字体授权](https://www.founder.com.cn/font/)
- [汉仪字库授权](https://www.hanyi.com.cn/)
- [Google Fonts](https://fonts.google.com/)
- [Font Squirrel（免费商用字体）](https://www.fontsquirrel.com/)
- [Adobe Fonts](https://fonts.adobe.com/)
- [中文字体商用授权查询汇总](https://www.uisdc.com/font-copyright)
- [字体天下免费商用字体列表](https://www.fonts.net.cn/commercial-free/)

---

## 注意事项

1. **Windows 预装字体**（如微软雅黑、宋体、黑体等）：在 Word/Office 软件内使用通常无需额外授权，但若嵌入到商业出版物、APP 发布包或产品中对外分发，则需要获得额外授权。
2. **macOS 预装字体**（如苹方、华文系列）：仅限在 Apple 生态产品中使用，跨平台商业出版需授权。
3. **"免费商用"的边界**：部分字体免费商用但禁止二次销售字体本身，或限制字体嵌入到 APP/电子书；具体以官网授权条款为准。
4. 本数据库由 AI 整理，可能存在滞后。**商业项目使用前务必以官网最新条款为准**。
