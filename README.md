# 🔌 Rogue Appliances — X 投稿文ジェネレーター

YouTube の URL と動画生成プロンプトを入力すると、**X（旧 Twitter）用の英語投稿文を 3 案**
Claude API で自動生成する Streamlit アプリです。

## チャンネル設定

| 項目 | 内容 |
|---|---|
| チャンネル名 | Rogue Appliances |
| コンセプト | 家電が突然暴走する AI 生成ショート動画 |
| キャラクター | Barry Bling（架空の通販番組ホスト） |
| ターゲット | 海外視聴者（英語圏・ユーモア好き） |

## 生成される投稿文

- 英語で 2〜4 行（短くてインパクト重視）
- トーン：ユーモア・不穏・シュール・少しダーク
- ハッシュタグは `#Shorts #AIVideo` のみ
- 末尾に YouTube の URL をそのまま挿入
- 3 案を、それぞれ違う切り口で生成
  1. **In-world report** — 淡々とした世界内ニュース調
  2. **Barry Bling** — 通販ホストが語りかける通販トーク調
  3. **Wildcard** — 家電視点・偽の保証書・自白など自由枠

ハッシュタグと URL はモデルの出力に依存せず、後処理で必ず付与されます。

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
**API キーは環境変数からのみ読み込みます**（アプリ内に入力欄はありません）。

## 起動

```powershell
streamlit run app.py
```

ブラウザが自動で開きます（通常 http://localhost:8501 ）。

## 使い方

1. YouTube の URL を貼り付ける
2. Video generation prompt（動画生成に使ったプロンプト）を入力する
3. 「投稿文を生成 🚀」を押す
4. 生成された 3 案から選び、コードブロック右上のコピーボタンでコピーして X に貼り付け

どちらも必須入力です。投稿文のネタはプロンプトの内容（登場する家電・舞台・展開）から作られます。

各案の下に「X 換算の文字数」が出ます（X は URL を一律 23 文字として数えるため、
その換算で 280 文字以内かどうかを表示しています）。

## ファイル構成

| ファイル | 役割 |
|---|---|
| `app.py` | Streamlit の UI |
| `generate.py` | Claude API で英語投稿文を生成（プロンプト・後処理） |
| `requirements.txt` | 依存パッケージ |

## カスタマイズ

投稿文のトーンや構成を変えたい場合は `generate.py` の `SYSTEM_PROMPT` を編集してください。
ハッシュタグを変える場合は同ファイルの `HASHTAGS` を変更します。
