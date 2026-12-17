<!-- markdownlint-disable-file MD041 -->
An LLM that builds a graph query can invent relationship names the data does not have. Two organizations matching bills of materials by part name can join different parts or miss identical ones. A public data snapshot can change in transit and still be used without complaint. In each case a wrong result moves downstream unnoticed.

I built three demos that stop these inputs before execution, using two independent open-source tools by EdgeSentry, Ontographia and Priora, designed to work alongside Open Data Spaces and Lean PLM concepts. Graph queries run on Relate, Neo4j's lightweight embedded graph database, in the browser and in a CLI.

Demo 1 rejects an Intent that uses vocabulary missing from a SAMM model (exit code 3). Demo 2 compares two organizations' bills of materials through an explicit mapping table, with no joining by name. Demo 3 verifies the SHA-256 of a published snapshot before querying it, and returns each result with its license, source URL and unresolved conflicts.

Article with the video: https://www.linkedin.com/pulse/three-deterministic-guardrail-demos-ontographia-priora-yohei-onishi-pjt0c/
Ontographia: https://github.com/edgesentry/ontographia
Priora: https://github.com/edgesentry/priora

#Neo4j #KnowledgeGraph #Ontology #PLM #OpenSource
