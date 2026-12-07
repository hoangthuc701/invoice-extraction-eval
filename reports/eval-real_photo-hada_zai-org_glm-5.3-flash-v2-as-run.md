# Eval: split `real_photo`, model `hada/zai-org/glm-5.3-flash`, prompt `v2`
Run 2026-12-07. 20 documents (0 degraded).

| metric | all | real_photo |
|---|---|---|
| documents | 20 | 20 |
| failed_runs | 2 | 2 |
| field_accuracy | 66.7% | 66.7% |
| docs_fully_correct | 15.0% | 15.0% |
| straight_through | 0.0% | 0.0% |
| escaped_errors | 0 of 0 straight-through docs | 0 of 0 straight-through docs |
| wrong_docs_caught | 100.0% | 100.0% |
| flag_recall | 40.0% | 40.0% |
| flag_precision | 55.2% | 55.2% |
| critical_field_accuracy | 66.7% | 66.7% |
| critical_escaped_errors | 0 of 0 straight-through docs | 0 of 0 straight-through docs |
| straight_through (policy critical) | 0.0% | 0.0% |
| critical_escaped_errors (policy critical) | 0 of 0 straight-through docs | 0 of 0 straight-through docs |
| text_errors_auto_approved (policy critical) | 0 docs | 0 docs |

## Cost and speed
- tokens in/out per doc: 2877 / 5012
- cost per doc: n/a (set LLM_PRICE_*_PER_M)
- latency p50 / max: 43.4s / 90.5s

## Accuracy per field
| metric | all | real_photo |
|---|---|---|
| invoice_no | 45.0% | 45.0% |
| invoice_date | 50.0% | 50.0% |
| seller_tax_id | 70.0% | 70.0% |
| client_tax_id | 65.0% | 65.0% |
| total_vat | 80.0% | 80.0% |
| total_gross | 90.0% | 90.0% |

## Wrong values (gold vs read)
- real-001 (real_photo) `invoice_no`: `FT 04420051901010621/001251` vs `EI 04420051901010621/001251` (NOT flagged)
- real-001 (real_photo) `seller_tax_id`: `500829993` vs `500820993` (NOT flagged)
- real-002 (real_photo) `invoice_no`: `160104/3538572` vs `RB 160104/3538572` (NOT flagged)
- real-002 (real_photo) `invoice_date`: `2019-01-06` vs `2019/01/06-16:17:16` (flagged)
- real-003 (real_photo) `invoice_no`: `FAC 36705620190085/289` vs `None` (NOT flagged)
- real-003 (real_photo) `invoice_date`: `2019-09-02` vs `None` (NOT flagged)
- real-003 (real_photo) `seller_tax_id`: `505416654` vs `None` (NOT flagged)
- real-003 (real_photo) `client_tax_id`: `510776914` vs `None` (NOT flagged)
- real-003 (real_photo) `total_vat`: `28,98` vs `None` (NOT flagged)
- real-003 (real_photo) `total_gross`: `155,00` vs `None` (NOT flagged)
- real-004 (real_photo) `invoice_date`: `2018-10-18` vs `2018-10-18 10:28` (flagged)
- real-006 (real_photo) `invoice_no`: `014/6892` vs `FT 014/6892` (NOT flagged)
- real-006 (real_photo) `invoice_date`: `2019-03-27` vs `2019-03-27 10:14:20` (flagged)
- real-007 (real_photo) `invoice_no`: `FT 2019A182/121046` vs `182/121046` (NOT flagged)
- real-007 (real_photo) `invoice_date`: `2019-10-15` vs `2019 10 15` (flagged)
- real-007 (real_photo) `client_tax_id`: `510776914` vs `510770914` (flagged)
- real-007 (real_photo) `total_vat`: `10.100` vs `10,10` (NOT flagged)
- real-008 (real_photo) `invoice_date`: `20-06-2019` vs `20-06-2019 14:50:49` (flagged)
- real-008 (real_photo) `client_tax_id`: `514407395` vs `PT 514407395` (NOT flagged)
- real-010 (real_photo) `invoice_no`: `PO 001/1709679` vs `PD 001/1709679` (NOT flagged)
- real-011 (real_photo) `invoice_no`: `06470071901010617/000174` vs `FT 06470071901010617/000174` (flagged)
- real-011 (real_photo) `client_tax_id`: `514407395` vs `514407995` (flagged)
- real-012 (real_photo) `client_tax_id`: `510776914` vs `None` (NOT flagged)
- real-013 (real_photo) `invoice_date`: `2019-02-05` vs `2019-02-05 14:41` (flagged)
- real-013 (real_photo) `client_tax_id`: `510776914` vs `510776314` (NOT flagged)
- real-014 (real_photo) `invoice_no`: `021140420190102/00000033` vs `FT 0211403/20190102/000000033` (flagged)
- real-014 (real_photo) `invoice_date`: `2019-01-04` vs `2019 01 04` (flagged)
- real-014 (real_photo) `seller_tax_id`: `PT503003808` vs `510780835` (flagged)
- real-015 (real_photo) `invoice_no`: `FS 1/5850` vs `FS 1/5350` (flagged)
- real-015 (real_photo) `total_vat`: `1.09` vs `None` (NOT flagged)
- real-016 (real_photo) `invoice_no`: `K2190105707` vs `K2190106707` (flagged)
- real-016 (real_photo) `seller_tax_id`: `503208426` vs `503209426` (flagged)
- real-017 (real_photo) `seller_tax_id`: `503003808` vs `PT503003808` (NOT flagged)
- real-018 (real_photo) `invoice_no`: `FR A191/890` vs `None` (NOT flagged)
- real-018 (real_photo) `invoice_date`: `2019-03-25` vs `None` (NOT flagged)
- real-018 (real_photo) `seller_tax_id`: `508870525` vs `None` (NOT flagged)
- real-018 (real_photo) `client_tax_id`: `514407395` vs `None` (NOT flagged)
- real-018 (real_photo) `total_vat`: `0.68` vs `None` (NOT flagged)
- real-018 (real_photo) `total_gross`: `31.00` vs `None` (NOT flagged)
- real-019 (real_photo) `invoice_date`: `2019-03-13` vs `2019-03-13 09:14` (flagged)
- real-003: run failed: RuntimeError: output cut at max_tokens=16000 before any answer; raise LLM_MAX_TOKENS
- real-018: run failed: RuntimeError: output cut at max_tokens=16000 before any answer; raise LLM_MAX_TOKENS
