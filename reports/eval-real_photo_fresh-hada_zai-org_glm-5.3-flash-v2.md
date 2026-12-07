# Eval: split `real_photo_fresh`, model `hada/zai-org/glm-5.3-flash`, prompt `v2`
Run 2026-12-07. 20 documents (0 degraded).

| metric | all | real_photo |
|---|---|---|
| documents | 20 | 20 |
| failed_runs | 10 | 10 |
| field_accuracy | 42.5% | 42.5% |
| docs_fully_correct | 20.0% | 20.0% |
| straight_through | 15.0% | 15.0% |
| escaped_errors | 1 of 3 straight-through docs | 1 of 3 straight-through docs |
| wrong_docs_caught | 93.8% | 93.8% |
| flag_recall | 7.2% | 7.2% |
| flag_precision | 55.6% | 55.6% |
| critical_field_accuracy | 42.5% | 42.5% |
| critical_escaped_errors | 1 of 3 straight-through docs | 1 of 3 straight-through docs |
| straight_through (policy critical) | 15.0% | 15.0% |
| critical_escaped_errors (policy critical) | 1 of 3 straight-through docs | 1 of 3 straight-through docs |
| text_errors_auto_approved (policy critical) | 1 docs | 1 docs |

## Cost and speed
- tokens in/out per doc: 1598 / 2900
- cost per doc: n/a (set LLM_PRICE_*_PER_M)
- latency p50 / max: 45.3s / 77.3s

## Accuracy per field
| metric | all | real_photo |
|---|---|---|
| invoice_no | 45.0% | 45.0% |
| invoice_date | 40.0% | 40.0% |
| seller_tax_id | 40.0% | 40.0% |
| client_tax_id | 35.0% | 35.0% |
| total_vat | 45.0% | 45.0% |
| total_gross | 50.0% | 50.0% |

## Wrong values (gold vs read)
- fresh-001 (real_photo) `seller_tax_id`: `500829993` vs `500820003` (flagged)
- fresh-002 (real_photo) `invoice_no`: `1213P1T0OA9C900805B03/6673` vs `1213P1T00A9C900805B03/6673` (NOT flagged)
- fresh-002 (real_photo) `client_tax_id`: `None` vs `0776914` (flagged)
- fresh-004 (real_photo) `invoice_no`: `FS 04400021901010617/100072` vs `None` (NOT flagged)
- fresh-004 (real_photo) `invoice_date`: `15-08-2019` vs `None` (NOT flagged)
- fresh-004 (real_photo) `seller_tax_id`: `None` vs `None` (NOT flagged)
- fresh-004 (real_photo) `client_tax_id`: `510776914` vs `None` (NOT flagged)
- fresh-004 (real_photo) `total_vat`: `0,30` vs `None` (NOT flagged)
- fresh-004 (real_photo) `total_gross`: `1,59` vs `None` (NOT flagged)
- fresh-006 (real_photo) `total_vat`: `0,00` vs `1,84 €` (NOT flagged)
- fresh-007 (real_photo) `invoice_date`: `2019-03-14` vs `2019-03 14 16:08` (flagged)
- fresh-008 (real_photo) `invoice_no`: `FT 04510051901010617/000417` vs `None` (NOT flagged)
- fresh-008 (real_photo) `invoice_date`: `2019-02-10` vs `None` (NOT flagged)
- fresh-008 (real_photo) `seller_tax_id`: `500829993` vs `None` (NOT flagged)
- fresh-008 (real_photo) `client_tax_id`: `510776914` vs `None` (NOT flagged)
- fresh-008 (real_photo) `total_vat`: `0,43` vs `None` (NOT flagged)
- fresh-008 (real_photo) `total_gross`: `3,84` vs `None` (NOT flagged)
- fresh-009 (real_photo) `invoice_no`: `00240202019100000/095093` vs `None` (NOT flagged)
- fresh-009 (real_photo) `invoice_date`: `2019-10-18` vs `None` (NOT flagged)
- fresh-009 (real_photo) `seller_tax_id`: `502007920` vs `None` (NOT flagged)
- fresh-009 (real_photo) `client_tax_id`: `510776914` vs `None` (NOT flagged)
- fresh-009 (real_photo) `total_vat`: `0,39` vs `None` (NOT flagged)
- fresh-009 (real_photo) `total_gross`: `2,10` vs `None` (NOT flagged)
- fresh-010 (real_photo) `seller_tax_id`: `506784363` vs `510776914` (NOT flagged)
- fresh-010 (real_photo) `client_tax_id`: `510776914` vs `None` (flagged)
- fresh-012 (real_photo) `invoice_no`: `FTR 03/5254` vs `None` (NOT flagged)
- fresh-012 (real_photo) `invoice_date`: `10-11-2017` vs `None` (NOT flagged)
- fresh-012 (real_photo) `seller_tax_id`: `512 012 210` vs `None` (NOT flagged)
- fresh-012 (real_photo) `client_tax_id`: `510776914` vs `None` (NOT flagged)
- fresh-012 (real_photo) `total_vat`: `9.5` vs `None` (NOT flagged)
- fresh-012 (real_photo) `total_gross`: `155.00` vs `None` (NOT flagged)
- fresh-013 (real_photo) `invoice_date`: `2019-02-24` vs `2019 02-24 18:29:54` (flagged)
- fresh-013 (real_photo) `client_tax_id`: `510776914` vs `PT510776914` (NOT flagged)
- fresh-014 (real_photo) `invoice_no`: `012010004335FAAA00000115032019/000004454` vs `None` (NOT flagged)
- fresh-014 (real_photo) `invoice_date`: `08-06-19` vs `None` (NOT flagged)
- fresh-014 (real_photo) `seller_tax_id`: `PT503043745` vs `None` (NOT flagged)
- fresh-014 (real_photo) `client_tax_id`: `514407395` vs `None` (NOT flagged)
- fresh-014 (real_photo) `total_vat`: `14.02` vs `None` (NOT flagged)
- fresh-014 (real_photo) `total_gross`: `75.00` vs `None` (NOT flagged)
- fresh-016 (real_photo) `invoice_no`: `FT 63376100012019/00001440` vs `None` (NOT flagged)
- fresh-016 (real_photo) `invoice_date`: `01/03/2019` vs `None` (NOT flagged)
- fresh-016 (real_photo) `seller_tax_id`: `500223810` vs `None` (NOT flagged)
- fresh-016 (real_photo) `client_tax_id`: `510776914` vs `None` (NOT flagged)
- fresh-016 (real_photo) `total_vat`: `3.80` vs `None` (NOT flagged)
- fresh-016 (real_photo) `total_gross`: `20.32` vs `None` (NOT flagged)
- fresh-017 (real_photo) `invoice_no`: `FS 12131101902/0000361` vs `None` (NOT flagged)
- fresh-017 (real_photo) `invoice_date`: `2019-01-01` vs `None` (NOT flagged)
- fresh-017 (real_photo) `seller_tax_id`: `502 790 024` vs `None` (NOT flagged)
- fresh-017 (real_photo) `client_tax_id`: `None` vs `None` (NOT flagged)
- fresh-017 (real_photo) `total_vat`: `None` vs `None` (NOT flagged)
- fresh-017 (real_photo) `total_gross`: `15,25` vs `None` (NOT flagged)
- fresh-018 (real_photo) `invoice_no`: `0EAA061219/134` vs `None` (NOT flagged)
- fresh-018 (real_photo) `invoice_date`: `2019/06/20` vs `None` (NOT flagged)
- fresh-018 (real_photo) `seller_tax_id`: `508162294` vs `None` (NOT flagged)
- fresh-018 (real_photo) `client_tax_id`: `514407395` vs `None` (NOT flagged)
- fresh-018 (real_photo) `total_vat`: `4,67` vs `None` (NOT flagged)
- fresh-018 (real_photo) `total_gross`: `24,99` vs `None` (NOT flagged)
- fresh-019 (real_photo) `invoice_no`: `012010004707FAAA00000118332019/000035828` vs `None` (NOT flagged)
- fresh-019 (real_photo) `invoice_date`: `31-10-19` vs `None` (NOT flagged)
- fresh-019 (real_photo) `seller_tax_id`: `PT508799589` vs `None` (NOT flagged)
- fresh-019 (real_photo) `client_tax_id`: `510776914` vs `None` (NOT flagged)
- fresh-019 (real_photo) `total_vat`: `4.53` vs `None` (NOT flagged)
- fresh-019 (real_photo) `total_gross`: `24.25` vs `None` (NOT flagged)
- fresh-020 (real_photo) `invoice_no`: `86706120180033/790` vs `None` (NOT flagged)
- fresh-020 (real_photo) `invoice_date`: `2018/07/19` vs `None` (NOT flagged)
- fresh-020 (real_photo) `seller_tax_id`: `505416654` vs `None` (NOT flagged)
- fresh-020 (real_photo) `client_tax_id`: `510776914` vs `None` (NOT flagged)
- fresh-020 (real_photo) `total_vat`: `11,03` vs `None` (NOT flagged)
- fresh-020 (real_photo) `total_gross`: `59,00` vs `None` (NOT flagged)
- fresh-004: run failed: RuntimeError: HTTP 503: {"error":{"code":"SERVICE_UNAVAILABLE","message":"failed to resolve provider","type":"api_error"}}
- fresh-008: run failed: RuntimeError: HTTP 503: {"error":{"code":"SERVICE_UNAVAILABLE","message":"failed to resolve provider","type":"api_error"}}
- fresh-009: run failed: RuntimeError: HTTP 503: {"error":{"code":"SERVICE_UNAVAILABLE","message":"failed to resolve provider","type":"api_error"}}
- fresh-012: run failed: RuntimeError: HTTP 503: {"error":{"code":"SERVICE_UNAVAILABLE","message":"failed to resolve provider","type":"api_error"}}
- fresh-014: run failed: RuntimeError: HTTP 503: {"error":{"code":"SERVICE_UNAVAILABLE","message":"failed to resolve provider","type":"api_error"}}
- fresh-016: run failed: RuntimeError: HTTP 503: {"error":{"code":"SERVICE_UNAVAILABLE","message":"failed to resolve provider","type":"api_error"}}
- fresh-017: run failed: RuntimeError: HTTP 503: {"error":{"code":"SERVICE_UNAVAILABLE","message":"failed to resolve provider","type":"api_error"}}
- fresh-018: run failed: RuntimeError: HTTP 503: {"error":{"code":"SERVICE_UNAVAILABLE","message":"failed to resolve provider","type":"api_error"}}
- fresh-019: run failed: RuntimeError: HTTP 503: {"error":{"code":"SERVICE_UNAVAILABLE","message":"failed to resolve provider","type":"api_error"}}
- fresh-020: run failed: RuntimeError: HTTP 503: {"error":{"code":"SERVICE_UNAVAILABLE","message":"failed to resolve provider","type":"api_error"}}
