# Day 4 — Power BI + hardening runbook (as built)

Prerequisites: Day 3 Gold tables exist. Semantic model and a **4-page** report are built in Fabric/Power BI.

## As-built report

Documented in [`powerbi/documentation/report_pages.md`](../powerbi/documentation/report_pages.md):

1. Overview — map + ConditionCategory + ward  
2. Inspections — overdue/upcoming + BCI history  
3. Maintenance — synthetic spend / work orders (label as synthetic)  
4. BIM and Data Quality — BIM %, Ontario match, quality log, last refresh  

Measures: [`powerbi/measures/dax_measures.md`](../powerbi/measures/dax_measures.md)  
Relationships: [`powerbi/documentation/semantic_model.md`](../powerbi/documentation/semantic_model.md)

## Remaining / done

- [x] Four report pages on Gold (as built)
- [x] Screenshots under `powerbi/screenshots/`
- [x] ADR-009: Direct Lake on SQL (internal) + Import (public)
- [x] Public URL + iframe in README
- [ ] Optional: spot-check cards vs `nb_gold_kpi_validation`

## Exit criteria

- [x] Four report pages render on Gold
- [x] Freshness KPI on BIM/Data Quality page
- [x] BIM traceability table present
- [x] Screenshots + public demo documented
