# Automation Extras

这个目录是仓库的“进阶自动化层”，建立在 `redflow` 包之上。

它会调用：

- `python -m redflow.cli render`
- `python -m redflow.publish`

它适合这些场景：
- 你不只是想渲染单条素材，而是要维护一个待发布队列
- 你需要“待审核 -> 手动发布 -> 已发布”的状态流转
- 你想把固定模板内容批量转成小红书草稿并统一渲染

## 目录说明

- `scripts/generate_drafts.py`：根据 `profile.json` 或 `profile.example.json` 生成示例草稿
- `scripts/review_queue.py`：查看各个队列状态
- `scripts/approve_draft.py`：把草稿从 `pending` 移到 `approved` 或 `rejected`
- `scripts/publish_approved.py`：从 `approved` 派发到 `manual_ready` 或 webhook
- `scripts/main_publish.py`：直接处理 `pending` 队列，渲染并按模式发布
- `scripts/mark_manual_published.py`：手动发完后回填状态

## 队列结构

- `data/pending/`：待处理草稿
- `data/approved/`：审核通过，待派发
- `data/rejected/`：审核拒绝
- `data/manual_ready/`：已渲染，等待人工发帖
- `data/published/`：已发布
- `data/failed/`：失败草稿
- `data/outbox/`：人工发布说明包

## 快速开始

先准备环境变量：

```bash
cp env.example.txt .env
```

然后生成一条示例草稿：

```bash
python3 extras/automation/scripts/generate_drafts.py --count 1
python3 extras/automation/scripts/review_queue.py
```

直接走待发布队列：

```bash
python3 extras/automation/scripts/main_publish.py --publish-mode manual
```

这会：
- 从 `data/pending/` 读取 JSON 草稿
- 调用 `python -m redflow.cli render` 渲染图片
- 把结果放进 `data/manual_ready/` 和 `data/outbox/`

如果你确认 Cookie 可用，也可以直接发：

```bash
pip install "redflow-xhs[publish]"
python3 extras/automation/scripts/main_publish.py --publish-mode local
```

## 配置说明

你可以新建 `extras/automation/profile.json` 覆盖示例人设配置：

```bash
cp extras/automation/profile.example.json extras/automation/profile.json
```

这个配置会影响 `generate_drafts.py` 生成的标题、正文、标签和 CTA 风格。

## 说明

这层故意没有把浏览器自动化、评论回复、外部抓热点脚本强耦合进主流程。
原因是这些能力对本地环境和账号状态依赖很重，不适合默认作为开源仓库的稳定入口。

如果你是从仓库源码直接运行，建议先在仓库根目录执行：

```bash
pip install -e ".[publish]"
```
