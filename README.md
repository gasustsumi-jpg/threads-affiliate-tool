# 🧵 Threads アフィリエイト投稿ジェネレーター

Amazon の商品 URL を貼り付けるだけで、**Threads 向けの絵文字・ハッシュタグ付きアフィリエイト投稿文**を Claude API で自動生成するツールです。

## 特徴

- Amazon の URL から商品名・価格・特徴を自動取得（取得失敗時は手入力でも続行可能）
- Claude API（`claude-opus-4-8`）で投稿文を複数案生成
- 絵文字・ハッシュタグ付き／**末尾に必ず `#PR`**（ステマ防止）
- 貼り付けたアフィリエイト URL（`?tag=...`）を**加工せずそのまま**本文に挿入
- ブラウザで使えるシンプルな UI（Streamlit）

## セットアップ（Windows / PowerShell）

```powershell
cd C:\Users\gasut\threads-affiliate-tool

# 仮想環境（任意だが推奨）
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 依存をインストール
pip install -r requirements.txt

# API キーを設定（このセッションのみ有効）
$env:ANTHROPIC_API_KEY = "sk-ant-..."
```

API キーは [Anthropic Console](https://console.anthropic.com/) で発行できます。
環境変数を設定しない場合は、アプリ起動後に左サイドバーで入力できます。

## 起動

```powershell
streamlit run app.py
```

ブラウザが自動で開きます（通常 http://localhost:8501 ）。

## 使い方

1. Amazon の商品 URL（アソシエイトタグ付き）を貼り付けて「商品情報を取得」
2. 自動入力された商品名・価格・特徴を確認・編集
3. 「投稿文を生成する 🚀」を押す
4. 生成された案をコピーして Threads に貼り付け

## 注意事項

- **Amazon のスクレイピングについて**: Amazon は自動アクセスを制限しているため、
  取得が失敗（CAPTCHA 等）することがあります。その場合は商品情報を手入力すれば
  そのまま投稿文を生成できます。安定運用したい場合は Amazon の
  Product Advertising API（PA-API）への切り替えを検討してください。
- **アフィリエイト規約**: 各 ASP / Amazon アソシエイトのルール（`#PR` 等の表記義務）を
  守って利用してください。本ツールはデフォルトで `#PR` を必ず付与します。
- 価格は変動します。投稿前に最新の表示を確認してください。

## ファイル構成

| ファイル | 役割 |
|---|---|
| `app.py` | Streamlit の UI |
| `amazon.py` | Amazon ページから商品情報を取得 |
| `generate.py` | Claude API で投稿文を生成 |
| `requirements.txt` | 依存パッケージ |
