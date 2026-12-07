# Eval: split `real_photo_3`, model `occ/claude-haiku-5-5`, prompt `v2`
Run 2026-12-07. 20 documents (0 degraded).

| metric | all | real_photo |
|---|---|---|
| documents | 20 | 20 |
| failed_runs | 0 | 0 |
| field_accuracy | 88.3% | 88.3% |
| docs_fully_correct | 60.0% | 60.0% |
| straight_through | 25.0% | 25.0% |
| escaped_errors | 1 of 5 straight-through docs | 1 of 5 straight-through docs |
| wrong_docs_caught | 87.5% | 87.5% |
| flag_recall | 57.1% | 57.1% |
| flag_precision | 40.0% | 40.0% |
| critical_field_accuracy | 88.3% | 88.3% |
| critical_escaped_errors | 1 of 5 straight-through docs | 1 of 5 straight-through docs |
| straight_through (policy critical) | 40.0% | 40.0% |
| critical_escaped_errors (policy critical) | 1 of 8 straight-through docs | 1 of 8 straight-through docs |
| text_errors_auto_approved (policy critical) | 1 docs | 1 docs |

## Cost and speed
- tokens in/out per doc: 4151 / 711
- cost per doc: n/a (set LLM_PRICE_*_PER_M)
- latency p50 / max: 7.3s / 12.0s

## Accuracy per field
| metric | all | real_photo |
|---|---|---|
| invoice_no | 70.0% | 70.0% |
| invoice_date | 100.0% | 100.0% |
| seller_tax_id | 95.0% | 95.0% |
| client_tax_id | 80.0% | 80.0% |
| total_vat | 90.0% | 90.0% |
| total_gross | 95.0% | 95.0% |

## Wrong values (gold vs read)
- photo3-001 (real_photo) `invoice_no`: `082057` vs `882057` (flagged)
- photo3-001 (real_photo) `client_tax_id`: `None` vs `Consumidor Final` (flagged)
- photo3-004 (real_photo) `invoice_no`: `012010004110F AAB00000112722018/000007688` vs `11272` (NOT flagged)
- photo3-004 (real_photo) `total_gross`: `44.13` vs `44.43` (NOT flagged)
- photo3-010 (real_photo) `client_tax_id`: `510776914` vs `None` (flagged)
- photo3-013 (real_photo) `client_tax_id`: `514407395` vs `51440/395` (flagged)
- photo3-013 (real_photo) `total_vat`: `0.58` vs `1.42` (flagged)
- photo3-017 (real_photo) `invoice_no`: `FR 1117175201911FBX/224` vs `FR 1117175201911F8x/224` (flagged)
- photo3-018 (real_photo) `invoice_no`: `00513628` vs `005-000043-005` (NOT flagged)
- photo3-019 (real_photo) `invoice_no`: `FT 0440002161010517/003865` vs `FT 04400021001010617/903865` (NOT flagged)
- photo3-019 (real_photo) `total_vat`: `0,62` vs `0,74` (flagged)
- photo3-020 (real_photo) `invoice_no`: `20190075004/00004992` vs `2 20190075004/00004992` (NOT flagged)
- photo3-020 (real_photo) `seller_tax_id`: `506498980` vs `514407395` (NOT flagged)
- photo3-020 (real_photo) `client_tax_id`: `514407395` vs `None` (flagged)
