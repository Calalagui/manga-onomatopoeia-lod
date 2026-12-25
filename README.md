# Manga Onomatopoeia LOD（漫画表現・オノマトペ計量分析データセット）

[![License: CC BY 4.0](https://img.shields.io/badge/License-CC_BY_4.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)

2014〜2024年の「年間ベストセラー」コミック部門（日販調べ）をもとに、漫画本編を含まない公式ファンブック2冊を除く**27作品108巻**から抽出した強調コマの観測 **12,529件**（擬音語 3,547件 / 擬態語 1,781件 / なし 7,201件）を収録したオープンデータセットです。調査基準の詳細は[調査方法](docs/methodology.md)を参照してください。

## データ・スクリプト

- **CSV / JSON**：[manga_onomatopoeia_master.csv](data/processed/manga_onomatopoeia_master.csv) ／ [manga_onomatopoeia_master.json](data/processed/manga_onomatopoeia_master.json)
- **RDF/Turtle**：[ローカルファイル](docs/rdf/manga_expression.ttl) ／ [公開予定URI](https://calalagui.github.io/manga-onomatopoeia-lod/rdf/manga_expression.ttl) ／ [観測レコード例](https://calalagui.github.io/manga-onomatopoeia-lod/rdf/manga_expression.ttl#obs-2764851682899745)
- **スクリプト**：[RDF生成 (`scripts/export_rdf.py`)](scripts/export_rdf.py) ／ [SPARQL集計例 (`scripts/query_rdf.py`)](scripts/query_rdf.py)

※ 公開URI（GitHub Pages）は公開設定後に匿名取得を確認します。

## データ仕様

1行は1件の強調コマ観測レコードです（全14列）。

| カラム名 | 説明 |
| :--- | :--- |
| `record_id` | この公開版における一意の識別番号（順位・原表順非依存。Excelでは文字列として読み込んでください） |
| `year` | 選定に用いた年間ランキングの対象年（2014〜2024） |
| `work_title` | 漫画作品名（正式タイトル表記） |
| `volume` | 調査対象の単行本巻数 |
| `author` | 作者名 |
| `publisher` | 出版社名 |
| `book_format` | 単行本の判型（`"新書判"` / `"B6判"`） |
| `page_no` | 単行本内の通しページ番号 |
| `panel_no` | ページ内のコマ番号（視線誘導順） |
| `has_onomatopoeia` | オノマトペの有無（`1`: あり / `0`: なし） |
| `category` | 分類（`"擬音語"` / `"擬態語"` / `"なし"`） |
| `madb_id` | [メディア芸術データベース（MADB）](https://mediaarts-db.artmuseums.go.jp/) 通常版ID（未収載時は空欄） |
| `madb_special_id` | MADB 特装版・限定版ID（該当なし時は空欄） |
| `wikidata_qid` | [Wikidata](https://www.wikidata.org/) 作品ID（未付与時は空欄） |

### データの補足

- **順位情報の非収録**：調査対象は各年の日販「年間ベストセラー」コミック部門上位10巻（公式ファンブック2冊を除く）ですが、出典資料の二次利用条件への配慮から、個別の順位数値（1〜10位）および順位順の並びは収録していません。
- **巻数の扱い**：『呪術廻戦(0) 東京都立呪術高等専門学校』の巻数は `0`、『鬼滅の刃 外伝』の `1` は管理番号（書誌上の巻表示なし）です。RDFの書名（`schema:name`）には重複する巻数や管理番号を付けていません。
- **外部識別子のカバレッジ**：
  - **Wikidata QID**：**107/108巻（99.07%）**、**26/27作品**、**12,406/12,529観測（99.02%）**に公式HTTP URI（`http://www.wikidata.org/entity/` / `wd:` プレフィックス）で付与しています（単独シリーズQID未付与の『鬼滅の刃 外伝』を除く）。
  - **MADB ID**：通常版 **102/108巻（94.44%）**、残る6巻は特装版・限定版の関連書誌を付与しています。参照先IDだけでは実際に閲覧した版は特定できない点にご注意ください。

## 再生成とSPARQL検証

Python 3.10以降で次を実行すると、統合CSVからRDF/Turtleの再生成とSPARQL集計確認ができます。

```powershell
python -m pip install rdflib==7.6.0
python scripts/export_rdf.py
python scripts/query_rdf.py
```

## 権利関係・ライセンス

本データセットの観測記録、分類、データの構成および説明文のうち、作成者 Calalagui が権利を有する部分を [クリエイティブ・コモンズ 表示 4.0 国際（CC BY 4.0）](https://creativecommons.org/licenses/by/4.0/) で提供します。ライセンスの条件に従って、営利・非営利を問わず再利用できます。個々の事実など、法令上許諾を必要としない利用に新たな制限を課すものではありません。詳細は [LICENSE](LICENSE) を参照してください。

- 調査対象の選定には日本出版販売株式会社の「年間ベストセラー」コミック部門（2014～2024年、日販調べ）を参照しました。年は対象巻を選定した経緯を示します。日販の原表、順位、売上数は収録していません。日販の資料そのものに対する利用許諾は本ライセンスに含みません。
- CSV・JSON・RDFにはオノマトペの有無と分類を記録し、文字列は収録していません。調査方法には、判定基準を説明するために出典位置を添えた用例10件を示しています。漫画の画像やセリフ全文は収録していません。
- 漫画の原著作物、用例中の原作由来の表現、参照先の書誌・外部データベース等について、作成者は第三者の権利を許諾しません。各資料の利用条件は提供元をご覧ください。

### 選定資料（日販調べ）

[2014年](https://www.nippan.co.jp/wp-content/uploads/2014/11/annual_20141128.pdf#page=1)・[2015年](https://www.nippan.co.jp/wp-content/uploads/2015/11/annual_2015_1201.pdf#page=1)・[2016年](https://www.nippan.co.jp/wp-content/uploads/2016/11/annual_2016.pdf#page=1)・[2017年](https://www.nippan.co.jp/wp-content/uploads/2017/11/annual_20171201.pdf#page=1)・[2018年](https://www.nippan.co.jp/wp-content/uploads/2018/11/bestseller_20181130.pdf#page=1)・[2019年](https://www.nippan.co.jp/wp-content/uploads/2019/11/2019_annualbest.pdf#page=1)・[2020年](https://www.nippan.co.jp/wp-content/uploads/2020/11/nippan_2020nenkann_best.pdf#page=1)・[2021年](https://www.nippan.co.jp/wp-content/uploads/2021/11/2021nenkan_best_20211201.pdf#page=4)・[2022年](https://www.nippan.co.jp/wp-content/uploads/2022/12/2022nenkanbest_20221201.pdf#page=4)・[2023年](https://www.nippan.co.jp/wp-content/uploads/2023/11/2023nenkanbest_20231201.pdf#page=1)・[2024年](https://www.nippan.co.jp/wp-content/uploads/2024/11/2024nenkanbest_20241129.pdf#page=4)

## 引用例

> Calalagui (2026). 『Manga Onomatopoeia LOD（漫画表現・オノマトペ計量分析データセット）』, GitHub: https://github.com/Calalagui/manga-onomatopoeia-lod
