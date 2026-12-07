# Eval: split `dev`, model `occ/claude-haiku-5-5`, prompt `v1`
Run 2026-12-07. 30 documents (12 degraded).

| metric | all | clean | degraded |
|---|---|---|---|
| documents | 30 | 18 | 12 |
| failed_runs | 0 | 0 | 0 |
| field_accuracy | 100.0% | 100.0% | 100.0% |
| docs_fully_correct | 100.0% | 100.0% | 100.0% |
| straight_through | 100.0% | 100.0% | 100.0% |
| escaped_errors | 0 of 30 straight-through docs | 0 of 18 straight-through docs | 0 of 12 straight-through docs |
| wrong_docs_caught | n/a | n/a | n/a |
| flag_recall | n/a | n/a | n/a |
| flag_precision | n/a | n/a | n/a |
| critical_field_accuracy | 100.0% | 100.0% | 100.0% |
| critical_escaped_errors | 0 of 30 straight-through docs | 0 of 18 straight-through docs | 0 of 12 straight-through docs |
| straight_through (policy critical) | 100.0% | 100.0% | 100.0% |
| critical_escaped_errors (policy critical) | 0 of 30 straight-through docs | 0 of 18 straight-through docs | 0 of 12 straight-through docs |
| text_errors_auto_approved (policy critical) | 0 docs | 0 docs | 0 docs |

## Cost and speed
- tokens in/out per doc: 3775 / 1083
- cost per doc: n/a (set LLM_PRICE_*_PER_M)
- latency p50 / max: 5.6s / 7.5s

## Accuracy per field
| metric | all | clean | degraded |
|---|---|---|---|
| invoice_no | 100.0% | 100.0% | 100.0% |
| invoice_date | 100.0% | 100.0% | 100.0% |
| seller | 100.0% | 100.0% | 100.0% |
| client | 100.0% | 100.0% | 100.0% |
| seller_tax_id | 100.0% | 100.0% | 100.0% |
| client_tax_id | 100.0% | 100.0% | 100.0% |
| iban | 100.0% | 100.0% | 100.0% |
| total_net | 100.0% | 100.0% | 100.0% |
| total_vat | 100.0% | 100.0% | 100.0% |
| total_gross | 100.0% | 100.0% | 100.0% |
| items.description | 100.0% | 100.0% | 100.0% |
| items.qty | 100.0% | 100.0% | 100.0% |
| items.net_price | 100.0% | 100.0% | 100.0% |
| items.net_worth | 100.0% | 100.0% | 100.0% |
| items.vat_rate | 100.0% | 100.0% | 100.0% |
| items.gross_worth | 100.0% | 100.0% | 100.0% |

## Wrong values (gold vs read)
