# Eval: split `real_photo`, model `occ/claude-haiku-5-5`, prompt `v2`
Run 2026-12-07. 20 documents (0 degraded).

| metric | all | real_photo |
|---|---|---|
| documents | 20 | 20 |
| failed_runs | 0 | 0 |
| field_accuracy | 77.5% | 77.5% |
| docs_fully_correct | 30.0% | 30.0% |
| straight_through | 5.0% | 5.0% |
| escaped_errors | 0 of 1 straight-through docs | 0 of 1 straight-through docs |
| wrong_docs_caught | 100.0% | 100.0% |
| flag_recall | 55.6% | 55.6% |
| flag_precision | 53.6% | 53.6% |
| critical_field_accuracy | 77.5% | 77.5% |
| critical_escaped_errors | 0 of 1 straight-through docs | 0 of 1 straight-through docs |
| straight_through (policy critical) | 5.0% | 5.0% |
| critical_escaped_errors (policy critical) | 0 of 1 straight-through docs | 0 of 1 straight-through docs |
| text_errors_auto_approved (policy critical) | 0 docs | 0 docs |

## Cost and speed
- tokens in/out per doc: 4151 / 1022
- cost per doc: n/a (set LLM_PRICE_*_PER_M)
- latency p50 / max: 6.2s / 11.9s

## Accuracy per field
| metric | all | real_photo |
|---|---|---|
| invoice_no | 70.0% | 70.0% |
| invoice_date | 55.0% | 55.0% |
| seller_tax_id | 75.0% | 75.0% |
| client_tax_id | 80.0% | 80.0% |
| total_vat | 85.0% | 85.0% |
| total_gross | 100.0% | 100.0% |

## Wrong values (gold vs read)
- real-002 (real_photo) `invoice_no`: `160104/3538572` vs `RB 160104/3538572` (NOT flagged)
- real-002 (real_photo) `invoice_date`: `2019-01-06` vs `2019/01/06-16:17:16` (flagged)
- real-002 (real_photo) `seller_tax_id`: `503 933 813` vs `NIPC 503 933 813` (NOT flagged)
- real-003 (real_photo) `invoice_no`: `FAC 36705620190085/289` vs `FAC 3[obscured]289` (flagged)
- real-004 (real_photo) `invoice_date`: `2018-10-18` vs `2018-10-18 10:28` (flagged)
- real-006 (real_photo) `invoice_no`: `014/6892` vs `FT 014/6892` (NOT flagged)
- real-006 (real_photo) `invoice_date`: `2019-03-27` vs `2019-03-27 10:14:20` (flagged)
- real-007 (real_photo) `invoice_no`: `FT 2019A182/121046` vs `182/121046` (NOT flagged)
- real-007 (real_photo) `invoice_date`: `2019-10-15` vs `2019 10 15` (flagged)
- real-007 (real_photo) `total_vat`: `10.100` vs `10,10` (NOT flagged)
- real-008 (real_photo) `invoice_date`: `20-06-2019` vs `20-06-2019 14:50:49` (flagged)
- real-008 (real_photo) `seller_tax_id`: `502.536.071` vs `502.536.021` (flagged)
- real-008 (real_photo) `client_tax_id`: `514407395` vs `PT 514407395` (NOT flagged)
- real-011 (real_photo) `invoice_no`: `06470071901010617/000174` vs `FT 06470071901010617/000174` (NOT flagged)
- real-012 (real_photo) `invoice_date`: `2019-10-03` vs `2019-10-03 10:47` (flagged)
- real-012 (real_photo) `client_tax_id`: `510776914` vs `None` (NOT flagged)
- real-013 (real_photo) `invoice_date`: `2019-02-05` vs `2019-02-05 14:41` (flagged)
- real-013 (real_photo) `client_tax_id`: `510776914` vs `510776314` (NOT flagged)
- real-014 (real_photo) `invoice_no`: `021140420190102/00000033` vs `FT 021140320190102/00000033` (flagged)
- real-014 (real_photo) `seller_tax_id`: `PT503003808` vs `PT500060508` (flagged)
- real-014 (real_photo) `client_tax_id`: `510776914` vs `510776514` (flagged)
- real-015 (real_photo) `total_vat`: `1.09` vs `None` (NOT flagged)
- real-017 (real_photo) `seller_tax_id`: `503003808` vs `PT503003808` (NOT flagged)
- real-018 (real_photo) `invoice_date`: `2019-03-25` vs `2019-03-25 20:37` (flagged)
- real-018 (real_photo) `seller_tax_id`: `508870525` vs `508870526` (NOT flagged)
- real-018 (real_photo) `total_vat`: `0.68` vs `€ 3.17` (flagged)
- real-019 (real_photo) `invoice_date`: `2019-03-13` vs `2019-03-13 09:14` (flagged)
