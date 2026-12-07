# Eval: split `real_photo`, model `occ/claude-haiku-5-5`, prompt `v2`
Run 2026-12-07. 20 documents (0 degraded).

| metric | all | real_photo |
|---|---|---|
| documents | 20 | 20 |
| failed_runs | 0 | 0 |
| field_accuracy | 85.0% | 85.0% |
| docs_fully_correct | 40.0% | 40.0% |
| straight_through | 35.0% | 35.0% |
| escaped_errors | 2 of 7 straight-through docs | 2 of 7 straight-through docs |
| wrong_docs_caught | 83.3% | 83.3% |
| flag_recall | 55.6% | 55.6% |
| flag_precision | 52.6% | 52.6% |
| critical_field_accuracy | 85.0% | 85.0% |
| critical_escaped_errors | 2 of 7 straight-through docs | 2 of 7 straight-through docs |
| straight_through (policy critical) | 40.0% | 40.0% |
| critical_escaped_errors (policy critical) | 3 of 8 straight-through docs | 3 of 8 straight-through docs |
| text_errors_auto_approved (policy critical) | 3 docs | 3 docs |

## Cost and speed
- tokens in/out per doc: 4151 / 1022
- cost per doc: n/a (set LLM_PRICE_*_PER_M)
- latency p50 / max: 6.2s / 11.9s

## Accuracy per field
| metric | all | real_photo |
|---|---|---|
| invoice_no | 70.0% | 70.0% |
| invoice_date | 100.0% | 100.0% |
| seller_tax_id | 75.0% | 75.0% |
| client_tax_id | 80.0% | 80.0% |
| total_vat | 85.0% | 85.0% |
| total_gross | 100.0% | 100.0% |

## Wrong values (gold vs read)
- real-002 (real_photo) `invoice_no`: `160104/3538572` vs `RB 160104/3538572` (NOT flagged)
- real-002 (real_photo) `seller_tax_id`: `503 933 813` vs `NIPC 503 933 813` (flagged)
- real-003 (real_photo) `invoice_no`: `FAC 36705620190085/289` vs `FAC 3[obscured]289` (flagged)
- real-006 (real_photo) `invoice_no`: `014/6892` vs `FT 014/6892` (NOT flagged)
- real-007 (real_photo) `invoice_no`: `FT 2019A182/121046` vs `182/121046` (NOT flagged)
- real-007 (real_photo) `total_vat`: `10.100` vs `10,10` (NOT flagged)
- real-008 (real_photo) `seller_tax_id`: `502.536.071` vs `502.536.021` (flagged)
- real-008 (real_photo) `client_tax_id`: `514407395` vs `PT 514407395` (NOT flagged)
- real-011 (real_photo) `invoice_no`: `06470071901010617/000174` vs `FT 06470071901010617/000174` (NOT flagged)
- real-012 (real_photo) `client_tax_id`: `510776914` vs `None` (flagged)
- real-013 (real_photo) `client_tax_id`: `510776914` vs `510776314` (flagged)
- real-014 (real_photo) `invoice_no`: `021140420190102/00000033` vs `FT 021140320190102/00000033` (flagged)
- real-014 (real_photo) `seller_tax_id`: `PT503003808` vs `PT500060508` (flagged)
- real-014 (real_photo) `client_tax_id`: `510776914` vs `510776514` (flagged)
- real-015 (real_photo) `total_vat`: `1.09` vs `None` (flagged)
- real-017 (real_photo) `seller_tax_id`: `503003808` vs `PT503003808` (NOT flagged)
- real-018 (real_photo) `seller_tax_id`: `508870525` vs `508870526` (NOT flagged)
- real-018 (real_photo) `total_vat`: `0.68` vs `€ 3.17` (flagged)
