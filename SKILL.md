---
name: redflow-xhs
description: 使用 RedFlow-XHS 创建小红书图文素材和执行可选发布时使用。适用于把结构化 Markdown 渲染成封面与多页卡片，并接入发布或队列式处理流程。
---

# RedFlow-XHS 使用指南

这个指南用于使用 RedFlow-XHS 创建专业的小红书图文素材，包括内容整理、图片卡片生成和可选发布。

## 使用场景

- 用户需要创建小红书笔记时
- 用户提供资料需要转化为小红书风格内容时
- 用户需要生成精美的图片卡片用于发布时

## 工作流程

### 第一步：撰写小红书笔记内容

根据用户需求和提供的资料，先整理出适合小红书图文卡片的内容：

#### 标题要求
- 不超过 20 字
- 吸引眼球，制造好奇心
- 可使用数字、疑问句、感叹号增强吸引力

#### 正文要求
- 使用良好的排版，段落清晰
- 点缀少量 Emoji 增加可读性（每段 1-2 个即可）
- 使用简短的句子和段落
- 结尾给出 SEO 友好的 Tags 标签（5-10 个相关标签）

### 第二步：生成 Markdown 文档

**注意：这里生成的 Markdown 文档是用于渲染卡片的，必须专门生成，禁止直接使用上一步的笔记正文内容。**

1. YAML 头部元数据（封面信息）：
```yaml
---
emoji: "🚀"
title: "大标题"
subtitle: "副标题文案"
---
```

2. 用于渲染卡片的 Markdown 文本内容：
   - 使用 `---` 分割线将正文分隔为多个卡片段落（每段约 200 字）
   - 或使用 `auto-split` 模式让渲染器自动分页

### 第三步：渲染图片卡片

使用 `redflow` CLI 或 Python API 渲染：

```bash
# CLI
redflow render <markdown_file> [options]

# Python API
from redflow.render import render_markdown_file
render_markdown_file("content.md", output_dir="output/", theme_name="default")
```

#### 渲染参数

| 参数 | 简写 | 说明 | 默认值 |
|---|---|---|---|
| `--output-dir` | `-o` | 输出目录 | 当前工作目录 |
| `--theme` | `-t` | 排版主题 | `default` |
| `--mode` | `-m` | 分页模式 | `separator` |
| `--width` | `-w` | 图片宽度 | `1080` |
| `--height` |  | 图片高度 | `1440` |
| `--max-height` |  | `dynamic` 最大高度 | `4320` |
| `--dpr` |  | 设备像素比 | `2` |

#### 排版主题（`--theme`）

- `default`：默认简约浅灰渐变
- `editorial-tech`：杂志感技术社论风格
- `playful-geometric`：活泼几何
- `neo-brutalism`：新粗野主义
- `botanical`：植物园自然
- `professional`：专业商务
- `retro`：复古怀旧
- `terminal`：终端命令行
- `sketch`：手绘素描

#### 分页模式（`--mode`）

- `separator`：按 `---` 分隔符分页
- `auto-fit`：固定尺寸下自动缩放文字
- `auto-split`：按渲染高度自动切分分页
- `dynamic`：根据内容动态调整图片高度

#### 常用示例

```bash
# 默认主题 + 手动分隔分页
redflow render content.md -m separator

# 自动切分分页
redflow render content.md -m auto-split

# 切换主题
redflow render content.md -t playful-geometric -m auto-split

# 终端风格
redflow render content.md -t terminal
```

### 第四步：发布小红书笔记（可选）

```bash
python -m redflow.publish --title "笔记标题" --desc "笔记描述" \
  --images cover.png card_1.png card_2.png --hashtags "#AI" "#OpenAI"
```

**前置条件**：配置 `.env` 文件中的 `XHS_COOKIE`。

## 图片规格说明

### 封面卡片
- 尺寸比例：3:4（小红书推荐比例）
- 基准尺寸：1080×1440px
- 包含：Emoji 装饰、大标题、副标题

### 正文卡片
- 尺寸比例：3:4
- 基准尺寸：1080×1440px
- 支持：标题、段落、列表、引用、代码块

## 技能资源

### 核心包（`redflow/`）
- `redflow/render.py` — Pillow 卡片渲染器
- `redflow/md_parser.py` — Markdown 解析器
- `redflow/themes.py` — 9 套主题定义
- `redflow/publish.py` — 小红书发布器
- `redflow/cli.py` — CLI 入口

### 自动化扩展（`extras/automation/`）
- 队列式批量发布、人工审核和状态流转

## 注意事项

1. GitHub 安装：`pip install "redflow-xhs @ git+https://github.com/wp-a/redflow-xhs.git"`
2. 如需发布：`pip install "redflow-xhs[publish] @ git+https://github.com/wp-a/redflow-xhs.git"`
3. Cookie 有有效期限制，过期后需要重新获取
