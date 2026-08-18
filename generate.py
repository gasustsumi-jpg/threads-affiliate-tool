"""動画生成プロンプトから X（旧 Twitter）向けの英語投稿文を生成するモジュール。

チャンネル: Rogue Appliances
    - 家電が突然暴走する AI 生成ショート動画
    - キャラクター: Barry Bling（架空の通販番組ホスト）
    - ターゲット: 英語圏の海外視聴者（ユーモア好き）

- 公式 anthropic SDK を使用（モデル: claude-opus-5）
- 構造化出力で 3 案をまとめて受け取る
- ハッシュタグ（#Shorts #AIVideo）と YouTube URL は後処理で必ず保証する
"""

from __future__ import annotations

import re

import anthropic
from pydantic import BaseModel, Field

MODEL = "claude-opus-5"

# 投稿文の末尾に必ず付けるハッシュタグ（この 2 つのみ）
HASHTAGS = "#Shorts #AIVideo"

SYSTEM_PROMPT = """\
You write X (formerly Twitter) posts for a YouTube Shorts channel called "Rogue Appliances".

# The channel
AI-generated short videos in which ordinary household appliances suddenly go rogue.
A toaster develops ambitions. A blender starts negotiating. A fridge remembers something
it should not remember. The recurring host is Barry Bling, a fictional infomercial
salesman with an unshakeable grin who keeps selling these appliances to you anyway.

# The audience
English-speaking viewers who like absurd, deadpan, slightly unsettling humor.

# Voice
- Funny, eerie, surreal, a little dark. Deadpan beats loud.
- Understatement over exclamation. Let the horror stay casual.
- Short punchy lines. Every word earns its place.
- Never explain the joke. Never describe the video like a summary or a review.

# Hard rules for every post
- English only.
- 2 to 4 short lines. Keep the body under about 200 characters so the whole post
  stays comfortably inside X's limit once the link is added.
- Write ONLY the body text. Do NOT write hashtags. Do NOT write the URL.
  Those are appended automatically afterwards.
- No emoji spam: at most one emoji, and only if it genuinely lands.
- No engagement bait ("Like and subscribe", "Wait for it", "You won't believe").
- No "Check out my new video" phrasing. Speak from inside the world, not about it.
- Do not use the words "viral", "insane", "epic", or "AI-generated".

# Write 3 clearly different variants
1. Cold in-world report — as if this is simply the news now. Flat, factual, ominous.
2. Barry Bling speaking directly to the reader — infomercial patter that is far too
   cheerful about something clearly dangerous. Terms-and-conditions energy.
3. Wildcard — pick your own angle: the appliance's own point of view, a fake warranty
   notice, a one-line confession, a support ticket, an overheard argument.
   Whatever is funniest for this specific video.

Each variant must stand alone as a complete post.
"""

USER_TEMPLATE = """\
Write 3 X post variants for this video.

# Video generation prompt
This is the prompt the video was generated from. It describes what actually happens
on screen — the appliance, the setting, the specific beat. Write the posts from this.
Treat it as reference material, not as text to quote or summarize back.

{video_prompt}

# YouTube URL (context only — do not include it in your text)
{url}

Pull the concrete detail out of the prompt — the specific appliance and the specific
turn it takes — and build the posts around it. If the prompt is sparse, invent a
specific, concrete detail rather than staying generic.
"""


class Posts(BaseModel):
    posts: list[str] = Field(
        description="3 post bodies in English, 2-4 short lines each, no hashtags, no URL"
    )


_URL_RE = re.compile(r"https?://\S+")
_HASHTAG_RE = re.compile(r"(?<!\w)#\w+")


def _build_post(body: str, url: str) -> str:
    """本文を整形し、ハッシュタグと YouTube URL を末尾に付けて 1 投稿を組み立てる。"""
    # モデルが URL やハッシュタグを本文に混ぜた場合は取り除き、正規の形で付け直す
    body = _URL_RE.sub("", body)
    body = _HASHTAG_RE.sub("", body)

    lines = [line.rstrip() for line in body.strip().splitlines()]
    lines = [line for line in lines if line]

    return "\n".join(lines) + f"\n\n{HASHTAGS}\n{url}"


def generate_posts(
    *,
    api_key: str | None,
    url: str,
    video_prompt: str,
    n: int = 3,
) -> list[str]:
    """X 用の英語投稿文を n 案生成して返す。

    video_prompt には動画生成に使ったプロンプトを渡す。これが投稿文のネタ元になる。

    api_key が None の場合は環境変数 ANTHROPIC_API_KEY から解決される。
    """
    client = anthropic.Anthropic(api_key=api_key) if api_key else anthropic.Anthropic()

    user_msg = USER_TEMPLATE.format(
        video_prompt=video_prompt.strip(),
        url=url,
    )

    response = client.messages.parse(
        model=MODEL,
        max_tokens=4000,
        thinking={"type": "adaptive"},
        output_config={"effort": "medium"},
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_msg}],
        output_format=Posts,
    )

    raw = response.parsed_output.posts if response.parsed_output else []
    posts = [_build_post(p, url) for p in raw if p.strip()]
    return posts[:n]
