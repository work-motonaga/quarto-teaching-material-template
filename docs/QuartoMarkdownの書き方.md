## 文書構造

### 改ページ禁止のブロックを作る

コードブロック中の` \``` ` の `\` は入力しません。

```markdown
\```{=latex}
\begin{minipage}{\textwidth}
\```

途中で改ページいれてほしくない部分

\```{=latex}
\end{minipage}
\begin{minipage}{\textwidth}
\```

途中で改ページいれてほしくない部分

\```{=latex}
\end{minipage}
\```
```

### 2段組み

#### 単純に左右に並べたいだけ (Quarto Markdown 記法)

```markdown
::::::: {layout="[48,-4,48]"}
::: {#col-left}
左の段に表示したい内容
:::

::: {#col-right}
右の段に表示したい内容
:::
:::::::
```

#### 先ほどの段組みの中に画像を入れたいとき (Quarto Markdown + LaTeX)

画像を `![キャプション](ファイルパス)` の形式で挿入すると、図表番号が正しく振られません。

かといって、キャプションを画像の下に書いたとしても、改行が崩れてしまいました。

そこで、PDF 出力のときに正しく表示されるように TeX を使って画像とキャプションを配置しています。

コードブロック中の` \``` ` の `\` は入力しないようにしてください。

```markdown
::::::: {layout="[60,-4,36]"}
::: {#col-left}
左の段に表示したい内容
:::

::::: {#col-right}
::: {.content-visible unless-format="pdf"}
<!-- HTML 向け表示 -->
![完成イメージ](images/paste-2.drawio.png){width="100%"}
:::

::: {.content-visible when-format="pdf"}
<!-- PDF 向け表示 -->
\```{=latex}
% 画像とラベル全体の上端を左列の上端に合わせる
\raisebox{-\height}{%
% 画像とラベルを中央揃えで縦に配置する
\shortstack[c]{%
% 画像の幅をセル幅いっぱいにする
\includegraphics[width=\linewidth]{images/paste-2.drawio.png}\\
完成イメージ  % キャプション
}}
\```
:::
:::::
:::::::
```

#### 手順書など、1ページまるまる段組みを設定したいとき (LaTeX 記法)

コードブロック中の` \``` ` の `\` は入力しないようにしてください。

```markdown
\```{=latex}
% 線の太さ。`0pt` では線が表示されない。
\setlength{\columnseprule}{0.4pt}
% 左右の段の間隔の設定
\setlength{\columnsep}{12pt}
% 各段の内容を上詰めにする
\raggedcolumns
% 2段組にする
\begin{multicols}{2}
\```

1.  ホーム画面で下から上にスワイプする

    ![](images/paste-14.drawio.png){width="75%"}

<!-- 段組み中で改ページを入れたい場合は \columnbreak を使う -->

\columnbreak

2.  歯車マークの "Settings" をタップする

    ![](images/paste-15.drawio.png){width="75%"}

\```{=latex}
% 段組みを終了する
\end{multicols}
% 線の太さをリセット
\setlength{\columnseprule}{0pt}
% 左右の段の間隔をリセット
\setlength{\columnsep}{0pt}
\```

```

### 索引キーワードを設定する

PDF の索引に載せる用語の直後に、LaTeX の `\index{}` を記述します。`@` の前が索引の並び替えに使うキー、後ろが索引に表示する文字列です。

```markdown
Android の仮想デバイスを使います。\index{avd@AVD}
```

並び替えキーには小文字の英字などを使い、表示文字列には日本語や正式な表記を指定できます。同じ箇所に複数のキーワードを設定するときは、`\index{}` を続けて記述します。

```markdown
Java と Kotlin でアプリを開発します。\index{java@Java}\index{kotlin@Kotlin}
```

表示文字列に `_` など LaTeX の特殊文字を含める場合は、LaTeX の書式でエスケープします。たとえば `_id` は次のように指定します。

```markdown
主キーには `_id` を使います。\index{_id@\texttt{\_id}}
```

この指定は PDF の索引にだけ反映されます。索引語は自動抽出されないため、載せたい用語ごとに指定してください。

## 表

### 基本の表

基本的には、VSCode の Quarto Visual Editor で作成します。 

```markdown
| 項目 | 設定 |
|:-----|-----:|
| 言語 | Java |
| DSL  | Groovy |

: プロジェクトの設定
```

キャプションは表の直後に `: ` から始まる行で書きます。列幅を指定する場合は、キャプションの後ろに `{tbl-colwidths="[...]"}` を付けます。数値は列の幅の比率です。

```markdown
| 項目 | 設定 | 備考 |
|:-----|:-----|:-----|
| 言語 | Java | 変更必須 |

: プロジェクトの詳細設定 {tbl-colwidths="[20,20,60]"}
```

### 表の中に画像を入れる

表の中に画像を入れると、Quarto Visual Editor に切り替えるたびに表が崩れます。  
対策として、画像を含む表は HTML で記述します。

下のコードブロック中の `\``` ` の `\` は入力しません。

```markdown
\```{=html}
<table>
	<tr>
		<th>アイコン</th>
		<th>設定名</th>
	</tr>
	<tr>
		<td><img src="../textbook/images/05_layout/image103.png" style="width: 2cm;"></td>
		<td>Fixed（固定）</td>
	</tr>
</table>
\```
```

## 画像

画像は `![キャプション](ファイルパス)` で挿入します。

```markdown
![最初のスマートフォン](../textbook/images/wiki-commons/T-Mobile_G1_launch_event_2.jpg)
```

PDF 出力すると、キャプションは画像の下に表示されます。

### 画像の大きさ

画像の後ろの `{}` に `width` または `height` をパーセント指定します。

```markdown
![](../textbook/images/05_layout/paste-62.png){width="50%"}
```

### 画像の出典

外部から入手した画像には、本文中に出典を書き、必要に応じて脚注に URL やライセンスを記載します。

```markdown
![最初のスマートフォン](../textbook/images/wiki-commons/T-Mobile_G1_launch_event_2.jpg){width="50%"}

画像出典: Michael Oryl, "T-Mobile G1 launch event 2.jpg", Wikimedia Commons[^image1]

[^image1]: 出典URL: <https://commons.wikimedia.org/wiki/File:T-Mobile_G1_launch_event_2.jpg> ライセンス: <https://creativecommons.org/licenses/by-sa/2.0/>
```
