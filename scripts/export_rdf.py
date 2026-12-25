"""Export Manga Expression LOD CSV as RDF/Turtle without modifying the CSV.

Usage (from the repository root):
    python -m pip install rdflib
    python scripts/export_rdf.py

Publish docs/ as the GitHub Pages source to make the generated file available.
"""

from __future__ import annotations

import csv
import hashlib
from pathlib import Path

from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import DCTERMS, RDF, RDFS, SKOS, XSD


# Put this file at scripts/export_rdf.py in the project repository.
ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "processed" / "manga_onomatopoeia_master.csv"
OUTPUT = ROOT / "docs" / "rdf" / "manga_expression.ttl"

# The public address after GitHub Pages is enabled with main /docs as its source.
# If the publishing location changes, update this URL and regenerate the Turtle file.
RDF_URL = "https://calalagui.github.io/manga-onomatopoeia-lod/rdf/manga_expression.ttl"
EX = Namespace(RDF_URL + "#")
SCHEMA = Namespace("https://schema.org/")
DCAT = Namespace("http://www.w3.org/ns/dcat#")
MADB_BASE = "https://mediaarts-db.artmuseums.go.jp/id/"
WIKIDATA_BASE = "http://www.wikidata.org/entity/"
WD = Namespace(WIKIDATA_BASE)


def volume_key(work_title: str, volume_number: str) -> str:
    """Generate a deterministic local ID without embedding Japanese titles in URLs."""
    raw = f"{work_title}\x1f{volume_number}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def export() -> None:
    g = Graph()
    for prefix, namespace in (
        ("mex", EX),
        ("schema", SCHEMA),
        ("dct", DCTERMS),
        ("dcat", DCAT),
        ("skos", SKOS),
        ("rdfs", RDFS),
        ("wd", WD),
    ):
        g.bind(prefix, namespace)

    dataset = EX.dataset
    distribution = EX.turtleDistribution
    g.add((dataset, RDF.type, DCAT.Dataset))
    g.add((dataset, DCTERMS.title,
           Literal("漫画表現・オノマトペ計量分析データセット (2014-2024)", lang="ja")))
    g.add((dataset, DCTERMS.creator, Literal("Calalagui")))
    g.add((dataset, DCTERMS.source,
           URIRef("https://github.com/Calalagui/manga-onomatopoeia-lod")))
    g.add((dataset, DCTERMS.license,
           URIRef("https://creativecommons.org/licenses/by/4.0/")))
    g.add((dataset, DCTERMS.rights,
           Literal("CC BY 4.0の適用範囲は作成者が権利を有する観測記録・分類・データ構成。日販の資料、漫画原作、参照先の第三者の権利は含まない。", lang="ja")))
    g.add((dataset, DCAT.distribution, distribution))
    g.add((distribution, RDF.type, DCAT.Distribution))
    g.add((distribution, DCAT.downloadURL, URIRef(RDF_URL)))
    g.add((distribution, DCAT.mediaType, Literal("text/turtle")))

    for term, label in (
        ("PanelObservation", "抽出したコマについての観測レコード"),
        ("RankingSelection", "年間ランキングによる対象巻の選定"),
    ):
        g.add((EX[term], RDF.type, RDFS.Class))
        g.add((EX[term], RDFS.label, Literal(label, lang="ja")))

    for term, label in (
        ("sourceVolume", "調査対象の単行本"),
        ("selection", "対象巻の選定情報"),
        ("selectedVolume", "選定された単行本"),
        ("rankingYear", "年間ランキングの対象年"),
        ("recordId", "元CSVのrecord_id"),
        ("pageNumber", "単行本内のページ番号"),
        ("panelOrder", "ページ内のコマ番号"),
        ("hasOnomatopoeia", "オノマトペの有無"),
        ("onomatopoeiaCategory", "オノマトペ分類"),
        ("madbNormalEdition", "対応するMADB通常版レコード"),
        ("madbSpecialEdition", "対応するMADB特装版・限定版レコード"),
        ("bookFormat", "単行本の判型（新書判・B6判）"),
    ):
        g.add((EX[term], RDF.type, RDF.Property))
        g.add((EX[term], RDFS.label, Literal(label, lang="ja")))

    category_scheme = EX.OnomatopoeiaCategoryScheme
    g.add((category_scheme, RDF.type, SKOS.ConceptScheme))
    categories = {"擬音語": EX.Sound, "擬態語": EX.State, "なし": EX.NoneRecorded}
    for label, uri in categories.items():
        g.add((uri, RDF.type, SKOS.Concept))
        g.add((uri, SKOS.prefLabel, Literal(label, lang="ja")))
        g.add((uri, SKOS.inScheme, category_scheme))

    seen_volumes: set[URIRef] = set()
    seen_selections: set[URIRef] = set()
    row_count = 0

    with SOURCE.open("r", encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            row_count += 1
            title, volume_no = row["work_title"], row["volume"]
            vkey = volume_key(title, volume_no)
            volume = EX[f"volume-{vkey}"]
            selection = EX[f"selection-{row['year']}-{vkey}"]
            observation = EX[f"obs-{row['record_id']}"]

            if volume not in seen_volumes:
                seen_volumes.add(volume)
                g.add((volume, RDF.type, SCHEMA.Book))
                g.add((volume, SCHEMA.name,
                       Literal(title if row["madb_id"] in ("M522734", "M828262")
                               else f"{title} 第{volume_no}巻", lang="ja")))
                g.add((volume, SCHEMA.author, Literal(row["author"])))
                g.add((volume, SCHEMA.publisher, Literal(row["publisher"])))
                if row.get("book_format"):
                    g.add((volume, EX.bookFormat, Literal(row["book_format"], lang="ja")))
                if row["wikidata_qid"]:
                    # A Wikidata work/series entity and a particular book volume
                    # are not identical, so do not use owl:sameAs.
                    g.add((volume, SCHEMA.isPartOf,
                           URIRef(WIKIDATA_BASE + row["wikidata_qid"])))
                if row["madb_id"]:
                    g.add((volume, EX.madbNormalEdition,
                           URIRef(MADB_BASE + row["madb_id"])))
                if row["madb_special_id"]:
                    g.add((volume, EX.madbSpecialEdition,
                           URIRef(MADB_BASE + row["madb_special_id"])))

            if selection not in seen_selections:
                seen_selections.add(selection)
                g.add((selection, RDF.type, EX.RankingSelection))
                g.add((selection, EX.selectedVolume, volume))
                g.add((selection, EX.rankingYear,
                       Literal(int(row["year"]), datatype=XSD.integer)))
            g.add((observation, RDF.type, EX.PanelObservation))
            g.add((observation, EX.sourceVolume, volume))
            g.add((observation, EX.selection, selection))
            g.add((observation, EX.recordId,
                   Literal(int(row["record_id"]), datatype=XSD.integer)))
            g.add((observation, EX.pageNumber,
                   Literal(int(row["page_no"]), datatype=XSD.integer)))
            g.add((observation, EX.panelOrder,
                   Literal(int(row["panel_no"]), datatype=XSD.integer)))
            g.add((observation, EX.hasOnomatopoeia,
                   Literal(row["has_onomatopoeia"] == "1", datatype=XSD.boolean)))
            g.add((observation, EX.onomatopoeiaCategory, categories[row["category"]]))

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    g.serialize(destination=str(OUTPUT), format="turtle", encoding="utf-8")
    print(f"RDF generated: {OUTPUT}")
    print(f"Observations: {row_count:,}; Volumes: {len(seen_volumes):,}; "
          f"RDF triples: {len(g):,}")


if __name__ == "__main__":
    export()
