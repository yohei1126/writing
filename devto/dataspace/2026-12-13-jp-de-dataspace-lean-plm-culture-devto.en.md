---
title: "Ontologies as Boundary Constraints: Comparing German and Japanese Industrial Data Spaces"
published: false
tags: ontology, knowledgegraph, dataspace, manufacturing
canonical_url: https://www.linkedin.com/pulse/ontologies-boundary-constraints-comparing-german-japanese-onishi-job6c/
---

Connecting manufacturing data in a knowledge graph runs into a limit: accepting nodes and edges freely does not preserve traceability across design, simulation, quality assurance and production. What works is keeping internal diversity while validating meaning and contracts strictly only at the boundary.

Industrial data-sharing efforts in Europe and Japan converge on that same principle from different starting points: Germany's Catena-X and Manufacturing-X, the product architectures of SAP and Siemens, Open Data Spaces (ODS) promoted by Japan's IPA (Information-technology Promotion Agency, Japan), and Lean PLM from IVI (Industrial Value Chain Initiative, a Japanese industry consortium). None of them tries to force every participant into one database or one uniform schema.

I develop [Ontographia](https://github.com/edgesentry/ontographia), independent OSS by EdgeSentry designed to work alongside Open Data Spaces and Lean PLM concepts. It applies ontology constraints on the query side so the safe data exchange set up by German and Japanese data-space specifications carries through to safe AI use.

## From V-model knowledge graphs to industrial data spaces

I first worked with RDF and OWL as a student, drawn to inference and shared vocabularies. In manufacturing — connecting requirements, simulation (SPDM, Simulation Process and Data Management), testing and quality records along the V-model alongside PLM and BOM (bill of materials) use — what matters is operational rigor: reproducibility and evidence for audit and verification.

An online meetup of [Open Data Spaces (ODS)](https://www.ipa.go.jp/en/digital/opendataspaces/) showed where European open-source projects such as [Eclipse Dataspace Components (EDC)](https://eclipse-edc.github.io/) and [Eclipse BaSyx](https://eclipse.dev/basyx/) meet ontology-based semantic interoperability.

## How German specifications moved from reference models to an operating stack

German industrial digitalization shifted from concepts and reference models in the 2010s to distributed execution stacks in the 2020s.

[Plattform Industrie 4.0](https://www.plattform-i40.de/) first put forward RAMI 4.0 (Reference Architecture Model Industrie 4.0), organizing an industrial system along factory hierarchy, product lifecycle and architecture layers. The early Asset Administration Shell (AAS) and the IDS-RAM (International Data Spaces Reference Architecture Model) of [IDSA](https://kb.internationaldataspaces.org/external/ram/) (International Data Spaces Association) organized role division and security requirements for inter-company data sharing.

A reference architecture alone does not move data between companies. The Gaia-X Hub Austria white paper [Building a Dataspace: Technical Overview](https://www.gaia-x.at/wp-content/uploads/2023/04/WhitepaperGaiaX.pdf) (2023, section 1.4.1) notes that the early reference implementation, the Dataspace Connector, had limitations caused by coupling the control plane and the data plane.

[Catena-X](https://catena-x.net/), connecting automotive supply chains horizontally, addressed this, followed by Manufacturing-X across broader manufacturing and [Factory-X](https://factory-x.org/), which integrates shop-floor equipment and OT vertically. Here the specifications modularize into three implementation layers.

### Layer 1: control plane and data plane (Eclipse EDC)

The Gaia-X Hub Austria white paper describes the IDS-RAM connector as follows:

> Processes within Connectors are separated into two areas: the control plane and the data plane. The control plane is responsible for all processes leading up to and following a transaction: identity and access management; handling offers; creating, negotiating, and settling contracts; logging. The data plane's sole responsibility is to transfer data after a successful contract negotiation (observed by the control plane).

Eclipse Dataspace Components (EDC), at the core of Catena-X, implements this separation as the successor to the earlier Dataspace Connector. Separating contract management from transfer lets large volumes of manufacturing data move peer to peer without a central server.

### Layer 2: machine-readable contract negotiation and usage policy (DSP and ODRL)

The [Dataspace Protocol (DSP)](https://eclipse-dataspace-protocol-base.github.io/DataspaceProtocol/2025-1/) lets connectors from different vendors interoperate. It defines catalog publication using DCAT, and contract negotiation and usage policies using ODRL (Open Digital Rights Language). Who may use the data, for what purpose and until when are expressed in a machine-verifiable and enforceable form alongside the human-readable contract.

### Layer 3: semantic models as constraints (SAMM and AAS submodels)

Transfer alone does not make received JSON fields mean the same thing on both sides. That is the role of the Semantic Aspect Meta Model (SAMM), specified by [Eclipse ESMF](https://eclipse-esmf.github.io/samm-specification/2.1.0/), and AAS submodels standardized by the [IDTA](https://industrialdigitaltwin.org/en/content-hub/aasspecifications) (Industrial Digital Twin Association).

SAMM's design choice is notable for ontology implementers: it builds on RDF (Turtle) but defines its own vocabulary instead of building on OWL or RDFS, and embeds strict structural validation with SHACL (Shapes Constraint Language). The semantic model acts as a validator that deterministically rejects boundary-crossing data that fails the specification.

Regulatory and commercial pressures — Product Carbon Footprint (PCF) calculation and the EU Digital Product Passport (DPP) — drove this modularization into practice. The [Catena-X and OPC Foundation integration architecture white paper](https://catena-x.net/wp-content/uploads/2025/08/OPCF-Catena-X-Architecture-Whitepaper-v1.0.pdf) describes [MX Port](https://factory-x.org/) in Factory-X with five layers (Discovery, Access & Usage Control, Gate, Converter and Adapter) to connect the shop floor while reusing existing ERP, PLM, MES and OPC UA investments.

## What SAP and Siemens architectures show about defining boundaries

The same design principle appears in the product architectures of [SAP](https://www.sap.com/) and [Siemens](https://www.siemens.com/) from different layers of the stack.

### SAP: federated connection at the contract and DSP boundary

For SAP, centered on ERP and supply chain management, the traditional pattern consolidated business processes and data into core systems. In Catena-X, Manufacturing-X and Factory-X, companies cannot hand cost structures or design know-how to another company's cloud or a central platform operator. With data sovereignty as a premise, SAP's data-space integrations connect companies in a federated way across the Dataspace Protocol and usage-policy boundary instead of enclosing everything in one monolith. Extending Catena-X's horizontal collaboration to the shop floor in Factory-X keeps existing ERP and core data tied to external data spaces at a contract-defined boundary.

### Siemens: standardizing the boundary between OT/IT assets with AAS

Siemens spans factory automation and control (OT) as well as PLM, bridging heterogeneous shop-floor equipment and IT cloud/AI domains. Building on RAMI 4.0 and AAS, Siemens exposes hardware specifications, state and interfaces as standardized digital twins. In [Industrial Operations X](https://www.siemens.com/global/en/products/automation/topic-areas/industrial-operations-x.html) (part of Siemens Xcelerator), it targets IT/OT convergence across field, edge and cloud to move from fixed automation to modular, data-driven production. Each asset's boundary is made explicit through AAS submodels and open APIs so assets can be recombined like software modules, while leaving individual equipment control logic untouched.

### The shared trade-off

SAP's inter-company contract/DSP boundary and Siemens's OT/IT asset/AAS boundary sit at different layers, yet share one design decision: do not unify the other party's internal implementation. Specify only the interfaces, contracts, policies and asset definitions strictly at the boundary, and connect systems as loosely coupled federations.

## What Japan's Lean PLM and Open Data Spaces do differently

While Germany prioritized inter-company protocols, contracts and boundary payloads first, Lean PLM from IVI and Open Data Spaces (ODS) from IPA start from shop-floor coordination and non-uniform business processes.

### IVI's Lean PLM: a "loose standard" and two-way structuring of BOM, BOP and BOA

IVI (chaired by Prof. Yasuyuki Nishioka of Hosei University) proposes Lean PLM as a "loose standard" and has published it as a white paper, with technical specifications developed by a task force of Japanese manufacturers and IT vendors.

Large overseas PLM suites often assume a one-way flow from design (CAD/PDM) downstream. That clashes with iterative Japanese manufacturing, where design, production engineering and factory equipment refine products together. Against that background, IVI promotes a "loose standard" (*yuruyaka na hyojun*).

In a 2016 interview with Business+IT, Nishioka explained the core trade-off (my translation from the Japanese source): roughly 80% of the whole can be connected, while the final "screw-tightening" is left to each company ([source, in Japanese](https://www.sbbit.jp/article/cont1/32202)). Rather than forcing 100% uniform operations and databases, the collaborative area (about 80%) shared across companies and departments uses a lightweight standard model, while the competitive area (about 20% — line-specific jig conditions and tacit team-level adjustments) remains each company's strength.

Lean PLM concretizes this by linking the BOM (Bill of Materials, product structure), BOP (Bill of Process, manufacturing processes) and BOA (Bill of Assets, factory equipment and tooling) bidirectionally. Production-floor constraints and environmental/circular-economy requirements feed back to design in a lightweight structure rather than a monolithic PLM. Both ODS and Lean PLM have been presented at Hannover Messe in Germany, and interconnection with the European ecosystem has begun.

### IPA's Open Data Spaces: DPQM and the Linux Foundation

In April 2026, IPA's Digital Architecture Design Center (DADC, reorganized from August 1, 2026 as the "Digital & AI Systems Design Center") published its design philosophy for cross-company and cross-industry data collaboration: [Why Open Dataspaces](https://www.ipa.go.jp/digital/architecture/reports/open-dataspaces-design-philosophy.html) (in Japanese; author: Michitaka Tsuda).

A key design decision in the document is its "Minimal Yet Viable" principle, avoiding mandatory upfront adoption of a full protocol suite (my translation from the Japanese):

> Open Dataspaces does not impose the cost of conforming to the full protocol suite on the market. It values a "Minimal Yet Viable" design that lets participants opt in, according to market demands that rest on "Make Money, Save Money."

This rests on the detachability and backward compatibility of the four layers of ODS-RAM V1: `data`, `transaction`, `identity` and `semantics`. Participants adopt only the layers needed at their maturity stage. The reference connector, the ODS Flex Dataspace Connector (ODS-FDC), separates a control plane orchestrator from data plane modules and keeps logical compatibility with IDS-RAM in view.

For ontologists, the central mechanism is the **Double-Product Quanta Model (DPQM)**. Arguing that a data mesh's Data Product alone cannot solve interoperability, the document pairs it with an Ontology Product (my translation):

> To solve the interoperability problem of the Data Product, the AQ (architectural quantum) of the data mesh, Open Dataspaces newly introduces the concept of an "Ontology Product," which is two sides of one coin with the Data Product. A Data Product and an Ontology Product together make up the constituent unit, the AQ. (...) This AQ paradigm introduced in Open Dataspaces is called the Double-Product Quanta Model (DPQM).

The two layers apply opposite assumptions (my translation):

> Accordingly, Open Dataspaces takes a two-layer structure: it assumes OWA for the Ontology Product, and selectively introduces CWA for the Data Product.

Under OWA (Open World Assumption), an unstated fact is not immediately treated as false, allowing meaning to be extended. Under CWA (Closed World Assumption), missing or undefined elements fail strictly as errors. The document explains why manufacturing requires this split (my translation):

> In manufacturing, data structures for equipment, parts and processes are used over long periods. The "meaning" attached to them, however, keeps changing through revisions of quality standards, safety regulations and operational improvements.

Mixing structure and meaning in one schema causes regulatory or quality-standard revisions to cascade into historical data and downstream applications. DPQM isolates long-lived structure (Data Product) from evolving meaning (Ontology Product). It separates semantic extensibility (OWA on the Ontology Product) from structural strictness (selective CWA on the Data Product), so definitions can evolve without breaking historical data. DPQM's CWA side is one example of a boundary check.

On December 7, 2026, IPA and The Linux Foundation signed an MOU to establish the "Open Data Spaces Foundation" (tentative name) as a Directed Fund under the Linux Foundation, placing ODS specifications and open-source projects under neutral, vendor- and country-independent governance ([IPA press release](https://www.ipa.go.jp/pressrelease/2026/press20261207.html), in Japanese). The planned fund would place a Japanese data-space architecture under a neutral international open-source foundation alongside the European Eclipse Foundation ecosystem.

![Correspondence map of German and Japanese industrial data space and PLM architectures](https://raw.githubusercontent.com/yohei1126/writing/main/images/dataspace/2026-12-13-jp-de-dataspace-architecture-map.en.png)

*Figure 1: Correspondence map of German and Japanese industrial data space and PLM architectures across governance, semantic, protocol, and shop-floor layers.*

## Who protects which boundary against what

The five entries below sit at different layers (inter-company exchange, payload, shop floor, data product and AI query) and each guards against a different threat. They are listed side by side to compare roles, not because they operate at the same layer.

- **Eclipse EDC, DSP and ODRL** protect the inter-company exchange boundary against unauthorized access and policy violations by separating control-plane contract negotiation from data-plane transfer.
- **SAMM with SHACL, and AAS submodels**, protect the payload and OT/IT asset boundary against structural and semantic mismatches before data crosses between systems.
- **IVI Lean PLM** (80% collaborative / 20% competitive across BOM, BOP and BOA) protects the shop-floor and supplier boundary against over-standardization, keeping local process know-how intact while aligning shared links.
- **IPA ODS (DPQM: Ontology Product under OWA + Data Product under selective CWA)** protects the data-product boundary against cascading schema breakage when quality standards or regulations change.
- **Ontographia** protects the AI/consumer query boundary against hallucinated vocabulary and raw query injection by validating Intent JSON against an ontology before compiling parameterized Cypher 25.

## Why the German and Japanese approaches differ

The divergence reflects design choices shaped by industrial structure and where manufacturing competitiveness sits. The common cliché that Germany is digital and ahead while Japan is analog and behind misses the point: the difference is not the speed of digitalization.

Germany's automotive and machinery ecosystems combine modularized parts and equipment across multi-tier supply chains, making it natural to codify inter-company and inter-process boundaries as contracts, protocols and asset specifications first. EU environmental rules (PCF and DPP) reinforced that top-down path: institutionalize the boundary contract and submodel first, and enforce them strictly with standard protocols (DSP, ODRL, SAMM).

Japanese manufacturing competes through high-mix low-volume production, build-to-order work and *suriawase* (tightly coupled, iterative mutual adjustment across BOM, BOP and BOA). Fixing machining conditions and inspection know-how in a 100% rigid schema upfront erodes that strength. That is why Lean PLM standardizes only the 80% collaborative area, and why ODS separates detachable adoption layers and splits data structure from meaning via DPQM.

Global manufacturing supply chains already tie German and Japanese industry together and are unlikely to converge on a single standard. In my view, practical interoperability between the European Catena-X / AAS / DSP stack and Japanese ODS / DPQM / Lean PLM through an intermediate layer between semantics and protocols is the more realistic path forward.

| Layer or aspect | Europe and Germany (Catena-X / AAS) | Japan (IPA ODS / IVI Lean PLM) | AI and consumer-side boundary (Ontographia) |
| :--- | :--- | :--- | :--- |
| **Main target** | Data exchange between companies, and the OT/IT boundary | On-site adjustment and multi-tier data collaboration | The path for AI queries into a knowledge graph |
| **How the boundary is drawn** | Contracts (DSP/ODRL) and asset specifications are written down | About 80% in a common model, 20% kept on site | Intent extraction (LLM) is separated from query generation |
| **Meaning and structure** | Aspect Models per use case (SAMM) | Stable structure (Data) and changing meaning (Ontology) | The vocabulary needed for each question is taken as a dynamic subset |
| **Validation guardrail** | Boundary payload validation with SHACL | Selective CWA validation on the Data Product side | Deterministic validation by ontology matching |

## Where an ontology works as a constraint: an implementation check

The engineering problem is joining internal flexibility (Japan's 20% on-site discretion, OWA) with boundary strictness (Europe's contracts and regulatory validation, CWA).

![Two-layer OWA and CWA structure at the boundary](https://raw.githubusercontent.com/yohei1126/writing/main/images/dataspace/2026-12-13-owa-cwa-boundary-guardrail.en.png)

*Figure 2: Two-layer structure in which OWA (meaning extension) works inside and CWA (deterministic validation) works at the boundary, with a boundary guardrail in between.*

European SAMM validates Aspect Models with SHACL on RDF. In DPQM, Japan's ODS applies OWA to the Ontology Product because vocabulary and meaning keep changing and an unstated fact should not be read as false, and applies CWA selectively to the Data Product because its structure acts as a contract where a missing or undefined element must fail as an error. Both converge on the same architectural pattern: allow flexibility and meaning extension inside an organization (OWA), and enforce deterministic validation (CWA) at the boundary where data is handed over or a query is executed.

The structural link to query generation is that the same vocabulary and schema constraints validated at a data-exchange boundary can be reused and enforced on the consumer side when an AI agent or user queries the resulting knowledge graph. Ontographia is not a data space connector and does not implement EDC, DSP or ODS protocols; SAMM Aspect Models can already be loaded as ontologies (its SAMM adapter ingests `.ttl` files into the Canonical Ontology Model). Its implemented pipeline loads an ontology, narrows the vocabulary dynamically per question, accepts only an Intent JSON from the LLM (never raw Cypher), validates that Intent in Rust against the ontology and compiles parameterized Cypher 25 for Neo4j. Reusing data-space boundary schemas such as SAMM Aspect Models or Ontology Products directly as that consumer-side guardrail is the architectural direction this enables, rather than a built-in connector feature today.

In an end-to-end run with the published package (`ontographia[llm]==0.1.6`, where the LLM Intent layer is marked experimental) connected to Gemini 3.7 Flash and a local Neo4j ([CLI log](https://github.com/edgesentry/ontographia/blob/main/examples/e2e/v0.1.6-gemini/cli_run2_output.txt)), the validator rejected an Intent that used a property not defined on the `Supplier` class, before any Cypher was generated:

```text
[1. Blocking a nonexistent property (CLI validation log)]
  Result: no Cypher is issued, and the invalid query is blocked before it reaches Neo4j
```

A harder failure mode occurs when an LLM picks a property that exists in the ontology and is syntactically valid, yet semantically wrong for the question — for example, confusing `name` and `PlantName` in manufacturing data. Static validation lets such terms through.

To measure this silent error, the [Track A evaluation](https://edgesentry.github.io/ontographia/evaluation/#track-a-distractor-ontology-stress-test) injects similar distractor terms and scales the ontology to 16 (`small`), 200 (`mid`) and 2,000 (`large`) properties, passing 40 deliberately wrong but vocabulary-valid Intents through the validator. At `small`, 0 of 40 passed compilation. At `mid` and `large`, 40 deliberately wrong but vocabulary-valid Intents all passed validation and compiled to Cypher.

```text
[2. A real but semantically wrong property slips through (Track A) vs. live Property Hit]
  Static check: 40 deliberately wrong but vocabulary-valid Intents all compiled at mid and large
  Live run (Gemini 3.7 Flash, large ~2,000 properties, 40 manufacturing gold Intents):
    Property Hit (fraction of gold (alias, property) pairs in predicted Intent)
    rose from 0.65 (full ontology) to 0.95 (+30pt) with dynamic subset + fallback
    (subset_fallback); subsetting without fallback reached 0.6125.
```

Static validation at the boundary (CWA) is therefore necessary but insufficient by itself. Safety comes from combining context scoping (per-use-case SAMM Aspect Models, DPQM Ontology Products per Data Product, or dynamic vocabulary subsets) with deterministic validation ([v0.1.6 evaluation baseline](https://github.com/edgesentry/ontographia/blob/main/examples/llm/eval/baselines/gemini_3.7_vs_3.8_v0.1.6.md)). Under `subset_fallback`, it switches to the full schema when the exact-match subset is empty or misses classes or relationships the question needs, whereas subset-only has no such recovery; the run report notes that single-mode results that day were lower than an earlier baseline and the cause was not isolated. Limits remain: subsetting does not stop wrong choices among remaining candidates or catch errors in source data, and cross-border interoperability still faces mapping maintenance costs, connector burden on SMEs and contract friction.

## Three questions for design review

Germany starts from inter-company protocol, contract and payload validation (EDC, DSP, SAMM); Japan starts from shop-floor coordination, non-uniform processes and separating structure from meaning (Lean PLM BOM/BOP/BOA, ODS). Reviewing an internal PLM, SPDM, knowledge graph or data platform against both perspectives comes down to three questions:

1. **Are container schema changes and revisions of meaning kept in separate lifecycles?** Embedding quality or regulatory interpretations into physical part/process tables causes every rule revision to cascade downstream. Separating Data Product structure from Ontology Product meaning lets definitions evolve without breaking historical data.

2. **Is the line between the "80% to share" and the "20% to keep on site" agreed before rollout?** Forcing all of BOM, BOP and BOA into one rigid schema erases shop-floor know-how or creates unmaintainable customization.

3. **Is a deterministic validator placed at the exit of the LLM or free-form input?** Generative AI works well for exploration and intent extraction, but quality assurance and supply-chain evidence paths require a deterministic gate (SHACL, ODRL or ontology matching) before execution so unknown terms and contract violations are stopped with audit evidence. Data-exchange contracts and payload validation (ODRL, SHACL) and query or inference boundary constraints (Ontographia) operate at different layers, yet share the same principle of a deterministic gate at the boundary.

## Links

- Japanese original on Zenn: [知識グラフの制約から読み解く日独の産業データ空間](https://zenn.dev/yohei/articles/2026-12-13-jp-de-dataspace-lean-plm-culture)
- Ontographia: [repository](https://github.com/edgesentry/ontographia), [documentation](https://edgesentry.github.io/ontographia/)
- Open Data Spaces (IPA): <https://www.ipa.go.jp/en/digital/opendataspaces/>
- IVI: <https://iv-i.org/>
