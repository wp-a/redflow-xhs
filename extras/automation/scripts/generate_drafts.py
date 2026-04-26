#!/usr/bin/env python3

import argparse
import random

from common import (
    APPROVED_DIR,
    FAILED_DIR,
    MANUAL_READY_DIR,
    OUTBOX_DIR,
    PENDING_DIR,
    PUBLISHED_DIR,
    REJECTED_DIR,
    ensure_dirs,
    iso_now,
    load_profile,
    now_shanghai,
    write_json,
)


def pick(items, fallback):
    return items if items else fallback


def next_seq(date_code: str) -> int:
    max_seq = 0
    dirs = [
        PENDING_DIR,
        APPROVED_DIR,
        REJECTED_DIR,
        MANUAL_READY_DIR,
        PUBLISHED_DIR,
        FAILED_DIR,
    ]
    for directory in dirs:
        for path in directory.glob(f"xhs-{date_code}-*.json"):
            parts = path.stem.split("-")
            if len(parts) != 4:
                continue
            try:
                seq = int(parts[-1])
            except ValueError:
                continue
            max_seq = max(max_seq, seq)
    return max_seq + 1


def build_post(profile: dict, rng: random.Random):
    brand_name = profile.get("brand_name", "你的产品")
    industry = profile.get("industry", "工具软件")
    target = profile.get("target_audience", "创作者")
    product_name = profile.get("product_name", brand_name)
    positioning = profile.get("positioning", "帮助内容生产提效")

    hooks = pick(
        profile.get("hooks", []),
        ["别再手工拼小红书素材了", "内容生产最怕流程散掉"],
    )
    pain_points = pick(
        profile.get("pain_points", []),
        ["写完文案还要手工排图", "发布前反复整理素材", "封面和正文风格经常不统一"],
    )
    features = pick(
        profile.get("feature_points", []),
        ["把文字直接转成长图卡片", "统一封面和正文主题", "把发布准备流程收成固定步骤"],
    )
    ctas = pick(
        profile.get("cta_templates", []),
        ["先拿一篇旧内容试跑一次，你会很快看到差别。", "建议先从一个稳定栏目开始自动化。"],
    )
    benefit_lines = pick(
        profile.get("benefit_lines", []),
        ["减少重复劳动，把时间留给选题和判断", "先把流程收住，再谈规模化产出"],
    )
    scenarios = pick(
        profile.get("scenarios", []),
        ["日更栏目", "产品宣发", "热点点评"],
    )
    quick_starts = pick(
        profile.get("quick_starts", []),
        ["先整理一个标准 Markdown 模板", "把一条历史内容导入流程试跑", "先建立一个可复用的主题风格"],
    )
    hashtag_pool = pick(
        profile.get("hashtags", []),
        ["小红书运营", "内容自动化", "AI 工作流", "效率工具", "创作工具"],
    )

    hook = rng.choice(hooks)
    pain = rng.choice(pain_points)
    feature = rng.choice(features)
    cta = rng.choice(ctas)
    benefit = rng.choice(benefit_lines)
    scenario = rng.choice(scenarios)
    quick_start = rng.choice(quick_starts)

    title = f"{hook}：{product_name}让我省很多事"
    body = "\n".join(
        [
            hook,
            f"最近做{industry}相关内容时，我最头疼的是：{pain}。",
            f"开始用 {product_name} 后，最有感的一点是：{feature}。",
            f"对{target}来说，这个变化就是：{benefit}。",
            f"定位上它更像 {positioning}，不是把一堆功能生硬堆在一起。",
            f"如果你也在做 {scenario}，建议先从“{quick_start}”开始。",
            cta,
        ]
    )
    cover_text = f"{product_name} 自动化实测"
    hashtags = [f"#{tag}" for tag in hashtag_pool[:6]]
    return {
        "title": title,
        "body": body,
        "cover_text": cover_text,
        "hashtags": hashtags,
    }


def main():
    parser = argparse.ArgumentParser(description="Generate sample Xiaohongshu drafts.")
    parser.add_argument("--count", type=int, default=3, help="Draft count.")
    args = parser.parse_args()

    ensure_dirs()
    profile = load_profile()
    rng = random.Random(now_shanghai().strftime("%Y%m%d"))
    date_code = now_shanghai().strftime("%Y%m%d")
    seq = next_seq(date_code)

    created = []
    for _ in range(max(1, args.count)):
        post = build_post(profile, rng)
        post_id = f"xhs-{date_code}-{seq:03d}"
        seq += 1
        payload = {
            "id": post_id,
            "platform": "xiaohongshu",
            "status": "pending",
            "created_at": iso_now(),
            **post,
        }
        write_json(PENDING_DIR / f"{post_id}.json", payload)
        created.append(payload)

    print(f"created={len(created)}")
    print(f"pending_dir={PENDING_DIR}")
    for item in created:
        print(f"- {item['id']} | {item['title']}")


if __name__ == "__main__":
    main()
