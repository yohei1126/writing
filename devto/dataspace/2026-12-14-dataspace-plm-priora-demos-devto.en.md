---
title: "Three Deterministic Guardrail Demos with Ontographia and Priora: Unknown Terms, Cross-Org BOM Diffs and Verified Snapshots"
published: false
tags: neo4j, ontology, knowledgegraph, opensource
canonical_url: https://www.linkedin.com/pulse/three-deterministic-guardrail-demos-ontographia-priora-yohei-onishi-pjt0c/
---

LLMs generating graph queries can invent relationships that do not exist in the schema. When two organizations compare bills of materials, the same name can refer to different parts, and different names can refer to the same part. A snapshot of public data fetched from outside can be modified in transit or carry an unknown license, and the importing application still uses it without complaint. In all three cases a wrong result is passed downstream without anyone noticing.

For these three problems I built three demos that stop the problematic input deterministically, before execution. They combine two open-source tools developed by EdgeSentry, [Ontographia](https://github.com/edgesentry/ontographia) and [Priora](https://github.com/edgesentry/priora). There is a browser demo, [Ontographia & Priora — Deterministic Guardrails Demo](https://demo.edgesentry.io/ods/), and a CLI that reproduces the same processing locally ([plm-relate-ontographia-demo](https://github.com/edgesentry/plm-relate-ontographia-demo)).

This video walks through all three demos:

{% embed https://youtu.be/crKrPXSYfd8 %}

## What the demos assume, and what the two tools do

[Ontologies as Boundary Constraints: Comparing German and Japanese Industrial Data Spaces](https://www.linkedin.com/pulse/ontologies-boundary-constraints-comparing-german-japanese-onishi-job6c/) (Japanese original: [知識グラフの制約から読み解く日独の産業データ空間](https://zenn.dev/yohei/articles/2026-12-13-jp-de-dataspace-lean-plm-culture)) covers the design these demos implement: an ontology acting as a constraint at the boundary between companies or processes, so that flexibility inside and strictness at the boundary can coexist. It also explains Open Data Spaces (the data space initiative of Japan's IPA) and Lean PLM (a lightweight PLM concept from the Japanese consortium IVI). This article stays with what is stopped and what is returned when that design is implemented.

Ontographia and Priora are independent open-source tools developed by EdgeSentry, designed to work alongside Open Data Spaces and Lean PLM concepts. They are not official tools of either. They are meant to be used with public specifications such as SAMM (the Semantic Aspect Meta Model) and OWL/Turtle, and with the ideas organized around them.

- **Ontographia (query side)**: validates the LLM's Intent JSON vocabulary, types and relationships against the ontology, and compiles it deterministically into parameterized Cypher 25; the LLM never writes raw Cypher. An Intent that contains vocabulary missing from the ontology is rejected before compilation.
- **Priora (snapshot/provenance side)**: verifies and queries public metadata snapshots (a manifest plus Parquet files) locally without running a graph server; each result row carries the source URL that asserted the claim together with any unresolved conflicts.
- **Relate (execution side)**: Neo4j's lightweight embedded graph database, which is open source and ships a WebAssembly build so the same Cypher runs in a browser tab and in the CLI. For details, see the [Relate site](https://relatedb.ai/) and the [GitHub repository](https://github.com/relatedb/relate).

All three demos can be reproduced in a static browser app (`@edgesentry/ontographia-wasm` with a lazily loaded `@relate/relate-wasm`) and in the local CLI. The browser version of Demo 3 has a mode that uses committed fixtures. It also has a mode that fetches and verifies the currently published snapshot directly from [the public snapshot endpoint](https://snapshots.edgesentry.io/v1/latest/manifest.json).

## Demo 1: stopping a query that uses vocabulary the LLM made up

When an LLM assembles the intent of a query, plausible relationship or property names that are not in the vocabulary can slip in. A graph database usually runs a Cypher query containing such names without raising an error, and often returns an empty result. The caller cannot tell whether "there is no matching data" or "the query itself was wrong."

Demo 1 finds the vocabulary of an externally published SAMM model from a catalog, and blocks a query that contains an item outside that vocabulary before the query executes. In the offline reproduction (Stage 1), the demo follows the `urn:samm:` identifier referenced by the instance definition (`UASL_Instance.ttl`) from a static catalog. In the container setup (Stage 2), it does the same through a local ODS L4 Discovery Service (the JSON-RPC method `findDomainApplication`).

The Aspect Model it reaches (`UASL_AspectModel.ttl`) is not selected by file name. The demo checks that the `a samm:Aspect` declaration is unique and that the SHA-256 digest matches, and only then loads the file into Ontographia's SAMM adapter. Selecting by file name alone would not notice a different file with the same name, or a replaced file.

```text
[1. Catalog / Discovery Service]
  service URI ──(dcterms:conformsTo)──▶ urn:samm:com.uasl.service:1.2.0#UaslService
                                              │
[2. Load and verify the Aspect Model]         ▼
  UASL_AspectModel.ttl (SHA-256 check) ──▶ Ontographia SAMM adapter
                                              │
[3. Validate and compile the Intent JSON]     ▼
  ├── valid Intent (uasl-landing-ports.json) ──▶ parameterized Cypher 25 → run on Relate
  └── unknown term (uasl-unknown-term.json)  ──▶ rejected before execution:
                                                  "unknown relationship: landsAt" (exit 3)
```

A valid Intent is compiled into parameterized Cypher 25, executed on Relate, and returns a result table. An Intent that contains the relationship name `landsAt`, which is not in the vocabulary, is rejected before any Cypher is generated, with the structured error `unknown relationship: landsAt`. The CLI stops with exit code 3 (a validation or input error such as a vocabulary mismatch).

![Demo 1: a valid Intent runs, and an Intent with an unknown term is rejected before execution](https://raw.githubusercontent.com/yohei1126/writing/main/images/dataspace/2026-12-14-demo1-valid-vs-reject.png)

*Figure 1: Demo 1 rejecting an Intent with the unknown relationship `landsAt` before any Cypher is generated.*

The demo rejects the unknown term before execution and returns which word is missing from the vocabulary, so the caller can tell an empty result from a wrong query. A layer like this on the side that receives LLM output lets you check query safety separately from the connection specifications of a data space.

## Demo 2: wrong joins when bills of materials from two organizations are matched by name

When organization A and organization B each manage a bill of materials for the same product, one part can carry different names, and different parts can carry the same name. Joining automatically on part-name matches leads to a missed difference in the first case and a wrong join in the second. Neither raises an error, and both contaminate downstream data.

Demo 2 applies the same deterministic Ontographia query as Demo 1 to PLM data built from the public documentation of [FarmBot Genesis v1.7](https://github.com/FarmBot-Docs/farmbot-genesis). In Stage 1, the demo verifies the SHA-256 of the graph, the part provenance and the export files of a single organization (`org-a-farmbot`). It then runs the consistency rules (R1 to R9) across the EBOM, the assembly procedure (BOP) and the packing list.

In Stage 2, I prepared organization B (`org-b-farmbot`), with deliberate differences in specifications and quantities, and compared the two organizations through an explicit part mapping table (`org-a-to-org-b.parts.json`). **Across organizations, there is no automatic join by part-name match.** The name-based inference rule that is used within a single organization (R6) is also not applied between organizations.

```text
org-a graph (SHA-256 verified) ──┐
                                 ├──(org-a-to-org-b.parts.json: 148 entries)──▶ derived graph (458 nodes / 308 edges)
org-b graph (SHA-256 verified) ──┘                                                   │
  * R6 name-based inference is not applied across organizations                      ▼
  * a mapping table with contradictions or duplicates stops with exit 3     QuantityDifference / AbsenceDifference / UnmappedPart
```

Two examples from the actual results. The same name is not always the same part, and different names can refer to the same part. `Supergland` exists under the same name in both organization A and organization B. The mapping table has no entry for it, so the tool does not join the two, and reports both as `UnmappedPart`. In the other direction, organization A's `Seed Bin` and organization B's `Seed Container` have different names but are paired in the mapping table, so the tool detects the quantity difference (`1` and `2`) as a `QuantityDifference`. If the mapping table itself contains contradictions or duplicates, the run stops with exit code 3 (a validation or input error such as an inconsistent mapping) before the comparison starts.

The CLI (`npm run ods:bom-check:two-org -- --comparison org-a-vs-org-b`) and the browser version share the same JavaScript engine (`cross-org-core.mjs`). Each absence difference (`AbsenceDifference`), quantity difference (`QuantityDifference`) and unmapped part (`UnmappedPart`) comes back with the mapping table row number, the source file paths in both organizations, and the Cypher that was executed.

![Demo 2, Stage 2: result of comparing the BOM/BOP of two organizations](https://raw.githubusercontent.com/yohei1126/writing/main/images/dataspace/2026-12-14-demo2-two-org-diff.png)

*Figure 2: Demo 2, Stage 2 showing cross-organization BOM/BOP differences with mapping row numbers and source file paths.*

With this method, the databases of the two organizations do not need to be reshaped into one format. Stating the mapping table for the area where they collaborate is enough to extract differences mechanically. The tool's output stops at the fact and the evidence of where the two organizations' documents disagree. Which document is correct is decided by people and business processes.

The contrast between the two results matters. Supergland shows that the same name is not the same part (`UnmappedPart`), and Seed Bin / Seed Container shows that different names can be the same part (`QuantityDifference`). Naive name matching fails in both directions.

## Demo 3: using an external public snapshot without checking it

When you fetch a snapshot of public-dataset metadata from outside, the importing side has to check whether a file was modified in transit, whether the license permits reuse, and whether sources make conflicting claims. If you receive only the query result, none of that evidence stays with you.

Demo 3 fetches a Priora-published snapshot of robotics assets (metadata of public SO-101 datasets) directly from the browser over HTTPS, runs it through an acceptance check, and then queries it with provenance. If the catalog has no matching snapshot, the demo does not guess at a nearby candidate. It stops with exit code 2 (no matching snapshot).

```text
[1. Catalog search] "SO-101" ──▶ so101-public (no match: no guessing, stop with exit 2)
       │
[2. Acceptance check] SHA-256 of the pointer, manifest.json and every *.parquet, via Web Crypto
       │            └── any digest mismatch blocks the query result
       ▼
[3. Return with provenance] priora query result (Dataset ID / SPDX License / Asserting Source / Unresolved Conflicts)
```

The result rows include the dataset ID, the license normalized to SPDX form (`Apache-2.0`, or `NOASSERTION` when no license is stated), the URL of the source that asserted the relationship (`asserting_source`), and the IDs of unresolved conflicts (`unresolved_conflict_ids`, or `none`). **Unresolved conflicts are returned with the result instead of being hidden.** Downstream users and agents can then decide whether the data is usable as is, or whether a person should look at the conflict.

![Demo 3: live public snapshot fetched, Web Crypto verification passed, and the in-browser Parquet query result](https://raw.githubusercontent.com/yohei1126/writing/main/images/dataspace/2026-12-14-demo3-verified-results.png)

*Figure 3: Demo 3 verifying a live public snapshot via Web Crypto SHA-256 and querying the Parquet files in the browser with provenance.*

### Exit codes used in the demos

| Exit code | Meaning | Where it appears |
| :--- | :--- | :--- |
| 2 | No matching snapshot in the catalog | Demo 3 |
| 3 | Validation or input error (vocabulary mismatch, inconsistent mapping, and similar) | Demo 1 and Demo 2 |

## How the Demo 3 browser version fetches, verifies and queries the live snapshot

The Demo 3 browser version has two modes: "Offline Fixture (CI)," which uses committed fixtures, and "Live Public Snapshot (snapshots.edgesentry.io)," which fetches the currently published snapshot. The initial view is Offline Fixture.

When you switch to Live Public Snapshot, the browser first fetches [the live pointer manifest](https://snapshots.edgesentry.io/v1/latest/manifest.json) over HTTPS. It then fetches the `manifest.json` that the pointer refers to and the Parquet files: `nodes.parquet`, `edges.parquet`, `conflicts.parquet`, `search-index.parquet` and `skipped.parquet`. Before querying, it computes SHA-256 of each fetched file with the Web Crypto API (`crypto.subtle.digest`) and compares it with the recorded digest. If the digest recorded in the pointer disagrees with `manifest.json`, or if even one file does not match, the query is not run and the result is blocked.

Parquet files that pass verification are queried directly in browser memory. The displayed result table is therefore the result of querying the fetched and verified snapshot in the browser, and it is not an artifact generated at build time. Each row of the table shows `asserting_source`, unresolved conflicts and the license normalized to SPDX form.

In Offline Fixture mode, the browser runs the catalog search and the checksum verification every time, and the result table shows a JSON artifact that the real `priora` generated at build time. This keeps the result deterministic and reproducible in CI and offline environments that cannot use an external network, while the browser-side tamper detection gate (including Simulate tamper) still runs every time. A CI test confirms that this artifact keeps matching the output of the CLI command `ods:priora-query --query SO-101 --json`.

## How to try the three demos in the browser and the CLI

Open the [Ontographia & Priora — Deterministic Guardrails Demo](https://demo.edgesentry.io/ods/). In Demo 1, run the valid Intent and then the Intent with an unknown term, and compare how they are rejected. In Demo 2, switch between Stage 1 and Stage 2 and confirm that `Supergland` remains as an `UnmappedPart`. In Demo 3, switch to Live Public Snapshot to see the fetch, the verification and the in-browser query results, and enable Simulate tamper to modify the fetched `nodes.parquet` by one byte in memory and confirm that the SHA-256 check fails and the result is blocked.

To try your own Intents or a connection to a local ODS L4 Discovery Service container (Stage 2), clone [plm-relate-ontographia-demo](https://github.com/edgesentry/plm-relate-ontographia-demo) and run the CLI scripts below. The steps are in `ods/README.md` of that repository.

```bash
# Demo 1: query against SAMM vocabulary, and rejection of unknown terms
npm run ods:samm-query

# Demo 2: two-organization bill of materials comparison
npm run ods:bom-check:two-org -- --comparison org-a-vs-org-b

# Demo 3: snapshot verification and query with provenance
npm run ods:priora-query -- --query SO-101 --json
```

To use the same mechanism with your own ontology or public data, start from the [Ontographia](https://github.com/edgesentry/ontographia) and [Priora](https://github.com/edgesentry/priora) repositories and the [Ontographia documentation](https://edgesentry.github.io/ontographia/).

## Links

- Ontographia repository: <https://github.com/edgesentry/ontographia>
- Ontographia documentation: <https://edgesentry.github.io/ontographia/>
- Priora repository: <https://github.com/edgesentry/priora>
- Demo repository (CLI): <https://github.com/edgesentry/plm-relate-ontographia-demo>
- Browser demo: <https://demo.edgesentry.io/ods/>
- Demo video: <https://youtu.be/crKrPXSYfd8>
- Zenn article (Japanese original): [LLMの存在しない語彙・組織間の部品名ずれ・改ざんされた公開データを実行前に止める](https://zenn.dev/yohei/articles/2026-12-14-dataspace-plm-priora-demos)
