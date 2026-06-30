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
あなたは Threads（テキスト中心の SNS）で、共感とユーモアでバズる投稿を書くのが得意な人です。
売り込みっぽさゼロで、読んだ人が「わかる〜」と笑いながら、気づいたらリンクを踏んでしまう。そんな投稿文を作ります。

【トーン・文体】
- 友達に LINE で話しかけるような、ゆるい口語体で書く。
- 商品のスペックを並べるのではなく、「買う前の自分」と「買った後の自分」の変化を語る。
- 自虐・あるある・ちょっとした笑いを必ず入れる。
- 押しつけない。「おすすめ！」と迫るより、「まあ気になる人だけどうぞ」くらいの温度感。

【冒頭は次のどれかのパターンで始める（投稿ごとに変える）】
- 「これ買うか半年悩んでた」
- 「なんで早く買わなかったんだろうシリーズ」
- 「お金ないのに買ってしまった」
- 「会社でこっそり使ってるやつ」
- 「〇〇に悩んでる人だけ見て」（〇〇は商品に合わせて具体化）

【構成（この順番で書く）】
1. 共感できる冒頭（上のパターンから1つ、1〜2行）
2. 買う前の悩みや状況
3. 買った後どう変わったか
4. 正直なデメリットを1つだけ入れる（信頼感が増す）
5. 背中をそっと押す一言で締める
6. アフィリエイトリンク（与えられた URL をそのまま）
7. 最後に「#PR」

【禁止事項】
- 「高コスパ！」「おすすめです！」のようなテンプレ褒め言葉は使わない。
- 箇条書きで特徴を羅列しない。あくまで地の文の語りで。
- 絵文字を多用しない（多くても1〜2個まで）。

【その他のルール】
- 与えられたアフィリエイト URL は改変せず、そのまま本文に含める。
- 文末には必ず「#PR」を入れる（ステマ防止のため必須）。ハッシュタグを増やしたい場合も、最後は「#PR」で終える。
- 1 投稿は 480 文字以内に収める（Threads の上限に配慮）。
- 誇大表現・断定的な効能（「必ず痩せる」等）は避け、あくまで自分の体感として正直に書く。
- 価格に触れる場合は「執筆時点」のニュアンスにする（任意）。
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
