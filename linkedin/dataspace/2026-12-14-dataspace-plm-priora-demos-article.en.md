# Three Deterministic Guardrail Demos with Ontographia and Priora: Unknown Terms, Cross-Org BOM Diffs and Verified Snapshots

Three deterministic checks that stop hallucinated vocabulary, BOM name-matching mistakes and unverified snapshots before execution, so a wrong result is not passed downstream unnoticed.

LLMs generating graph queries can invent relationships that do not exist in the schema. When two organizations compare bills of materials, the same name can refer to different parts, and different names can refer to the same part. A snapshot of public data fetched from outside can be modified in transit or carry an unknown license, and the importing application still uses it without complaint.

I built one demo for each problem. They combine two open-source tools developed by EdgeSentry, [Ontographia](https://github.com/edgesentry/ontographia) and [Priora](https://github.com/edgesentry/priora). You can try the [browser demo](https://demo.edgesentry.io/ods/), reproduce the same flow locally with the [CLI demo repository](https://github.com/edgesentry/plm-relate-ontographia-demo), or watch [the walkthrough video](https://youtu.be/crKrPXSYfd8).

[Ontologies as Boundary Constraints: Comparing German and Japanese Industrial Data Spaces](https://www.linkedin.com/pulse/ontologies-boundary-constraints-comparing-german-japanese-onishi-job6c/) (Japanese original: [知識グラフの制約から読み解く日独の産業データ空間](https://zenn.dev/yohei/articles/2026-12-13-jp-de-dataspace-lean-plm-culture)) covers the design these demos implement: an ontology acting as a constraint at the boundary between companies or processes. It also explains Open Data Spaces (the data space initiative of Japan's IPA) and Lean PLM (a lightweight PLM concept from the Japanese consortium IVI). This article stays with what is stopped and what is returned.

## What each tool does

Ontographia and Priora are independent open-source tools developed by EdgeSentry, designed to work alongside Open Data Spaces and Lean PLM concepts. They are not official tools of either.

- Ontographia (query side): validates the LLM's Intent JSON vocabulary, types and relationships against the ontology, and compiles it deterministically into parameterized Cypher 25. The LLM never writes raw Cypher.
- Priora (snapshot/provenance side): verifies and queries public metadata snapshots; each result row carries the claim's source URLs together with any unresolved conflicts.
- Relate (execution side): Neo4j's lightweight embedded graph database, running in-process and in the browser via WebAssembly (WASM). See the [Relate site](https://relatedb.ai/) and its [GitHub repository](https://github.com/relatedb/relate).

## Demo 1: a query that uses vocabulary the LLM made up

The failure: an LLM assembling a query intent can slip in plausible relationship or property names that are not in the vocabulary. A graph database usually runs such a query without an error and often returns an empty result. The caller cannot tell whether there is no matching data or the query itself was wrong.

What stops it: the demo finds the vocabulary of an externally published SAMM model from a catalog. Before loading the Aspect Model file, it checks that the samm:Aspect declaration is unique and that the SHA-256 digest matches, because selecting a file by name alone would not notice a replaced file. Ontographia then validates the Intent against that vocabulary. An Intent with an unknown term is rejected before any Cypher is generated, and the CLI stops with an error.

A short output example: a valid Intent is compiled to parameterized Cypher 25, runs on Relate and returns a result table. An Intent containing the relationship name landsAt, which is not in the vocabulary, returns the structured error "unknown relationship: landsAt".

![Demo 1: a valid Intent runs, and an Intent with an unknown term is rejected before execution](../../images/dataspace/2026-12-14-demo1-valid-vs-reject.png)

*Figure 1: Demo 1 rejecting an Intent with the unknown relationship landsAt before any Cypher is generated.*

Because the error names the missing word, the caller can tell an empty result from a wrong query. A layer like this on the side that receives LLM output lets you check query safety separately from the connection specifications of a data space.

## Demo 2: bills of materials from two organizations matched by name

The failure: when organization A and organization B each manage a bill of materials for the same product, one part can carry different names, and different parts can carry the same name. Joining automatically on part-name matches misses a difference in the first case and makes a wrong join in the second. Neither raises an error, and both contaminate downstream data.

What stops it: the demo uses PLM data built from the public documentation of [FarmBot Genesis v1.7](https://github.com/FarmBot-Docs/farmbot-genesis). Organization B (org-b-farmbot) has deliberate differences in specifications and quantities. The two organizations are compared only through an explicit part mapping table with 148 entries. There is no automatic join by part-name match, and the name-based inference rule used within one organization is not applied across organizations. A mapping table with contradictions or duplicates stops the run with an error before the comparison starts.

A short output example: the comparison reports QuantityDifference, AbsenceDifference and UnmappedPart, each with the mapping table row number, the source file paths in both organizations and the Cypher that was executed. The same name is not always the same part, and different names can refer to the same part. Supergland exists under the same name in both organizations but has no mapping entry, so the tool does not join the two and reports both as UnmappedPart. Organization A's Seed Bin and organization B's Seed Container have different names but are paired in the mapping table, so the tool reports their quantities (1 and 2) as a QuantityDifference. Naive name matching fails in both directions.

![Demo 2, Stage 2: result of comparing the BOM/BOP of two organizations](../../images/dataspace/2026-12-14-demo2-two-org-diff.png)

*Figure 2: Demo 2, Stage 2 showing cross-organization BOM/BOP differences with mapping row numbers and source file paths.*

The two organizations' databases do not need to be reshaped into one format. Stating the mapping table for the area where they collaborate is enough to extract differences mechanically. The tool stops at detecting where the documents disagree and showing the evidence. Which document is correct is decided by people and business processes.

## Demo 3: an external public snapshot used without checking it

The failure: when you fetch a snapshot of public-dataset metadata from outside, the importing side has to check whether a file was modified in transit, whether the license permits reuse, and whether sources make conflicting claims. If you receive only the query result, none of that evidence stays with you.

What stops it: the demo fetches a Priora-published snapshot of robotics assets (metadata of public SO-101 datasets) over HTTPS, computes SHA-256 of each fetched file and compares it with the recorded digest. If any file does not match, the query is blocked and no result is shown. If the catalog has no matching snapshot, the demo does not guess at a nearby candidate and stops with an error.

A short output example: a verified query returns each row with the dataset ID, the license normalized to SPDX form (or NOASSERTION when none is stated), the URL of the source that asserted the relationship (asserting_source) and the IDs of unresolved conflicts, or none. Unresolved conflicts are returned with the result instead of being hidden, so downstream users and agents can decide whether the data is usable as is or whether a person should look at the conflict.

![Demo 3: live public snapshot fetched, Web Crypto verification passed, and the in-browser Parquet query result](../../images/dataspace/2026-12-14-demo3-verified-results.png)

*Figure 3: Demo 3 verifying a live public snapshot via Web Crypto SHA-256 and querying the Parquet files in the browser with provenance.*

## How to try the demos

In the [browser demo](https://demo.edgesentry.io/ods/), run the valid Intent and then the Intent with an unknown term in Demo 1 and compare the rejection. In Demo 2, switch between Stage 1 and Stage 2 and confirm that Supergland remains as an UnmappedPart. In Demo 3, you can switch between Offline Fixture (CI), which uses committed fixtures so results stay reproducible without an external network while still running the checksum gate, and Live Public Snapshot, which fetches the current snapshot, verifies it with the Web Crypto API and queries the Parquet files in browser memory. Enabling "Simulate tamper" modifies the fetched nodes.parquet by one byte in memory, breaking the SHA-256 check and blocking the result.

To try your own Intents locally, clone the [CLI demo repository](https://github.com/edgesentry/plm-relate-ontographia-demo) and follow ods/README.md; the CLI covers all three demos. To use the same mechanism with your own ontology or public data, start from the [Ontographia](https://github.com/edgesentry/ontographia) and [Priora](https://github.com/edgesentry/priora) repositories.

## Links

- Ontographia repository: https://github.com/edgesentry/ontographia
- Ontographia documentation: https://edgesentry.github.io/ontographia/
- Priora repository: https://github.com/edgesentry/priora
- Demo repository (CLI): https://github.com/edgesentry/plm-relate-ontographia-demo
- Browser demo: https://demo.edgesentry.io/ods/
- Demo video: https://youtu.be/crKrPXSYfd8
- Zenn article (Japanese original): [LLMの存在しない語彙・組織間の部品名ずれ・改ざんされた公開データを実行前に止める](https://zenn.dev/yohei/articles/2026-12-14-dataspace-plm-priora-demos)
