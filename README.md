# LLM支援による資料作成テンプレート

## 概要

AI エージェントによる支援を受けながら、Quarto Markdown 形式で資料を作成するテンプレートです。

### ファイル構成

メイン

* [AGENTS.md](AGENTS.md) - AI エージェントに対する指示や作業ルール

指導員向け

* [docs/](docs/) - Quarto Markdown の書き方や演習手順書のテンプレートなど、執筆資料を格納するディレクトリ
	* [QuartoMarkdownの書き方.md](docs/QuartoMarkdownの書き方.md) - Quarto Markdown の書き方に関する資料

Quarto 関連

* [_quarto.yml](_quarto.yml) - Quarto 関連の設定ファイル
* [filters/](filters/) - Lua フィルタを格納
* [fonts/](fonts/) - テキストで使用するフォントファイル
* [images/](images/) - テキストで使用するスクリーンショットや図
* [scripts/](scripts/) - 文書作成や画像注釈などを補助するスクリプト

その他

* [.agents/](.agents/) - AI エージェント関連
* [.github/](.github/) - GitHub Copilot に対する指示
* [.vscode/](.vscode/) - Visual Studio Code に関する設定

## 編集・生成方法

印刷配布する際は PDF に変換する必要があります。

必要なツールは以下の通りです。環境構築手順は後述します。

- Quarto (クオート): Markdown 形式で技術文書を作成するツール
- TinyTeX: PDF 出力に必要なツール

#### PDF 生成コマンド

PDF を生成するには、以下のコマンドを実行します。

```powershell
quarto render quarto_template.qmd --to pdf
```

#### PDF / HTML リアルタイムプレビューコマンド

VSCode に Quarto 拡張機能をインストールすれば、Ctrl + Shift + F4 で Visual Edit モードに切り替えて編集できます。  
また、ブラウザでリアルタイムにプレビューすることも可能です。

```powershell
quarto preview quarto_template.qmd --to html
```

## 環境構築手順

### Quarto のインストール

次のリンクから Windows 向けインストーラを取得し、指示に従って Quarto をインストールします。

[https://quarto.org/docs/get-started/](https://quarto.org/docs/get-started/)

インストール後、Quarto がコマンド経由で利用できることを確認します。

```powershell
quarto --version
```

### TinyTeX のインストール

TinyTeX は LaTeX の軽量ディストリビューションで、PDF 出力に必要です。
インストール手順は以下の通りです。

```powershell
quarto install tinytex
```

インストール後、TinyTeX が正しくインストールされているか確認します。
```powershell
tlmgr --version
```

## 文書作成時の注意

### 画像の取り扱い

`images/` ディレクトリの適切な場所に配置し、Markdown 内で参照してください。

	例: `![キャプション](example.png)`

### PNG 画像への注釈追加方法

Markdown では画像に注釈を追加できないため、オリジナルの画像を保持しつつ、Draw.io で注釈を追加した画像を作成してください。

1. `images/` ディレクトリの適切な場所にオリジナルの画像を配置する  
例: `example.original.png` (画像データのみ)

2. Draw.io で注釈を追加して、 `drawio.png` 形式で保存する  
例: `example.drawio.png` (画像 + 図形データ)

3. Markdown では `example.drawio.png` を参照する  
例: `![注釈付き画像](images/example.drawio.png)`

なお、ファイルを作成する手間を省くための Python スクリプトを用意しています。

### Python スクリプトによる注釈付き画像の作成準備

この ReadMe.md と同じディレクトリで、以降のコマンドを実行してください。 (環境構築は後述)

```powershell
# 編集用 PNG (example.drawio.png) の作成
uv run scripts/annotate.py prepare images/example.png
```

`images/example.original.png` に元画像のコピー、`images/example.drawio.png` に編集用画像が作成されます。

draw.io Desktop で編集用 PNG (example.drawio.png) を開き、注釈を追加して上書き保存します。

### Python 実行環境構築

次のリンクから必要なツールを入手し、インストールしてください。

- [uv](https://docs.astral.sh/uv/): Python と Pillow の管理・実行に使用
  - https://docs.astral.sh/uv/
- [draw.io Desktop](https://github.com/jgraph/drawio-desktop/releases/latest): 注釈の編集と PNG の書き出しに使用
	- https://github.com/jgraph/drawio-desktop/releases/latest

## GitHub Actions による自動 PDF デプロイ (試行)

GitHub リポジトリに push すると、手元のパソコンで PDF を自動ビルドし、指定の共有フォルダに配置する仕組みを試行しました。

設定手順は https://qiita.com/h_tyokinuhata/items/7a9297f75d0513572f4a を参照してください。

設定のひな形は `.github/workflows/deploy.yml.example` を参照してください。
GitHub Actions を有効にする場合は、このファイルを `.github/workflows/deploy.yml` にコピーし、`REPO_DEST` と `OUTPUT_DEST` を配置先に合わせて変更してください。
