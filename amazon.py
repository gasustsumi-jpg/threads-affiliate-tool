"""Amazon の商品ページから商品名・価格・特徴を取得するモジュール。

注意:
- Amazon は bot 対策が強く、スクレイピングが CAPTCHA でブロックされることがあります。
- そのため取得は「ベストエフォート」です。失敗した項目は手入力で補える前提で UI を作っています。
- 渡された URL（アフィリエイトタグ付き）は加工せずそのまま使います。
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

import requests
from bs4 import BeautifulSoup

# ブラウザに近いヘッダーを付けると取得成功率が上がる
_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "ja-JP,ja;q=0.9,en-US;q=0.8,en;q=0.7",
    "Accept": (
        "text/html,application/xhtml+xml,application/xml;q=0.9,"
        "image/avif,image/webp,*/*;q=0.8"
    ),
}

# 価格はページによって場所が変わるので複数のセレクタを順に試す
_PRICE_SELECTORS = [
    "#corePriceDisplay_desktop_feature_div .a-price .a-offscreen",
    "#corePrice_feature_div .a-price .a-offscreen",
    "#corePrice_desktop .a-price .a-offscreen",
    "span.a-price span.a-offscreen",
    "#priceblock_ourprice",
    "#priceblock_dealprice",
    "#price_inside_buybox",
]


@dataclass
class Product:
    """取得結果。取れなかった項目は空のまま返す。"""

    url: str
    title: str = ""
    price: str = ""
    features: list[str] = field(default_factory=list)
    ok: bool = False
    note: str = ""

    @property
    def features_text(self) -> str:
        return "\n".join(self.features)


def _clean(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def fetch_product(url: str, timeout: int = 15) -> Product:
    """Amazon の商品ページを取得して Product を返す。

    例外は投げず、失敗時は ok=False と note にメッセージを入れて返す。
    """
    url = (url or "").strip()
    if not url:
        return Product(url=url, note="URL が空です。")
    if "amazon." not in url and "amzn." not in url:
        return Product(url=url, note="Amazon の URL ではないようです。")

    try:
        resp = requests.get(url, headers=_HEADERS, timeout=timeout)
        resp.raise_for_status()
    except requests.RequestException as e:
        return Product(url=url, note=f"ページ取得に失敗しました: {e}")

    html = resp.text
    soup = BeautifulSoup(html, "lxml")

    product = Product(url=url)

    # --- 商品名 ---
    title_el = soup.select_one("#productTitle") or soup.select_one("#title")
    if title_el:
        product.title = _clean(title_el.get_text())

    # --- 価格 ---
    for sel in _PRICE_SELECTORS:
        el = soup.select_one(sel)
        if el and _clean(el.get_text()):
            product.price = _clean(el.get_text())
            break

    # --- 特徴（箇条書き）---
    bullets = soup.select("#feature-bullets li span.a-list-item")
    if not bullets:
        bullets = soup.select("#feature-bullets li")
    seen: set[str] = set()
    for b in bullets:
        t = _clean(b.get_text())
        # ノイズ除去（空・極端に短い・定型文）
        if not t or len(t) < 4:
            continue
        if "返品" in t and "ポリシー" in t:
            continue
        if t in seen:
            continue
        seen.add(t)
        product.features.append(t)
    product.features = product.features[:6]  # 多すぎても使わないので上限

    # CAPTCHA / ロボット確認ページの検出
    lowered = html.lower()
    blocked = (
        "api-services-support@amazon.com" in lowered
        or "ロボットではありません" in html
        or "to discuss automated access" in lowered
    )
    if blocked and not product.title:
        product.note = (
            "Amazon に自動アクセスをブロックされた可能性があります。"
            "下のフォームに手入力してください。"
        )
        product.ok = False
        return product

    # タイトルが取れていれば成功扱い
    product.ok = bool(product.title)
    if not product.ok and not product.note:
        product.note = (
            "商品情報を自動取得できませんでした。下のフォームに手入力してください。"
        )
    return product
