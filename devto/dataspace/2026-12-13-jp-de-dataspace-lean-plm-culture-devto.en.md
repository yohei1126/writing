---
title: "Ontologies as Boundary Constraints: Comparing German and Japanese Industrial Data Spaces"
published: false
tags: ontology, knowledgegraph, dataspace, manufacturing
canonical_url: CANONICAL_LINKEDIN_URL
---

Connecting manufacturing data in a knowledge graph runs into a limit. Adding nodes and edges freely does not keep traceability intact across design, simulation, quality assurance and production. What I needed was an ontology placed at the boundary, acting as schema constraints and a deterministic validation guardrail. A graph that accepts anything gave me no such guarantee.

With that problem in mind, I looked again at industrial data-sharing efforts in Europe and Japan. Several developments that looked unrelated turned out to follow one line: Germany's Catena-X and Manufacturing-X, the product thinking of SAP and Siemens, Open Data Spaces (ODS) promoted by Japan's IPA, and Lean PLM from IVI. IPA is the Information-technology Promotion Agency, Japan. IVI is the Industrial Value Chain Initiative, a Japanese industry consortium. None of these efforts tries to unify everything into one database or one standard. Each keeps internal diversity and verifies only the meaning and the contracts at the boundary, and it does so strictly.

I develop an open-source tool called [Ontographia](https://github.com/edgesentry/ontographia). It is independent OSS by EdgeSentry, designed to work alongside Open Data Spaces and Lean PLM concepts. It is not a data space connector and does not implement any of the specifications discussed here. It covers the consumer side: where an AI agent or a person queries a knowledge graph.

The European stack (EDC, DSP, SAMM) handles data exchange between companies, contracts and payload validation. Japan's ODS (with its DPQM model) and Lean PLM address the separation of data structure from meaning, and flexible on-site adjustment. Once data is connected this way, a gap remains when someone queries it through natural language or an AI. An LLM may write a property name that does not exist, or pick the wrong item from a very large vocabulary. Ontographia lets the LLM extract only the query intent. A deterministic pipeline then matches the intent against the ontology, narrows the vocabulary dynamically and builds the query. In this way, Ontographia helps carry the safe data exchange that the German and Japanese specifications set up through to safe AI use.

## How my knowledge graph work connects to these data spaces

I first met the Semantic Web as a student, in a part-time job doing research and application development with RDF and OWL. I was drawn to inference and shared vocabularies. What manufacturing needs today is more mundane: reproducibility and evidence.

At work I build knowledge graphs that connect the product development lifecycle along the V-model, including SPDM (Simulation Process and Data Management) and product quality assurance. They carry traceability from requirements through analysis and testing to quality records. Another team in my company builds a knowledge graph for PLM, so I have followed PLM and BOM (bill of materials) use closely as well.

When I combine generative AI with a knowledge graph in this setting, free-form query generation lets nonexistent property names and wrong relationships slip in. I therefore tested a design in which the LLM only extracts the intent of a question, and the database query is assembled by a deterministic pipeline constrained by the ontology. I have written about that design and built Ontographia around it.

A turning point came when I was invited to a regular meetup of [Open Data Spaces (ODS)](https://www.ipa.go.jp/en/digital/opendataspaces/), promoted by IPA, online. The discussion showed me where the European open-source projects, such as [Eclipse Dataspace Components (EDC)](https://eclipse-edc.github.io/) and [Eclipse BaSyx](https://eclipse.dev/basyx/), and ontology-based semantic interoperability meet.

IVI (chaired by Prof. N. of Hosei University) has also proposed Lean PLM, built around the idea of a "loose standard", and published it as a white paper. ODS and Lean PLM have been presented at Hannover Messe in Germany, and interconnection with the European ecosystem has begun. On December 7, 2026, IPA and The Linux Foundation signed a memorandum of understanding (MOU) toward establishing a neutral open-source governance body, the "Open Data Spaces Foundation" (tentative name) ([IPA press release](https://www.ipa.go.jp/pressrelease/2026/press20261207.html), in Japanese).

The rest of this article compares three things in turn: how the German specifications evolved, the product thinking of SAP and Siemens, and the design principles of ODS and Lean PLM. It ends with an implementation check on constraints, and three questions for design review.

## How German specifications moved from reference models to an operating stack

German industrial digitalization shifted from a period of concepts and reference models in the 2010s to a period of distributed execution stacks in the 2020s.

[Plattform Industrie 4.0](https://www.plattform-i40.de/) first put forward RAMI 4.0 (Reference Architecture Model Industrie 4.0). It organizes an industrial system along three axes: factory hierarchy, product lifecycle and architecture layers. The early Asset Administration Shell (AAS), conceived around the same time, and the IDS-RAM (International Data Spaces Reference Architecture Model) of [IDSA](https://kb.internationaldataspaces.org/external/ram/) (International Data Spaces Association) also mattered. They organized the division of roles and the security requirements of inter-company data sharing.

A reference architecture alone does not move data between companies. The Gaia-X Hub Austria white paper [Building a Dataspace: Technical Overview](https://www.gaia-x.at/wp-content/uploads/2023/04/WhitepaperGaiaX.pdf) (2023, section 1.4.1) points out that the early reference implementation, the Dataspace Connector, had limitations caused by coupling the control plane and the data plane.

[Catena-X](https://catena-x.net/), which connects automotive supply chains horizontally, addressed this. It was followed by Manufacturing-X, which extends the results across manufacturing, and by [Factory-X](https://factory-x.org/), which integrates the shop floor (equipment and OT) vertically. At this point the specifications are modularized into three implementation layers instead of a conceptual diagram.

### Layer 1: control plane and data plane (Eclipse EDC)

The Gaia-X Hub Austria white paper describes the IDS-RAM connector as follows:

> Processes within Connectors are separated into two areas: the control plane and the data plane. The control plane is responsible for all processes leading up to and following a transaction: identity and access management; handling offers; creating, negotiating, and settling contracts; logging. The data plane's sole responsibility is to transfer data after a successful contract negotiation (observed by the control plane).

Eclipse Dataspace Components (EDC), at the core of Catena-X, implements this separation as the successor to the earlier Dataspace Connector. Because contract management and transfer are separate, large volumes of manufacturing data can move peer to peer without being collected on a central server.

### Layer 2: machine-readable contract negotiation and usage policy (DSP and ODRL)

The [Dataspace Protocol (DSP)](https://eclipse-dataspace-protocol-base.github.io/DataspaceProtocol/2025-1/) is the communication protocol that lets connectors from different vendors interoperate. It defines catalog publication using DCAT, and a protocol for expressing usage policies and negotiating contracts using ODRL (Open Digital Rights Language). Conditions such as who may use the data, for what purpose and until when are expressed in a form that machines can verify and enforce, in addition to the human-readable contract. That is the main difference from the previous generation.

### Layer 3: semantic models as constraints (SAMM and AAS submodels)

Even with transfer in place, systems cannot interoperate unless the fields in the received JSON mean the same thing on both sides. This is the role of the Semantic Aspect Meta Model (SAMM), specified by [Eclipse ESMF](https://eclipse-esmf.github.io/samm-specification/2.1.0/), and of the AAS submodels standardized by the [IDTA](https://industrialdigitaltwin.org/en/content-hub/aasspecifications) (Industrial Digital Twin Association).

For an ontology implementer, the design decision in SAMM is the interesting part. SAMM uses RDF (Turtle) as its foundation but defines its own vocabulary instead of building on OWL or RDFS, and it builds in strict structural validation with SHACL (Shapes Constraint Language). The semantic model is therefore more than a dictionary of concepts. It works as a validator that deterministically rejects data crossing the boundary when the data does not match the specification.

Regulatory and commercial requirements pushed this modularization into practice. Product carbon footprint (PCF) calculation and the EU Digital Product Passport (DPP) require evidence-carrying data to pass across supply chains. The [Catena-X and OPC Foundation integration architecture white paper](https://catena-x.net/wp-content/uploads/2025/08/OPCF-Catena-X-Architecture-Whitepaper-v1.0.pdf) describes the integration concept that connects the shop floor to data spaces in Factory-X, [MX Port](https://factory-x.org/), with five layers: Discovery, Access & Usage Control, Gate, Converter and Adapter. It is designed to reuse existing ERP, PLM, MES and OPC UA investments.

## What SAP and Siemens products show about defining boundaries

The same direction appears in the product thinking of [SAP](https://www.sap.com/) and [Siemens](https://www.siemens.com/). The two companies stand in different places, and my reading is that the underlying principle is the same.

### SAP: federated connection at the contract and DSP boundary

For SAP, with ERP and supply chain management at its center, the traditional approach has been to consolidate business processes and data into its own core systems. In Catena-X, Manufacturing-X and Factory-X, SAP's stance appears different. Companies cannot hand their cost information or design know-how to another company's cloud or to a large platform operator. My reading is that SAP has moved, with data sovereignty as a premise, toward connecting companies in a federated way across the boundary of the Dataspace Protocol and usage policies, in place of enclosing everything in its own monolith. Bringing the horizontal automotive supply chain collaboration proven in Catena-X down to the shop floor through Factory-X follows the same idea: existing ERP and core data are tied to external data spaces at a boundary defined by contract.

### Siemens: standardizing the boundary between OT/IT assets with AAS

Siemens has both factory automation and control (OT) and PLM. What it faces is the gap between countless machines, equipment and parts on the floor and the IT domain that includes cloud and AI.

Siemens builds on RAMI 4.0 and AAS and works to expose the specifications, state and interfaces of hardware products and equipment as standardized digital twins. In [Industrial Operations X](https://www.siemens.com/global/en/products/automation/topic-areas/industrial-operations-x.html), a core part of the Siemens Xcelerator portfolio, it describes IT/OT convergence across field, edge and cloud, to move from fixed automated production to adaptive, modular and data-driven production. As I read it, the aim there is to make the boundary of each asset explicit through AAS submodels and open APIs, so that assets can be recombined as modules in the way software is. The internal control logic of individual equipment is left alone.

### What the two share

SAP's "inter-company contract and DSP boundary" and Siemens's "OT/IT asset and AAS boundary" sit at different layers and rest on the same design principle: do not try to unify the other party's internal implementation. Write down only the interfaces, contracts, policies and asset definitions at the boundary, strictly, and connect the systems as loosely coupled federations. Writing the boundary down is the backbone of German industrial architecture.

## What Japan's Lean PLM and Open Data Spaces do differently

The European framework put the definition and institutionalization of boundaries first. Two large movements in Japan come from a different concern: Lean PLM from IVI, and Open Data Spaces (ODS) from IPA.

### IVI's Lean PLM: a "loose standard" and two-way structuring of BOM, BOP and BOA

Lean PLM is proposed by IVI's chairman and others, and its technical specification is being developed by a task force of Japanese manufacturers and IT vendors.

Large PLM products from overseas vendors often assume a division of labor in which design (CAD/PDM) flows strictly downstream. This can fit poorly with a habit of Japanese manufacturing: refining a product by going back and forth between design, production engineering and factory equipment. IVI has consistently promoted the "loose standard" (yuruyaka na hyojun) against that background.

The idea is simple. In a 2016 interview with Business+IT, IVI's chairman said (my translation) that about 80% of the whole can be connected, and the last screw-tightening is left to each company ([source, in Japanese](https://www.sbbit.jp/article/cont1/32202)). The approach is to avoid making operations and databases 100% uniform. Instead, the collaborative area (about 80%) that should be shared with other companies and departments is connected with a lightweight standard model. The competitive area (the remaining 20% or so) stays with each company as its strength. Jig conditions on a particular line, and the tacit knowledge used when adjusting between teams, belong to that area.

Lean PLM turns this into concrete data structures. It links the BOM (Bill of Materials) of the product structure, the BOP (Bill of Process) of the manufacturing processes and the BOA (Bill of Assets) of factory equipment and tooling in both directions. Production-side constraints and requirements from the environment and the circular economy can be fed back to design, instead of information flowing one way from design to production. The point is to build this in a lightweight way, without a huge monolithic PLM. The specification was presented at Hannover Messe and is positioned as a proposal from Japan that engages with European standardization.

### IPA's Open Data Spaces: DPQM and the Linux Foundation

IPA's Digital Architecture Design Center (DADC) published its design philosophy for a platform for data collaboration across companies and industries in April 2026: [Why Open Dataspaces](https://www.ipa.go.jp/digital/architecture/reports/open-dataspaces-design-philosophy.html) (in Japanese; author: T.). DADC has been reorganized, from August 1, 2026, as the "Digital & AI Systems Design Center". The document redefines a data space from a different angle.

A distinctive point of the ODS design guidance is its "Minimal Yet Viable" principle. Participants are not forced to conform to the full suite of specifications at once. The document says the following (my translation from the Japanese):

> Open Dataspaces does not impose the cost of conforming to the full protocol suite on the market. It values a "Minimal Yet Viable" design that lets participants opt in, according to market demands that rest on "Make Money, Save Money".

This rests on the detachability and backward compatibility of the four layers of ODS-RAM V1: `data`, `transaction`, `identity` and `semantics`. Only the layers a data space needs at its stage of maturity can be adopted. The reference connector, the ODS Flex Dataspace Connector (ODS-FDC), is itself split into a control plane orchestrator and data plane modules. The design also keeps some logical compatibility with IDS-RAM in mind.

For ontologists, the central concept is the **Double-Product Quanta Model (DPQM)**. The document argues that the Data Product, the smallest unit of a data mesh, does not solve interoperability on its own, and introduces a two-layer structure (my translation):

> To solve the interoperability problem of the Data Product, the AQ (architectural quantum) of the data mesh, Open Dataspaces newly introduces the concept of an "Ontology Product", which is two sides of one coin with the Data Product. A Data Product and an Ontology Product together make up the constituent unit, the AQ. (...) This AQ paradigm introduced in Open Dataspaces is called the Double-Product Quanta Model (DPQM).

The document then describes how the two layers use different assumptions (my translation):

> Accordingly, Open Dataspaces takes a two-layer structure: it assumes OWA for the Ontology Product, and selectively introduces CWA for the Data Product.

OWA is the Open World Assumption: a fact that is not stated is not immediately treated as false, and extension of meaning is allowed. CWA is the Closed World Assumption: anything absent from the definition, and anything missing, is checked strictly as an error. The document gives this reason why the split matters in manufacturing (my translation):

> In manufacturing, data structures for equipment, parts and processes are used over long periods. The "meaning" attached to them, however, keeps changing through revisions of quality standards, safety regulations and operational improvements.

In conventional information systems, data structure and meaning were mixed in a single schema. Each time the meaning of a quality standard or a regulation changed, changes cascaded into past data and downstream applications. DPQM tries to cut that cascade by separating the long-lived data structure (Data Product) from the meaning that keeps changing (Ontology Product).

On December 7, 2026, IPA and The Linux Foundation signed an MOU to establish the "Open Data Spaces Foundation" (tentative name) as a Directed Fund under the Linux Foundation. The purpose is to run the ODS specifications and the open-source projects around them under neutral governance that does not depend on a specific vendor or country ([IPA press release](https://www.ipa.go.jp/pressrelease/2026/press20261207.html), in Japanese).

My reading is that a Japanese architecture is now connected to a neutral international open-source foundation, alongside the European Eclipse Foundation ecosystem.

![Correspondence map of German and Japanese industrial data space and PLM architectures, with the Eclipse and Linux Foundation open-source layer, semantic models, contract and transfer protocols, and enterprise systems and the shop floor shown as four rows. Labels in the figure are in Japanese.](https://raw.githubusercontent.com/yohei1126/zenn/main/images/2026-12-13-jp-de-dataspace-architecture-map.png)

## Why the German and Japanese approaches to data spaces differ

I read the difference between the two sides as design choices that follow from industrial structure and from the source of manufacturing competitiveness. The common cliché that Germany is digital and ahead while Japan is analog and behind does not describe this accurately: the difference is not the speed of digitalization. The German automotive and machinery ecosystems combine modularized parts and equipment across multi-tier supply chains. That structure makes it easy to write the boundaries between companies and between processes as specifications, contracts and interfaces. EU environmental regulation (PCF and DPP) was added on top. The evolution toward Catena-X and AAS has therefore been somewhat top-down: institutionalize the contract and submodel at the boundary first, and run it strictly with standard protocols (DSP, ODRL, SAMM).

Japanese manufacturing has placed its competitiveness in high-mix low-volume production, build-to-order work, and *suriawase*: tightly coupled, iterative mutual adjustment between design (BOM), process (BOP) and equipment (BOA). Machining conditions and inspection know-how on the floor lose their strength if they are fixed in a 100% standard schema in advance. This is why IVI's Lean PLM connects loosely only the 80% collaborative area and leaves the 20% competitive area on site. It is also why IPA's ODS reached a design with detachability for staged adoption, and DPQM, which separates data structure from meaning.

My expectation is that global manufacturing supply chains will not converge on one of these standards. German and Japanese industries are already closely tied through supply chains. I think the most plausible outcome is that the "European Catena-X / AAS / DSP stack" and the "Japanese ODS / DPQM / Lean PLM" coexist and interoperate through an intermediate layer between the semantic layer and the protocol layer. This is my view, not a claim drawn from the sources above.

| Layer or aspect | Europe and Germany (Catena-X / AAS) | Japan (IPA ODS / IVI Lean PLM) | AI and consumer-side boundary (Ontographia) |
| :--- | :--- | :--- | :--- |
| **Main target** | Data exchange between companies, and the OT/IT boundary | On-site adjustment and multi-tier data collaboration | The path for AI queries into a knowledge graph |
| **How the boundary is drawn** | Contracts (DSP/ODRL) and asset specifications are written down | About 80% in a common model, 20% kept on site | Intent extraction (LLM) is separated from query generation |
| **Meaning and structure** | Aspect Models per use case (SAMM) | Stable structure (Data) and changing meaning (Ontology) | The vocabulary needed for each question is taken as a dynamic subset |
| **Validation guardrail** | Boundary payload validation with SHACL | Selective CWA validation on the Data Product side | Deterministic validation by ontology matching |

## Where an ontology works as a constraint: an implementation check

The question is how engineering can join "flexibility inside (the 20% on site in Japan, OWA)" with "strictness at the boundary (European contracts and regulatory response, CWA)". This is where my own work, ontology as a constraint in knowledge graphs, applies directly.

![Two-layer structure in which OWA (extension of meaning) works inside and CWA (deterministic validation) works at the boundary, with a boundary guardrail in between. Labels in the figure are in Japanese.](https://raw.githubusercontent.com/yohei1126/zenn/main/images/2026-12-13-owa-cwa-boundary-guardrail.png)

European SAMM validates the conformance of an Aspect Model with SHACL on RDF. Japan's ODS separates the Ontology Product (OWA) from the Data Product (selective CWA) in DPQM. Both arrive at one architecture pattern: allow meaning to be extended, and stop invalid data with deterministic schema constraints at runtime when crossing a system boundary.

I checked the importance of the same structure with Ontographia. Ontographia is independent of ODS and Catena-X, and is OSS for querying an in-house knowledge graph. It does not let the LLM write raw Cypher. The LLM outputs only an Intent JSON that expresses the intent of the question. A deterministic pipeline written in Rust matches and validates the Intent against the ontology, and then builds parameterized Cypher.

In an end-to-end run with the published package (`ontographia[llm]==0.1.6`) connected to Gemini 3.7 Flash and a local Neo4j ([CLI log](https://github.com/edgesentry/ontographia/blob/main/examples/e2e/v0.1.6-gemini/cli_run2_output.txt)), I confirmed that a nonexistent property name is blocked before it reaches the database.

```text
[1. Blocking a nonexistent property (CLI validation log)]
  Error: validation error: unknown property 'name Chad - wait, fix to name: supplier_name' on class 'Supplier'
  Result: no Cypher is issued, and the invalid query is blocked before it reaches Neo4j
```

A harder case in practice is an LLM choosing a property that exists in the ontology and is syntactically correct, yet semantically wrong for the context of the question. For example, when similar but different vocabulary such as `name` and `PlantName` coexist in manufacturing data, static validation judges the property to be real vocabulary and lets it through.

To isolate this silent wrong answer, the [Track A evaluation](https://edgesentry.github.io/ontographia/evaluation/#track-a-distractor-ontology-stress-test) injects similar vocabulary (distractors) and grows the ontology to 16 (`small`), 200 (`mid`) and 2,000 (`large`) properties. It passes 40 Intents that deliberately choose a wrong but existing property through the validator. At `small`, 0 of 40 passed compilation. At `mid` and `large`, all 40 of 40 slipped through static validation.

```text
[2. A real but semantically wrong property slips through (Track A)]
  Condition: wrong existing properties chosen under large (2,000 properties, distractors injected)
  Result: 40/40 pass as "valid by schema" (static validation alone cannot stop semantic errors)
  Countermeasure: give only the vocabulary relevant to the question, as a dynamic subset with
        fallback (subset_fallback). In the v0.1.6 Gemini 3.7 Flash large condition, the score
        rose from 0.65 with the full ontology to 0.95 (+30pt).
        Subset alone, without the fallback, reached only 0.6125.
```

Static validation at the boundary (CWA) is therefore insufficient by itself. The design also needs to cut the vocabulary and context that may be referenced at the boundary into small pieces per purpose (a submodel, or a dynamic subset), and the safety comes from having both ([v0.1.6 evaluation baseline](https://github.com/edgesentry/ontographia/blob/main/examples/llm/eval/baselines/gemini_3.7_vs_3.8_v0.1.6.md)). European SAMM splits the model into per-use-case Aspect Models and validates them with SHACL, instead of using one large general-purpose ontology. ODS's DPQM pairs an Ontology Product with each Data Product. Both can be explained as the combination of "cutting out context" and "deterministic validation".

This approach has limits. Reducing confusing vocabulary through subsetting does not prevent a wrong choice among the remaining candidates, and it does not catch factual errors in the source data. In German-Japanese data space interoperability, the cost of maintaining vocabulary mappings, the burden on small and medium suppliers of operating connectors and policy management, and friction in inter-company contract practice remain as real obstacles.

Even so, I think the separation is a common foundation for connecting to either ecosystem when AI agents access manufacturing data. Inside the boundary, natural language and on-site models stay flexible. Just before crossing the boundary, ontology constraints validate deterministically and leave evidence.

## Three questions for design review

When designing an in-house PLM, SPDM, knowledge graph or data platform, the German and Japanese contrast turns into three review questions.

1. **Are schema changes to the container and revisions of meaning kept in separate repositories or lifecycles?** If the interpretation for quality standards or regulations is embedded directly in the physical data structures of parts, equipment and processes (the Data Product), every regulatory revision cascades into downstream aggregation and applications. A boundary where only the definition of meaning can be updated independently lets you respond to new regulations and AI use without breaking existing data.

2. **Has the line between the "80% to share" and the "20% to keep on site" been agreed before the system is introduced?** Forcing all of BOM, BOP and BOA into one standard schema either loses the know-how from on-site adjustment or becomes unmaintainable through heavy customization. Deciding first to cut out only the items handed to outside parties or other departments as the minimal standard (the 80%), and to leave machining conditions and jig adjustment (the 20%) to on-site discretion, determines the return on investment.

3. **Is a deterministic validator placed at the exit of the LLM or free-form data?** Intent interpretation and search by generative AI are useful for exploration. In quality assurance and supply chain evidence paths, their output cannot go straight to a database or to a partner's system. A deterministic validation layer such as SHACL, ODRL or ontology matching just before the boundary, which stops unknown terms and contract violations before execution, gives you both flexibility and auditability.

## Links

- Japanese original on Zenn: [知識グラフの制約から読み解く日独の産業データ空間](https://zenn.dev/yohei/articles/2026-12-13-jp-de-dataspace-lean-plm-culture)
- Ontographia: [repository](https://github.com/edgesentry/ontographia), [documentation](https://edgesentry.github.io/ontographia/)
- Open Data Spaces (IPA): <https://www.ipa.go.jp/en/digital/opendataspaces/>
- IVI: <https://iv-i.org/>
