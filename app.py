"""Rogue Appliances 用 X（英語）投稿文ジェネレーター（Streamlit アプリ）。

YouTube の URL と動画生成プロンプトを入れると、X 向けの英語投稿文を 3 案生成します。

使い方:
    streamlit run app.py
"""

from __future__ import annotations

import os
import re

import streamlit as st

from generate import HASHTAGS, generate_posts

st.set_page_config(page_title="Rogue Appliances — X Post Generator", page_icon="🔌")

st.title("🔌 Rogue Appliances — X 投稿文ジェネレーター")
st.caption(
    "YouTube の URL と動画生成プロンプトから、X（旧 Twitter）用の英語投稿文を 3 案つくります。"
)

# --- API キー（環境変数から読む） ---
API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")

with st.sidebar:
    st.header("チャンネル設定")
    st.markdown(
        """
**Rogue Appliances**

- 家電が突然暴走する AI 生成ショート動画
- ホスト: **Barry Bling**（架空の通販番組ホスト）
- ターゲット: 英語圏・ユーモア好き
- トーン: ユーモア／不穏／シュール／少しダーク
        """
    )
    st.divider()
    if API_KEY:
        st.success("環境変数 `ANTHROPIC_API_KEY` を使用します。")
    else:
        st.error("環境変数 `ANTHROPIC_API_KEY` が未設定です。")
        st.code('$env:ANTHROPIC_API_KEY = "sk-ant-..."', language="powershell")

# --- YouTube URL の簡易チェック ---
_YOUTUBE_RE = re.compile(
    r"^https?://"
    r"(?:(?:www\.|m\.)?youtube\.com/(?:watch\?\S*v=|shorts/|live/|embed/)"
    r"|youtu\.be/)"
    r"[\w-]{11}",
    re.IGNORECASE,
)

# X は URL を一律 23 文字として数える
URL_WEIGHT = 23
X_LIMIT = 280


def x_length(post: str, url: str) -> int:
    """X 上での見かけの文字数（URL は 23 文字換算）。"""
    return len(post.replace(url, "")) + URL_WEIGHT


# --- 1) 入力 ---
st.subheader("1. 動画の情報を入力")

url = st.text_input(
    "YouTube URL",
    placeholder="https://www.youtube.com/shorts/XXXXXXXXXXX",
    help="投稿文にはこの URL がそのまま入ります（加工しません）。",
)
video_prompt = st.text_area(
    "Video generation prompt",
    placeholder="Barry Bling presents a toaster that has developed a fear of bread.",
    height=140,
    help="動画生成に使ったプロンプト。この内容から投稿文のネタを作ります。",
)

url = url.strip()
video_prompt = video_prompt.strip()

if url and not _YOUTUBE_RE.match(url):
    st.warning("YouTube の URL に見えません。念のため確認してください（そのまま続行もできます）。")

# --- 2) 生成 ---
st.subheader("2. 投稿文を生成")

if st.button("投稿文を生成 🚀", type="primary", use_container_width=True):
    if not url:
        st.warning("YouTube の URL を入力してください。")
    elif not video_prompt:
        st.warning("Video generation prompt を入力してください。")
    elif not API_KEY:
        st.error("環境変数 ANTHROPIC_API_KEY が設定されていません。")
    else:
        try:
            with st.spinner("Claude が投稿文を作成中..."):
                posts = generate_posts(
                    api_key=API_KEY,
                    url=url,
                    video_prompt=video_prompt,
                    n=3,
                )
        except Exception as e:  # noqa: BLE001 - UI 上でエラーを見せる
            st.error(f"生成に失敗しました: {e}")
            posts = []

        if not posts:
            st.warning("投稿文を取得できませんでした。もう一度お試しください。")
        else:
            st.session_state["posts"] = posts
            st.session_state["posts_url"] = url

# --- 3) 結果 ---
posts: list[str] = st.session_state.get("posts", [])
posts_url: str = st.session_state.get("posts_url", "")

if posts:
    st.subheader("3. 生成結果")
    st.success(f"{len(posts)} 案できました。右上のコピーボタンでそのままコピーできます。")

    labels = ["案 1 — In-world report", "案 2 — Barry Bling", "案 3 — Wildcard"]
    for i, post in enumerate(posts):
        label = labels[i] if i < len(labels) else f"案 {i + 1}"
        st.markdown(f"#### {label}")
        st.code(post, language="text")  # 右上のコピーボタンでコピー可
        length = x_length(post, posts_url)
        note = f"X 換算 {length} / {X_LIMIT} 文字（URL は 23 文字換算）"
        if length > X_LIMIT:
            st.error(note + " — 長すぎます。短くしてから投稿してください。")
        else:
            st.caption(note)

    st.caption(f"ハッシュタグは `{HASHTAGS}` のみ。末尾に YouTube URL が入ります。")
