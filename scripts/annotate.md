# annotate.py について

`annotate.py` は、Markdown 文書で参照する PNG を Draw.io 形式のファイルに変換するツールです。元画像は背景として保持します。

## 前提条件

- Python 3.10 以上と `uv` のインストールが必要です
  - `uv` は、Python の依存関係管理ツールです
- Draw.io Desktop が必要です
  - 編集用 PNG を開き、注釈を追加・保存するために使います

## コマンド

リポジトリのルートディレクトリで実行します。

```text
uv run scripts/annotate.py <command> ...
```

| コマンド | 用途 |
| --- | --- |
| `init <image> [-o OUTPUT] [--force]` | バックアップを作らず、編集用 PNG を作成します。 |
| `prepare <image> [--force]` | 元画像をバックアップし、編集用 PNG を作成します。 |
| `check <drawio_png> [--ref REF]` | 図データと画像サイズを確認します。 |

詳しいオプションは、次のコマンドで確認してください。

```powershell
uv run scripts/annotate.py --help
uv run scripts/annotate.py prepare --help
```

## 基本の使い方

### 編集用 PNG を作る

元画像が `media/example.png` の場合、次のコマンドを実行します。

```powershell
uv run scripts/annotate.py prepare media/example.png
```

次の2つのファイルが作成されます。

| ファイル | 内容 |
| --- | --- |
| `media/example.original.png` | 元画像のバックアップ |
| `media/example.drawio.png` | 背景画像と Draw.io の図データを含む編集用 PNG |

### Draw.io Desktop で注釈を編集する

`media/example.drawio.png` をDraw.io Desktopで開き、図形やテキストを追加して保存してください。編集用PNGには背景画像と図データが含まれます。

### 画像サイズを確認する

バックアップ画像とサイズが一致するかを確認します。

```powershell
uv run scripts/annotate.py check media/example.drawio.png --ref media/example.original.png
```

`OK 720x1280` のような表示が出れば、サイズと図データは正常です。`--ref` を省略すると、編集用PNGに埋め込まれた背景画像とサイズを比較します。注釈の見た目は確認しません。

## 個別コマンドの例

### `init`: バックアップなしで編集用 PNG を作る

```powershell
uv run scripts/annotate.py init images/paste-48.png
```

出力先を省略すると `images/paste-48.drawio.png` を作成します。別の場所に作る場合は `-o` または `--output` を指定します。

```powershell
uv run scripts/annotate.py init images/paste-48.png -o images/paste-48-edit.drawio.png
```

出力先にファイルがある場合、`init` は上書きしません。上書きする場合は `--force` を指定してください。

## 出力と上書きのまとめ

| 操作 | 出力ファイル | 既存ファイルの扱い |
| --- | --- | --- |
| `init image.png` | `image.drawio.png` | 既定では上書きせず、`--force` で上書き |
| `prepare image.png` | `image.original.png` と `image.drawio.png` | 既定ではどちらかが存在すると中止し、`--force` で両方を上書き |
| `check image.drawio.png` | ファイル出力なし | サイズと図データの確認結果を表示 |

`prepare --force` は既存のバックアップも上書きします。元画像を残す場合は、実行前にバックアップを確認してください。