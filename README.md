# Momentum AI — Enterprise MDM (customer knowledge graph)

Master-data layer for **Momentum AI**, the GGU *Generative AI: Pre-Trained Models* group project.
Owner: **Meera**. RAG plug-in used by **Anjuna**. Demo front end: **Shruti's RM Live Guide**. All data is synthetic.

## What is in this repo

| Path | What it is |
|---|---|
| `Momentum_AI_Enterprise_MDM.ipynb` | The MDM pipeline: source systems → standardise → match → merge + survivorship → golden records → consent events → evidence register → knowledge graph → policy scope → data quality → scenario tests → export |
| `docs/index.html` | GitHub Pages dashboard: customer graph, consent switches, permitted vs withheld facts, data-quality scores |
| `docs/mdm_export.json` | The export the RAG notebook and the RM Live Guide read |
| `docs/graph.json` | Graph nodes and edges for the dashboard |
| `neo4j/` | `nodes.csv`, `edges.csv`, `load.cypher` to load the same graph into Neo4j |
| `rag/momentum_mdm_rag_plugin.py` | Cell for Anjuna's notebook: loads the export from GitHub Pages, applies consent, retrieves notes N1–N7, checks citations |

## Publish on GitHub Pages (about 5 minutes)

1. Create a **public** repository called `momentum-mdm` on github.com (free Pages needs a public repo; the data is synthetic).
2. Upload everything in this folder (drag and drop on the repo page, or `git push`).
3. Repo **Settings → Pages → Build and deployment**: Source = *Deploy from a branch*, Branch = `main`, Folder = `/docs`. Save.
4. After a minute the dashboard is at `https://<github-username>.github.io/momentum-mdm/`
   and the export at `https://<github-username>.github.io/momentum-mdm/mdm_export.json`.
5. Put that export link into `MDM_URL` in `rag/momentum_mdm_rag_plugin.py` and send it to Anjuna.

**Open the notebook in Colab:** `https://colab.research.google.com/github/<github-username>/momentum-mdm/blob/main/Momentum_AI_Enterprise_MDM.ipynb`

## Updating the data

Run the notebook (Colab or Jupyter). It rewrites `docs/mdm_export.json` and `docs/graph.json`. Upload those two files to the repo; the dashboard and Anjuna's notebook pick up the new version automatically. Keep `docs/index.html` as it is.

## How Anjuna's RAG connects

```python
# in Anjuna's notebook, after her RAG and evidence-check stages
exec(open('momentum_mdm_rag_plugin.py').read())       # or paste the cell
evidence, withheld, notes = turn_evidence('ER', 'There is a lot sitting in my current account')
ok, reason = check_mdm_citations(llm_answer, evidence, withheld)
```
Her LLM runs on **Ollama** (Llama 3.2) in her own Colab or laptop. GitHub Pages only serves data; it does not run Python or the LLM.

## Rules the MDM enforces

* **Match:** exact national ID, or fuzzy name (60%) + phone (20%) + date of birth (20%); ≥ 0.85 auto-merge, 0.70–0.85 data-steward review.
* **Survivorship:** identity from the most trusted source (core banking > CRM), contact details from the most recent record.
* **Consent:** event stream, latest wins per record; on merge the most restrictive value wins.
* **Vulnerability flags** (in arrears, needs extra support) block promotional topics regardless of consent.
* **Every fact** has an ID, source system, source reference, as-of date, consent gate and topic.

Synthetic data only — never put real customer data in this public repo.
