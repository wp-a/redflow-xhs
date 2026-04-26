<p align="center">
  <h1 align="center">RedFlow-XHS</h1>
  <p align="center">
    面向小红书的 Markdown 内容工作流
    <br />
    Markdown &rarr; 精美卡片图 &rarr; 可选发布辅助
    <br /><br />
    <a href="README.md">English</a> &middot;
    <a href="#快速开始">快速开始</a> &middot;
    <a href="#主题">主题</a>
  </p>
</p>

---

**RedFlow-XHS** 把 Markdown 变成精美的小红书卡片图——并提供可选的发布辅助能力。

和只做渲染的工具不同，RedFlow 聚焦在一条更实用的 **内容工作流**：结构化 Markdown 输入、原生渲染、可复用主题、队列审核、发布辅助和状态追踪。

## 特性

- **9 套内置主题** — Default、Playful Geometric、Neo-Brutalism、Botanical、Professional、Retro、Terminal、Sketch、Editorial Tech
- **4 种分页模式** — `separator`（手动 `---` 分割）、`auto-fit`、`auto-split`、`dynamic`
- **原生渲染** — 纯 Pillow (PIL)，无需浏览器或系统依赖，`pip install` 即可使用
- **CJK 优先** — 完整的中日韩文字支持，智能字体回退
- **自动封面** — 从 YAML front-matter 自动生成封面卡片
- **CLI + Python API** — 命令行或代码中使用
- **自动化层**（可选） — 草稿队列、审核流、人工待发、发布辅助

## 快速开始

```bash
pip install "redflow-xhs @ git+https://github.com/wp-a/redflow-xhs.git"

# 渲染 Markdown 为卡片图
redflow render content.md -o output/ -t terminal

# 查看所有主题
redflow themes
```

Python API：

```python
from redflow.render import render_markdown_file

render_markdown_file(
    "content.md",
    output_dir="output/",
    theme_name="playful-geometric",
    mode="separator",
)
```

## Markdown 格式

```markdown
---
emoji: "🚀"
title: "标题"
subtitle: "副标题"
---

# 第一页

正文内容，支持 **加粗**、*斜体*、`代码`、[链接](url)。

- 无序列表
- 支持 emoji

> 引用块

---

# 第二页

用 `---` 分割不同的卡片。
```

## 主题

| 主题 | 风格 |
|------|------|
| `default` | 简洁、清爽、浅色 |
| `playful-geometric` | 紫粉渐变、活泼 |
| `neo-brutalism` | 红黄撞色、高对比 |
| `botanical` | 绿色、自然感 |
| `professional` | 蓝色、商务 |
| `retro` | 琥珀色、复古 |
| `terminal` | 暗色、绿字黑底、极客 |
| `sketch` | 灰度、手绘感 |
| `editorial-tech` | 深蓝、杂志感 |

## 与其他工具的区别

大多数小红书卡片工具只做"Markdown 转截图"。RedFlow-XHS 不同：

| | 纯渲染工具 | RedFlow-XHS |
|---|---|---|
| 渲染引擎 | 浏览器 (Playwright) | 原生 (Pillow) |
| 安装方式 | npm + 浏览器二进制 | `pip install` |
| 内容组织 | 手动 | 结构化 Markdown 工作流 |
| 发布 | 手动 | 可选发布辅助 |
| 草稿审核 | 无 | 队列 + 审批 |
| 状态追踪 | 无 | 全生命周期 |

## 项目结构

```
redflow-xhs/
├── redflow/              # 核心包（pip install）
│   ├── render.py         # Pillow 卡片渲染器
│   ├── md_parser.py      # Markdown → Block AST
│   ├── themes.py         # 9 套主题定义
│   ├── publish.py        # 小红书发布器
│   └── cli.py            # CLI 入口
├── extras/               # 可选自动化
│   └── automation/       # 草稿队列、审核流、人工发布辅助
├── demos/                # 示例内容和输出
└── pyproject.toml        # 包配置
```

核心层安装后即可使用渲染能力；发布功能和自动化层都是可选扩展。

## 发布到小红书

```bash
pip install "redflow-xhs[publish] @ git+https://github.com/wp-a/redflow-xhs.git"

# 在 .env 中配置 Cookie
echo 'XHS_COOKIE=your_cookie_here' > .env

# 发布
python -m redflow.publish --title "笔记标题" --desc "描述" \
  --images output/cover.png output/card_1.png
```

## 开发

```bash
git clone https://github.com/wp-a/redflow-xhs.git
cd redflow-xhs
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev,fast,publish]"
pytest
```

## License

MIT
