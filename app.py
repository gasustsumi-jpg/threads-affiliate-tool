"""Threads 用アフィリエイト投稿文ジェネレーター（Streamlit アプリ）。

使い方:
    streamlit run app.py
"""

from __future__ import annotations

import os

import streamlit as st

from amazon import fetch_product
from generate import generate_posts

st.set_page_config(page_title="Threads アフィリエイト投稿ジェネレーター", page_icon="🧵")

st.title("🧵 Threads アフィリエイト投稿ジェネレーター")
st.caption("Amazon の URL を貼るだけで、絵文字・ハッシュタグ付きの投稿文を自動生成します。")

# --- サイドバー: API キー設定 ---
with st.sidebar:
    st.header("設定")
    env_key = os.environ.get("ANTHROPIC_API_KEY", "")
    if env_key:
        st.success("環境変数の API キーを使用します。")
        api_key = env_key
    else:
        api_key = st.text_input(
            "Anthropic API キー",
            type="password",
            help="環境変数 ANTHROPIC_API_KEY を設定しておくと入力不要です。",
        )
    n = st.slider("生成する案の数", min_value=1, max_value=5, value=3)

# --- セッション初期化 ---
st.session_state.setdefault("title", "")
st.session_state.setdefault("price", "")
st.session_state.setdefault("features", "")

# --- 1) URL 入力と取得 ---
st.subheader("1. Amazon の URL を貼り付け")
st.write("アソシエイトタグ（`?tag=...`）付きの URL をそのまま貼ってください。加工せずに投稿文へ入れます。")

url = st.text_input("Amazon 商品 URL", placeholder="https://www.amazon.co.jp/dp/XXXXXXXXXX?tag=yourtag-22")

if st.button("商品情報を取得", use_container_width=True):
    if not url.strip():
        st.warning("URL を入力してください。")
    else:
        with st.spinner("Amazon から取得中..."):
            product = fetch_product(url)
        st.session_state["title"] = product.title
        st.session_state["price"] = product.price
        st.session_state["features"] = product.features_text
        if product.ok:
            st.success("商品情報を取得しました。必要なら下のフォームを編集してください。")
        else:
            st.warning(product.note or "取得できませんでした。手入力してください。")

# --- 2) 商品情報（編集可能） ---
st.subheader("2. 商品情報を確認・編集")
st.text_input("商品名", key="title")
st.text_input("価格（任意）", key="price")
st.text_area("特徴・セールスポイント（1行に1つ）", key="features", height=140)

# --- 3) 生成 ---
st.subheader("3. 投稿文を生成")
if st.button("投稿文を生成する 🚀", type="primary", use_container_width=True):
    if not url.strip():
        st.warning("先に Amazon の URL を入力してください。")
    elif not st.session_state["title"].strip():
        st.warning("商品名を入力してください（自動取得できない場合は手入力）。")
    elif not api_key:
        st.error("Anthropic API キーが設定されていません（サイドバーで入力）。")
    else:
        try:
            with st.spinner("Claude が投稿文を作成中..."):
                posts = generate_posts(
                    api_key=api_key,
                    url=url.strip(),
                    title=st.session_state["title"],
                    price=st.session_state["price"],
                    features=st.session_state["features"],
                    n=n,
                )
        except Exception as e:  # noqa: BLE001 - UI 上でエラーを見せる
            st.error(f"生成に失敗しました: {e}")
            posts = []

        if posts:
            st.success(f"{len(posts)} 案できました。コピーして Threads に貼り付けてください。")
            for i, post in enumerate(posts, 1):
                st.markdown(f"#### 案 {i}")
                st.code(post, language="text")  # 右上のコピーボタンでそのままコピー可
                st.caption(f"文字数: {len(post)}")
