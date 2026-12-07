# Eval: split `real_photo_fresh`, model `occ/claude-haiku-5-5`, prompt `v2`
Run 2026-12-07. 20 documents (0 degraded).

| metric | all | real_photo |
|---|---|---|
| documents | 20 | 20 |
| failed_runs | 0 | 0 |
| field_accuracy | 86.7% | 86.7% |
| docs_fully_correct | 50.0% | 50.0% |
| straight_through | 45.0% | 45.0% |
| escaped_errors | 1 of 9 straight-through docs | 1 of 9 straight-through docs |
| wrong_docs_caught | 90.0% | 90.0% |
| flag_recall | 43.8% | 43.8% |
| flag_precision | 58.3% | 58.3% |
| critical_field_accuracy | 86.7% | 86.7% |
| critical_escaped_errors | 1 of 9 straight-through docs | 1 of 9 straight-through docs |
| straight_through (policy critical) | 45.0% | 45.0% |
| critical_escaped_errors (policy critical) | 1 of 9 straight-through docs | 1 of 9 straight-through docs |
| text_errors_auto_approved (policy critical) | 1 docs | 1 docs |

## Cost and speed
- tokens in/out per doc: 4151 / 831
- cost per doc: n/a (set LLM_PRICE_*_PER_M)
- latency p50 / max: 6.8s / 11.7s

## Accuracy per field
| metric | all | real_photo |
|---|---|---|
| invoice_no | 80.0% | 80.0% |
| invoice_date | 95.0% | 95.0% |
| seller_tax_id | 80.0% | 80.0% |
| client_tax_id | 80.0% | 80.0% |
| total_vat | 85.0% | 85.0% |
| total_gross | 100.0% | 100.0% |

## Wrong values (gold vs read)
- fresh-002 (real_photo) `invoice_no`: `1213P1T0OA9C900805B03/6673` vs `1213P1T00A9C900805B03/6673` (NOT flagged)
- fresh-002 (real_photo) `client_tax_id`: `None` vs `...0776914` (flagged)
- fresh-004 (real_photo) `seller_tax_id`: `None` vs `510776914` (NOT flagged)
- fresh-004 (real_photo) `client_tax_id`: `510776914` vs `None` (flagged)
- fresh-006 (real_photo) `total_vat`: `0,00` vs `1,84 €` (NOT flagged)
- fresh-008 (real_photo) `total_vat`: `0,43` vs `0,45` (NOT flagged)
- fresh-009 (real_photo) `invoice_no`: `00240202019100000/095093` vs `024/020191000000/099093` (flagged)
- fresh-009 (real_photo) `seller_tax_id`: `502007920` vs `502607920` (NOT flagged)
- fresh-012 (real_photo) `total_vat`: `9.5` vs `15.60` (flagged)
- fresh-013 (real_photo) `invoice_date`: `2019-02-24` vs `2019 02-24 18:29:54` (flagged)
- fresh-013 (real_photo) `client_tax_id`: `510776914` vs `PT510776914` (NOT flagged)
- fresh-016 (real_photo) `seller_tax_id`: `500223810` vs `500223840` (NOT flagged)
- fresh-018 (real_photo) `invoice_no`: `0EAA061219/134` vs `FT OEAA061219/134` (NOT flagged)
- fresh-018 (real_photo) `seller_tax_id`: `508162294` vs `CNT: 508162794` (flagged)
- fresh-018 (real_photo) `client_tax_id`: `514407395` vs `PT 514407395` (NOT flagged)
- fresh-020 (real_photo) `invoice_no`: `86706120180033/790` vs `FAC 367061201800337390` (flagged)
