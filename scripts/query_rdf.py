from pathlib import Path
from rdflib import Graph

ROOT = Path(__file__).resolve().parents[1]
g = Graph()
print("Parsing RDF/Turtle file...")
g.parse(ROOT / "docs/rdf/manga_expression.ttl", format="turtle")

query = """
PREFIX mex: <https://calalagui.github.io/manga-onomatopoeia-lod/rdf/manga_expression.ttl#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
SELECT ?category (COUNT(?observation) AS ?count)
WHERE {
  ?observation mex:onomatopoeiaCategory ?type .
  ?type skos:prefLabel ?category .
}
GROUP BY ?category
ORDER BY ?category
"""

print("\n--- オノマトペ分類別件数 (SPARQL) ---")
for category, count in g.query(query):
    print(f"{category}: {count}")

query_one_piece = """
PREFIX mex: <https://calalagui.github.io/manga-onomatopoeia-lod/rdf/manga_expression.ttl#>
PREFIX schema: <https://schema.org/>

SELECT (COUNT(?observation) AS ?panels)
       (SUM(IF(?has, 1, 0)) AS ?with_on)
WHERE {
  ?observation a mex:PanelObservation ;
               mex:sourceVolume ?volume ;
               mex:hasOnomatopoeia ?has .
  ?volume schema:isPartOf <http://www.wikidata.org/entity/Q28667972> .
}
"""

print("\n--- 『ONE PIECE』(Wikidata: Q28667972) の抽出コマとオノマトペあり件数 ---")
for panels, with_on in g.query(query_one_piece):
    print(f"抽出コマ数: {panels}, オノマトペあり: {with_on}")
