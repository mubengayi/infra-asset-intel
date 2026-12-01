# Infrastructure Asset Intelligence Platform

End-to-end infrastructure asset information, BIM integration, data engineering, and lifecycle analytics on **Microsoft Fabric**.

**Domain:** Municipal bridges and culverts (City of Toronto + Ontario enrichment)  
**Runtime:** Fabric Lakehouse · Notebooks · Environment · Data Factory · Power BI  
**Docs:** [Project reference](docs/project_reference.md) · [Implementation plan](docs/implementation-plan.md) · [Design decisions](docs/design-decisions.md)

## Live demo (public report)

**Open the published report by right-clicking the link below and choosing "Open link in new tab" or "Open link in new window":**  
<a href="https://app.fabric.microsoft.com/view?r=eyJrIjoiYjU3NTM0NDktZmY0Ny00MWViLTgwZDQtYzQwYTM3N2Y2YTY5IiwidCI6IjNkMGFjOTczLWNkM2ItNGE1OC04ODhkLTAyNDZlM2VkYWNlZSJ9&pageName=6d57b9fd38e66ca9d7f5" target="_blank" rel="noopener noreferrer">Infrastructure Asset Intelligence — public Power BI report</a>

**Embed (iframe):**

```html
<iframe
  title="rp_infra_asset_intel_public"
  width="600"
  height="373.5"
  src="https://app.fabric.microsoft.com/view?r=eyJrIjoiYjU3NTM0NDktZmY0Ny00MWViLTgwZDQtYzQwYTM3N2Y2YTY5IiwidCI6IjNkMGFjOTczLWNkM2ItNGE1OC04ODhkLTAyNDZlM2VkYWNlZSJ9&pageName=6d57b9fd38e66ca9d7f5"
  frameborder="0"
  allowFullScreen="true">
</iframe>
```

**Connectivity modes (ADR-009):**

| Copy | Mode | Why |
| ----- | ----- | ----- |
| Internal workspace report | **Direct Lake on SQL** | Lakehouse-native analytics on Gold |
| Public published report | **Import** | Required for public publish / share |

Screenshots (overview, inspections, maintenance, BIM/DQ, pipeline, lineage, semantic model): [`powerbi/screenshots/`](powerbi/screenshots/).

## What this repo is

A Fabric-native portfolio MVP that turns fragmented engineering information into a governed medallion Lakehouse and Power BI decision-support experience — with explicit BIM-to-asset traceability.

```text
Toronto GIS + Ontario BCI/rehab + sample IFC
        → Data Factory / notebooks
        → Bronze / Silver / Gold (Fabric Lakehouse)
        → Power BI (Direct Lake internal · Import public)
```

There is **no required local Python/venv**. Python runs in Fabric notebooks attached to a published Environment.

## Current status

| Phase | Status |
| ----- | ----- |
| Project reference + implementation plan | Done |
| Fabric workspace / Environment / spikes | Done |
| Bronze → Silver → Gold | Done |
| Power BI (4 pages) + public publish | Done |
| Docs polish / screenshots / ADR-009 | Done |

**What's next:** see the [post-MVP roadmap](docs/roadmap.md) (hardening, deeper BIM/IFC, digital twin foundation, predictive maintenance, expansion).

## Day 4 — Power BI (as built)

Four report pages on Gold — [`powerbi/documentation/report_pages.md`](powerbi/documentation/report_pages.md):

1. **Overview** — 1,829 assets on map by ConditionCategory; ward distribution; Avg Current BCI  
2. **Inspections** — overdue/upcoming; ConstructionYear vs BCI; BCI history 2011–2020  
3. **Maintenance** — synthetic spend / work orders by year, contractor, activity (labelled synthetic)  
4. **BIM and Data Quality** — BIM mapped %, Ontario match vs unmatched, quality log, last refresh  

Measures: [`powerbi/measures/dax_measures.md`](powerbi/measures/dax_measures.md)  
Semantic model: [`powerbi/documentation/semantic_model.md`](powerbi/documentation/semantic_model.md)

## How to re-run the demo (Fabric)

1. Sync `fabric/modules/*.py` → Lakehouse `Files/modules/` and `config/*.yaml` → `Files/config/`.  
2. Run Data Factory pipeline (or notebooks Day 1 → Day 3) per runbooks under `docs/`.  
3. Refresh the internal Direct Lake semantic model; public Import copy refreshes on its schedule/publish.  
4. Open the <a href="https://app.fabric.microsoft.com/view?r=eyJrIjoiYjU3NTM0NDktZmY0Ny00MWViLTgwZDQtYzQwYTM3N2Y2YTY5IiwidCI6IjNkMGFjOTczLWNkM2ItNGE1OC04ODhkLTAyNDZlM2VkYWNlZSJ9&pageName=6d57b9fd38e66ca9d7f5" target="_blank" rel="noopener noreferrer">public report</a> (if it replaces this page, right-click and choose "Open link in new tab").

## Repository layout

```text
config/                  # YAML rules (sync to Lakehouse Files/config)
docs/                    # reference, plan, ADRs, limitations, roadmap
fabric/
  environments/          # Environment package mirror
  notebooks/             # Fabric notebooks (paste into Fabric)
  modules/               # shared Python helpers → Files/modules
  sql/                   # Gold DDL helpers
  pipelines/             # Data Factory stubs
powerbi/                 # as-built docs + screenshots
tests/                   # pure-function tests
```

## Data provenance

| Source | Type |
| ----- | ----- |
| City of Toronto Bridge Structures | Real |
| Ontario Bridge Conditions | Real (documented matching only) |
| buildingSMART bridge IFC sample | Real file; demonstrative asset mapping |
| Maintenance cost / contractor / work-order attributes | Synthetic enrichment (`*_SYN`) on real rehab rows |

Details: [`docs/data-source-register.md`](docs/data-source-register.md) · Limitations: [`docs/limitations.md`](docs/limitations.md)

## Data licences

Respect upstream open-data and sample-model licences when publishing derived materials. Source licence details are in [`docs/data-source-register.md`](docs/data-source-register.md).
