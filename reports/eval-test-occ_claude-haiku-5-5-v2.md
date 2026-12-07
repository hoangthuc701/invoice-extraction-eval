# Eval: split `test`, model `occ/claude-haiku-5-5`, prompt `v2`
Run 2026-12-07. 20 documents (8 degraded).

| metric | all | clean | degraded |
|---|---|---|---|
| documents | 20 | 12 | 8 |
| failed_runs | 0 | 0 | 0 |
| field_accuracy | 98.9% | 98.3% | 99.7% |
| docs_fully_correct | 65.0% | 50.0% | 87.5% |
| straight_through | 90.0% | 83.3% | 100.0% |
| escaped_errors | 5 of 18 straight-through docs | 4 of 10 straight-through docs | 1 of 8 straight-through docs |
| wrong_docs_caught | 28.6% | 33.3% | 0.0% |
| flag_recall | 25.0% | 28.6% | 0.0% |
| flag_precision | 100.0% | 100.0% | n/a |
| critical_field_accuracy | 100.0% | 100.0% | 100.0% |
| critical_escaped_errors | 0 of 18 straight-through docs | 0 of 10 straight-through docs | 0 of 8 straight-through docs |
| straight_through (policy critical) | 100.0% | 100.0% | 100.0% |
| critical_escaped_errors (policy critical) | 0 of 20 straight-through docs | 0 of 12 straight-through docs | 0 of 8 straight-through docs |
| text_errors_auto_approved (policy critical) | 7 docs | 6 docs | 1 docs |

## Cost and speed
- tokens in/out per doc: 4032 / 1022
- cost per doc: n/a (set LLM_PRICE_*_PER_M)
- latency p50 / max: 5.1s / 7.5s

## Accuracy per field
| metric | all | clean | degraded |
|---|---|---|---|
| invoice_no | 100.0% | 100.0% | 100.0% |
| invoice_date | 100.0% | 100.0% | 100.0% |
| seller | 95.0% | 91.7% | 100.0% |
| client | 100.0% | 100.0% | 100.0% |
| seller_tax_id | 100.0% | 100.0% | 100.0% |
| client_tax_id | 100.0% | 100.0% | 100.0% |
| iban | 100.0% | 100.0% | 100.0% |
| total_net | 100.0% | 100.0% | 100.0% |
| total_vat | 100.0% | 100.0% | 100.0% |
| total_gross | 100.0% | 100.0% | 100.0% |
| items.description | 91.6% | 87.2% | 97.2% |
| items.qty | 100.0% | 100.0% | 100.0% |
| items.net_price | 100.0% | 100.0% | 100.0% |
| items.net_worth | 100.0% | 100.0% | 100.0% |
| items.vat_rate | 100.0% | 100.0% | 100.0% |
| items.gross_worth | 100.0% | 100.0% | 100.0% |

## Wrong values (gold vs read)
- test-001 (degraded) `items.0.description`: `R&M; RICHARDS WOMAN'S BLUE DRESS With Rhinestone Accent Short Sleeves Sz 16W` vs `R&M; RICHARDS WOMAN'S BLUE DRESS With Rhinestone Accent Short Sleeves Sz 16W NWT` (NOT flagged)
- test-003 (clean) `items.5.description`: `Dell Desktop ComputerlIntel Core 2 Duo 8GB 1TB HD Windows 10 PC 22" LCD Wifi` vs `Dell Desktop Computer [Intel Core 2 Duo 8GB 1TB HD [Windows 10 PC 22" LCD Wifi` (NOT flagged)
- test-008 (clean) `items.2.description`: `A boy who grew up eating nightmare It's Okay to Not Be Okay Picturebook 00000000` vs `A boy who grew up eating nightmare It's Okay to Not Be Okay Picturebook` (flagged)
- test-012 (clean) `items.0.description`: `B0028NA06C Shoeless Joe` vs `B0028NAO6C Shoeless Joe` (NOT flagged)
- test-013 (clean) `items.4.description`: `Playstation 2 Slim console white SCPH-90000 boxed Japan PS2` vs `Playstation 2 Slim console white SCPH-90000 boxed Japan PS2 System` (NOT flagged)
- test-014 (clean) `seller`: `Gonzales-Faulkner 2532 lan Springs Suite 638 Williamshire, NE 03882` vs `Gonzales-Faulkner 2532 Ian Springs Suite 638 Williamshire, NE 03882` (NOT flagged)
- test-014 (clean) `items.2.description`: `Jams World Hawaiian 0 Dress Rayon SZ.L` vs `Jams World Hawaiian [?] Dress Rayon sz.L` (flagged)
- test-018 (clean) `items.0.description`: `Dell Desktop Computers 0 Core i5 16GB 2TB HD 512GB SSD 0 Windows 10 PC 22"LCD` vs `Dell Desktop Computers ▯ Core i5 16GB 2TB HD 512GB SSD ▯ Windows 10 PC 22" LCD` (NOT flagged)
