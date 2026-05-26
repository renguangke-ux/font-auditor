# 字体版权审查 Skill (font-auditor)

审查 Word (.docx) 和 PDF 文件中使用的字体，判断是否涉及商业收费，生成审查报告。

## 功能

- 提取 Word / PDF 文件中所有使用的字体
- 对照内置字体授权数据库（145 款），判断是否免费商用
- 对于未入库字体，尝试联网搜索其版权信息
- 输出 Markdown 格式审查报告

## 安装

本 Skill 已内置在 WorkBuddy 技能系统中，无需额外安装。

如需手动放置：

1. 将 `font-auditor/` 目录放入 `~/.workbuddy/skills/`（用户级）或 `{workspace}/.workbuddy/skills/`（项目级）
2. WorkBuddy 会自动发现并加载

### 依赖安装

首次使用时，Skill 会自动安装 Python 依赖：

```bash
pip install python-docx pdfplumber pymupdf pypdf
```

## 使用

直接在对话中向 WorkBuddy 发送指令，提供文件路径即可：

```
帮我审查一下 D:\文档\合同.docx 的字体版权
```

```
检查这个 PDF 有没有用到收费字体：C:\Users\...\报告.pdf
```

### 支持的格式

| 格式 | 提取方式 |
|------|----------|
| `.docx` | fontTable.xml + styles.xml 解析 |
| `.pdf` | pdfplumber → PyMuPDF → pypdf → 正则兜底 |

### 审查报告范例

```markdown
## 字体版权审查报告

**文件**: 合同.docx  | **时间**: 2026-05-26

| 字体名称 | 状态 | 厂商 | 说明 |
|----------|------|------|------|
| 微软雅黑 | 🔴 收费 | 北大方正/Microsoft | 仅限MS产品，商业发布需授权 |
| 宋体 | 🔴 收费 | 中易电子/Microsoft | 商业出版需授权 |
| 思源黑体 | 🟢 免费 | Adobe/Google | SIL OFL，可商用 |

### 风险等级
- 🔴 **高风险**: 2 款字体需商业授权
- 🟢 **安全**: 1 款字体可免费商用
```

## 升级

### 更新字体数据库

数据库文件位于 `references/font_license_db.json`，可直接编辑补充新字体条目，格式如下：

```json
{
  "字体名称": {
    "license": "paid | free | free_with_conditions | unknown",
    "vendor": "厂商名",
    "note": "授权说明",
    "chinese_name": "中文名"
  }
}
```

### 更新审查脚本

`scripts/font_auditor.py` 负责字体提取和报告生成。如需增强提取能力（例如支持更多文件格式），直接修改该脚本即可。

## 已入库字体清单（145 款）

### 🔴 商业收费字体（76 款）

#### 西文商业字体（34 款）

| 字体名 | 厂商 | 说明 |
|--------|------|------|
| Arial | Monotype | 随Windows预装但商业印刷需授权 |
| Times New Roman | Monotype | 随Windows预装但商业印刷需授权 |
| Helvetica | Linotype/Monotype | 需购买授权 |
| Calibri | Microsoft | 仅限Microsoft产品使用，商业发布需授权 |
| Cambria | Microsoft | 仅限Microsoft产品使用，商业发布需授权 |
| Consolas | Microsoft | 仅限Microsoft产品使用 |
| Gill Sans | Monotype | 需购买授权 |
| Futura | Bauer Types | 需购买授权 |
| Garamond | multiple vendors | 多家变体均需授权 |
| Myriad Pro | Adobe | 需Adobe授权 |
| Minion Pro | Adobe | 需Adobe授权 |
| Gotham | Hoefler&Co | 需购买授权，价格较高 |
| Proxima Nova | Mark Simonson | 需购买授权 |
| Brandon Grotesque | HVD Fonts | 需购买授权 |
| Frutiger | Linotype | 需购买授权 |
| DIN | FontFont | 需购买授权 |
| Avenir | Linotype | 需购买授权 |
| Trajan | Adobe | 需Adobe授权 |
| Palatino | Linotype | Palatino Linotype随Win预装但商业需授权 |
| Verdana | Microsoft | 随Win预装但商业发布需授权 |
| Georgia | Microsoft | 随Win预装但商业发布需授权 |
| Tahoma | Microsoft | 随Win预装但商业发布需授权 |
| Trebuchet MS | Microsoft | 随Win预装但商业发布需授权 |
| Courier New | Monotype | 商业印刷需授权 |
| Impact | Monotype | 商业印刷需授权 |
| Franklin Gothic | ITC/Monotype | 需购买授权 |
| Baskerville | multiple vendors | 需购买授权 |
| Bodoni | ITC/Monotype | 需购买授权 |
| Century Gothic | Monotype | 需购买授权 |
| Comic Sans MS | Microsoft | 商业发布需授权 |
| Zapf Chancery | ITC | 需购买授权 |
| Optima | Linotype | 需购买授权 |
| Univers | Linotype | 需购买授权 |
| Rockwell | Monotype | 需购买授权 |

#### Windows 中文字体（10 款）

| 字体名 | 厂商 | 说明 |
|--------|------|------|
| 微软雅黑 | 北大方正/Microsoft | 仅限MS产品，商业第三方发布需授权 |
| MicrosoftYaHei | 北大方正/Microsoft | 同上（英文变体名） |
| Microsoft YaHei | 北大方正/Microsoft | 同上 |
| Microsoft YaHei UI | 北大方正/Microsoft | 同上 |
| 微软正黑体 | 微软 | 仅限MS产品使用（繁体） |
| Microsoft JhengHei | 微软 | 同上（英文名） |
| 宋体 / SimSun | 中易电子/Microsoft | 商业出版需授权 |
| 黑体 / SimHei | 中易电子/Microsoft | 商业出版需授权 |
| 楷体 / KaiTi | 中易电子/Microsoft | 商业出版需授权 |
| 仿宋 / FangSong | 中易电子/Microsoft | 商业出版需授权 |

#### 方正字体（12 款）

| 字体名 | 说明 |
|--------|------|
| 方正黑体 | 商业使用需购买方正授权 |
| 方正书宋 | 商业使用需购买方正授权 |
| 方正仿宋 | 商业使用需购买方正授权 |
| 方正楷体 | 商业使用需购买方正授权 |
| 方正综艺体 | 商业使用需购买方正授权 |
| 方正隶书 | 商业使用需购买方正授权 |
| 方正魏碑 | 商业使用需购买方正授权 |
| 方正行楷 | 商业使用需购买方正授权 |
| 方正宋黑 | 商业使用需购买方正授权 |
| 方正特雅宋 | 商业使用需购买方正授权 |
| 方正兰亭 | 方正兰亭系列需购买授权 |
| 方正标雅宋 | 商业使用需购买方正授权 |

#### 汉仪字体（6 款）

| 字体名 | 说明 |
|--------|------|
| 汉仪黑体 | 商业使用需购买汉仪授权 |
| 汉仪书宋 | 商业使用需购买汉仪授权 |
| 汉仪楷体 | 商业使用需购买汉仪授权 |
| 汉仪仿宋 | 商业使用需购买汉仪授权 |
| 汉仪综艺 | 商业使用需购买汉仪授权 |
| 汉仪旗黑 | 商业使用需购买汉仪授权 |

#### 华文字体（9 款）

| 字体名 | 说明 |
|--------|------|
| 华文细黑 | macOS预装版仅限macOS生态，商业需授权 |
| 华文中宋 | 商业使用需购买授权 |
| 华文仿宋 | 商业使用需购买授权 |
| 华文楷体 | 商业使用需购买授权 |
| 华文宋体 | 商业使用需购买授权 |
| 华文黑体 | 商业使用需购买授权 |
| 华文琥珀 | 商业使用需购买授权 |
| 华文隶书 | 商业使用需购买授权 |
| 华文彩云 | 商业使用需购买授权 |

#### 其他商业中文字体（5 款）

| 字体名 | 厂商 | 说明 |
|--------|------|------|
| 文鼎细圆 | 文鼎科技 | 商业使用需购买授权 |
| 文鼎中宋 | 文鼎科技 | 商业使用需购买授权 |
| 华康黑体 | 华康字型 | 商业使用需购买授权 |
| 华康圆体 | 华康字型 | 商业使用需购买授权 |
| 苹方 / PingFang SC / PingFang TC | Apple/威锋数码 | 仅限Apple平台，第三方商业需授权 |

---

### 🟢 免费可商用字体（69 款）

#### 思源字体系列（6 款）

| 字体名 | 协议 | 厂商 |
|--------|------|------|
| 思源黑体 | SIL OFL | Adobe/Google |
| Source Han Sans | SIL OFL | Adobe/Google |
| Noto Sans CJK SC | SIL OFL | Google/Adobe |
| 思源宋体 | SIL OFL | Adobe/Google |
| Source Han Serif | SIL OFL | Adobe/Google |
| Noto Serif CJK SC | SIL OFL | Google/Adobe |

#### Google Fonts 精选（23 款）

| 字体名 | 协议 | 说明 |
|--------|------|------|
| Roboto | Apache 2.0 | Android 默认字体 |
| Open Sans | Apache 2.0 | 广泛使用的人文无衬线 |
| Lato | SIL OFL | 温暖的无衬线字体 |
| Montserrat | SIL OFL | 几何风格无衬线 |
| Raleway | SIL OFL | 优雅无衬线 |
| Oswald | SIL OFL | 紧凑无衬线 |
| Source Sans Pro | SIL OFL | Adobe首款开源无衬线 |
| Source Code Pro | SIL OFL | 等宽编程字体 |
| Ubuntu | Ubuntu Font License | Ubuntu系统默认字体 |
| Noto Sans | SIL OFL | Google泛Unicode字体 |
| Noto Serif | SIL OFL | Google泛Unicode衬线体 |
| Merriweather | SIL OFL | 屏幕阅读友好衬线 |
| Playfair Display | SIL OFL | 高端时尚衬线 |
| PT Sans | SIL OFL | ParaType出品的无衬线 |
| PT Serif | SIL OFL | ParaType出品的衬线体 |
| Nunito | SIL OFL | 圆润无衬线 |
| Poppins | SIL OFL | 几何无衬线 |
| Inter | SIL OFL | 现代UI字体 |
| DM Sans | SIL OFL | 几何无衬线 |
| Plus Jakarta Sans | SIL OFL | Jakarta风格无衬线 |
| Work Sans | SIL OFL | 可读性好的无衬线 |
| EB Garamond | SIL OFL | Garamond免费替代 |
| Crimson Text | SIL OFL | Garamond风格衬线 |

#### Mozilla / IBM / JetBrains（4 款）

| 字体名 | 协议 | 说明 |
|--------|------|------|
| Fira Sans | SIL OFL | Firefox OS默认字体 |
| Fira Code | SIL OFL | 带连字的编程字体 |
| IBM Plex Sans | SIL OFL | IBM开源无衬线 |
| IBM Plex Mono | SIL OFL | IBM开源等宽字体 |

#### 其他西文免费字体（8 款）

| 字体名 | 协议 | 说明 |
|--------|------|------|
| JetBrains Mono | SIL OFL | JetBrains编程字体 |
| Hack | MIT/Bitstream Vera | 编程字体 |
| Inconsolata | SIL OFL | Levien无衬线等宽 |
| DejaVu Sans | 自由授权 | Bitstream Vera扩展 |
| Liberation Sans | SIL OFL | Arial兼容替代 |
| Liberation Serif | SIL OFL | Times New Roman替代 |
| Linux Libertine | GPL/OFL | 通用衬线 |
| Gentium | SIL OFL | SIL国际出品 |

#### 国产免费商用字体（17 款）

| 字体名 | 厂商 | 协议 |
|--------|------|------|
| 霞鹜文楷 / LXGW WenKai | 霞鹜 | SIL OFL |
| 阿里巴巴普惠体 | 阿里巴巴 | 免费商用 |
| 钉钉进步体 | 阿里/钉钉 | 免费商用 |
| 鸿蒙黑体 / HarmonyOS Sans | 华为 | SIL OFL |
| MiSans | 小米 | 免费商用（限小米生态） |
| 小米兰亭 | 小米 | 免费商用（限小米生态） |
| OPPOSans | OPPO | 免费商用 |
| 得意黑 / Smiley Sans | ooooohmygosh | SIL OFL |
| 站酷庆科黄油体 | 站酷 | 免费商用 |
| 站酷快乐体 | 站酷 | 免费商用 |
| 站酷文艺体 | 站酷 | 免费商用 |
| 站酷酷黑体 | 站酷 | 免费商用 |
| 站酷高端黑 | 站酷 | 免费商用 |
| 包图小白体 | 包图网 | 免费商用 |
| 优设标题黑 | 优设网 | 免费商用 |
| 方正免费字体 | 方正 | 方正部分免费商用 |

#### 其他免费字体（11 款）

| 字体名 | 协议 | 厂商 |
|--------|------|------|
| Libre Baskerville | SIL OFL | Google/Pablo Impallari |
| Libre Franklin | SIL OFL | Google/Pablo Impallari |

- - -

### 📊 汇总

| 类别 | 数量 |
|------|------|
| 🔴 商业收费 | 76 款 |
| 🟢 免费可商用 | 69 款 |
| **合计** | **145 款** |

## 文件结构

```
font-auditor/
├── README.md                      # 本文件
├── SKILL.md                       # Skill 定义（WorkBuddy加载入口）
├── scripts/
│   ├── font_auditor.py            # 主脚本：字体提取 + 报告生成
│   └── install_deps.py            # 依赖安装
├── references/
│   └── font_license_db.json       # 字体授权数据库
└── assets/                        # 预留：静态资源目录
```

## 免责声明

字体授权信息基于公开渠道整理，仅供参考。在商业场景中使用任何字体前，建议向字体厂商确认最新授权条款。本工具不构成法律建议。
