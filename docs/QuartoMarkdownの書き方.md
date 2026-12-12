## 文書構造

### 改ページ禁止のブロックを作る

コードブロック中の` \``` ` の `\` は入力しません。

```markdown
\```{=latex}
\begin{minipage}{\textwidth}
\```

途中で改ページいれてほしくない部分

```markdown
\```{=latex}
\end{minipage}
\```
```

### 2段組みの例

```markdown
::::: {layout-ncol="2"}
::: {#col-left}
![](../media/06_event/paste-75.png){width="80%"}
:::

::: {#col-right}
![](../media/06_event/paste-76.png){width="80%"}
:::
:::::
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
		<td><img src="../media/05_layout/image103.png" style="width: 2cm;"></td>
		<td>Fixed（固定）</td>
	</tr>
</table>
\```
```

## 画像

画像は `![キャプション](ファイルパス)` で挿入します。

```markdown
![最初のスマートフォン](../media/wiki-commons/T-Mobile_G1_launch_event_2.jpg){width="10cm"}
```

PDF 出力すると、キャプションは画像の下に表示されます。

### 画像の大きさ

画像の後ろの `{}` に `width` または `height` を指定します。教科書では `cm` のような長さや `%` を使っています。

```markdown
![Android ロゴ](../media/wiki-commons/Android_logo_2019_(stacked).png){height="3cm"}
![](../media/01_abstract/paste-46.png){width="10cm"}
![](../media/05_layout/paste-62.png){width="50%"}
```

### 画像の出典

外部から入手した画像には、本文中に出典を書き、必要に応じて脚注に URL やライセンスを記載します。

```markdown
![最初のスマートフォン](../media/wiki-commons/T-Mobile_G1_launch_event_2.jpg){width="10cm"}

画像出典: Michael Oryl, "T-Mobile G1 launch event 2.jpg", Wikimedia Commons[^image1]

[^image1]: 出典URL: <https://commons.wikimedia.org/wiki/File:T-Mobile_G1_launch_event_2.jpg> ライセンス: <https://creativecommons.org/licenses/by-sa/2.0/>
```
