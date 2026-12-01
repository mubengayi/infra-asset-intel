# Roadmap (post-MVP)

Phase 1 (this MVP) is complete: medallion Lakehouse, Toronto + Ontario matching, IFC extraction, Data Factory orchestration, and a four-page Power BI report. See [`project_reference.md`](project_reference.md) §19 for the original phase definitions and [`limitations.md`](limitations.md) for what the MVP deliberately does not do.

Items below are **not committed work** — they mark where to pick up next.

## Phase 1.1 — Hardening the MVP

| Area | Next step |
| ----- | ----- |
| Ingestion | Incremental loads, modified-date detection, file version tracking, idempotent re-runs, historical snapshots (project_reference §6) |
| Matching | Build a small manually verified Toronto↔Ontario set via `verified_overrides`; use it to measure and tune match precision. Add `Rejected` / `RequiresReview` statuses and a review workflow |
| Data quality | Alerting on quality-score regressions; surface quarantine trends over time in Power BI |
| Testing & CI | Run `tests/` in GitHub Actions; turn `tests/notebook_assertions.md` into automated assertion cells; add IFC extraction tests |
| Orchestration | Scheduled pipeline runs with failure notifications; automated semantic-model refresh |
| Power BI | Deployment pipeline (dev → prod); optional row-level security; keep the public Import copy refresh aligned with the internal Direct Lake copy (ADR-009) |

## Phase 2 — BIM / IFC integration (deeper)

* Richer IFC extraction: property sets, materials, component hierarchy, entity classification.
* BIM-to-GIS integration and component-level inspection/maintenance associations.
* ISO 19650-inspired information management practices.
* Replace the typology heuristic with real as-built models if any become available (none exist publicly for Toronto bridges today).

## Phase 3 — Infrastructure digital twin foundation

* 3D bridge visualisation connected to enterprise asset information.
* Condition and maintenance views at component level.

## Phase 4 — Predictive maintenance

* Condition forecasting and prioritisation from **real** historical series (e.g. Ontario BCI history).
* Predictions must not be presented as validated engineering models if they rely on synthetic data.
* A composite risk or priority score was intentionally removed from the MVP; reintroduce it only with an explicit ADR.

## Phase 5 — Expansion

* Additional regions or municipalities via source adapters (Gold keys are already not Toronto-hard-coded).
* Real maintenance / work-order data to replace the `*_SYN` enrichment, with a clear provenance flag retained.
