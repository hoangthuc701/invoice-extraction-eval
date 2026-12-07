# Eval: split `dev`, model `hada/zai-org/glm-5.3-flash`, prompt `v2`
Run 2026-12-07. 30 documents (12 degraded).

| metric | all | clean | degraded |
|---|---|---|---|
| documents | 30 | 18 | 12 |
| failed_runs | 0 | 0 | 0 |
| field_accuracy | 99.7% | 99.7% | 99.8% |
| docs_fully_correct | 90.0% | 88.9% | 91.7% |
| straight_through | 80.0% | 94.4% | 58.3% |
| escaped_errors | 3 of 24 straight-through docs | 2 of 17 straight-through docs | 1 of 7 straight-through docs |
| wrong_docs_caught | 0.0% | 0.0% | 0.0% |
| flag_recall | 0.0% | 0.0% | 0.0% |
| flag_precision | 0.0% | 0.0% | 0.0% |
| critical_field_accuracy | 100.0% | 100.0% | 100.0% |
| critical_escaped_errors | 0 of 24 straight-through docs | 0 of 17 straight-through docs | 0 of 7 straight-through docs |
| straight_through (policy critical) | 93.3% | 100.0% | 83.3% |
| critical_escaped_errors (policy critical) | 0 of 28 straight-through docs | 0 of 18 straight-through docs | 0 of 10 straight-through docs |
| text_errors_auto_approved (policy critical) | 3 docs | 2 docs | 1 docs |

## Cost and speed
- tokens in/out per doc: 3090 / 2240
- cost per doc: n/a (set LLM_PRICE_*_PER_M)
- latency p50 / max: 14.6s / 64.6s

## Accuracy per field
| metric | all | clean | degraded |
|---|---|---|---|
| invoice_no | 100.0% | 100.0% | 100.0% |
| invoice_date | 100.0% | 100.0% | 100.0% |
| seller | 100.0% | 100.0% | 100.0% |
| client | 96.7% | 94.4% | 100.0% |
| seller_tax_id | 100.0% | 100.0% | 100.0% |
| client_tax_id | 100.0% | 100.0% | 100.0% |
| iban | 100.0% | 100.0% | 100.0% |
| total_net | 100.0% | 100.0% | 100.0% |
| total_vat | 100.0% | 100.0% | 100.0% |
| total_gross | 100.0% | 100.0% | 100.0% |
| items.description | 98.5% | 98.7% | 98.3% |
| items.qty | 100.0% | 100.0% | 100.0% |
| items.net_price | 100.0% | 100.0% | 100.0% |
| items.net_worth | 100.0% | 100.0% | 100.0% |
| items.vat_rate | 100.0% | 100.0% | 100.0% |
| items.gross_worth | 100.0% | 100.0% | 100.0% |

## Wrong values (gold vs read)
- dev-001 (clean) `items.5.description`: `Beyblade Burst B-163 Superking Brave Valkyrie.Ev' 2A Top /Launcher /Grip Kid Toy` vs `Beyblade Burst B-163 Superking Brave Valkrie.Ev' 2A Top /Launcher /Grip Kid Toy` (NOT flagged)
- dev-006 (degraded) `items.0.description`: `2pcs baby boys clothes cotton hoodied top+pants baby boys Outfits gentleman` vs `2pcs baby boys clothes cotton hoodie top+pants baby boys Outfits gentleman` (NOT flagged)
- dev-023 (clean) `client`: `Stewart, Fields and Scott 07095 Robert Cape Marquezburgh, DC 81706` vs `Stewart, Fields and Scott, 07095 Robert Cape, Marquezburg, DC 81706` (NOT flagged)
