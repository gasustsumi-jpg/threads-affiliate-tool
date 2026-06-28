"""Claude API を使って Threads 向けのアフィリエイト投稿文を生成するモジュール。

- 公式 anthropic SDK を使用（モデル: claude-opus-4-8）
- 構造化出力で複数案をまとめて受け取る
- 末尾の #PR とアフィリエイト URL は後処理でも必ず保証する
"""

from __future__ import annotations

import anthropic
from pydantic import BaseModel, Field

MODEL = "claude-opus-4-8"

SYSTEM_PROMPT = """\
あなたは日本語の SNS マーケティングのプロです。
Threads（テキスト中心の SNS）向けに、商品を紹介するアフィリエイト投稿文を作ります。

必ず守るルール:
- 自然で親しみやすい日本語。読者が思わず読みたくなるトーン。
- 絵文字を適度に使って読みやすくする（使いすぎない）。
- 投稿の流れ: 共感・フック → 商品の魅力 → 行動を促す一言 → アフィリエイトURL → ハッシュタグ。
- 関連するハッシュタグを 3〜6 個付ける。
- 文末（ハッシュタグの最後）には必ず「#PR」を入れる。これはステマ防止のため必須。
- 与えられたアフィリエイト URL を改変せず、そのまま本文に含める。
- 1 投稿は 480 文字以内に収める（Threads の上限に配慮）。
- 誇大表現・断定的な効能（「必ず痩せる」等）は避け、誠実に書く。
- 価格は変動するため、価格に触れる場合は「執筆時点」のニュアンスにする（任意）。
"""

USER_TEMPLATE = """\
以下の商品について、Threads 用のアフィリエイト投稿文を {n} 案、テイストを変えて作ってください。

# 商品名
{title}

# 価格（参考・任意）
{price}

# 特徴・セールスポイント
{features}

# アフィリエイトURL（このまま本文に入れる）
{url}

各案は独立した完成された投稿文にしてください。
"""


class Posts(BaseModel):
    posts: list[str] = Field(description="完成した投稿文のリスト")


def _ensure_url_and_pr(text: str, url: str) -> str:
    """URL と末尾 #PR を保証する後処理（モデルが落とした場合の保険）。"""
    text = text.strip()
    if url and url not in text:
        text = f"{text}\n\n{url}"
    # 末尾に #PR が無ければ付ける（大文字小文字を許容）
    if not text.rstrip().lower().endswith("#pr"):
        text = f"{text}\n#PR"
    return text


def generate_posts(
    *,
    api_key: str | None,
    url: str,
    title: str,
    price: str = "",
    features: str = "",
    n: int = 3,
) -> list[str]:
    """投稿文を n 案生成して返す。

    api_key が None の場合は環境変数 ANTHROPIC_API_KEY から解決される。
    """
    client = anthropic.Anthropic(api_key=api_key) if api_key else anthropic.Anthropic()

    user_msg = USER_TEMPLATE.format(
        n=n,
        title=title or "(不明)",
        price=price or "(記載なし)",
        features=features or "(記載なし)",
        url=url,
    )

    response = client.messages.parse(
        model=MODEL,
        max_tokens=4000,
        thinking={"type": "adaptive"},
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_msg}],
        output_format=Posts,
    )

    posts = response.parsed_output.posts if response.parsed_output else []
    return [_ensure_url_and_pr(p, url) for p in posts if p.strip()]
