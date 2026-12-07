# Eval: split `test`, model `hada/zai-org/glm-5.3-flash`, prompt `v2`
Run 2026-12-07. 20 documents (8 degraded).

| metric | all | clean | degraded |
|---|---|---|---|
| documents | 20 | 12 | 8 |
| failed_runs | 0 | 0 | 0 |
| field_accuracy | 98.4% | 98.3% | 98.6% |
| docs_fully_correct | 50.0% | 50.0% | 50.0% |
| straight_through | 60.0% | 66.7% | 50.0% |
| escaped_errors | 4 of 12 straight-through docs | 2 of 8 straight-through docs | 2 of 4 straight-through docs |
| wrong_docs_caught | 60.0% | 66.7% | 50.0% |
| flag_recall | 54.5% | 57.1% | 50.0% |
| flag_precision | 35.3% | 100.0% | 15.4% |
| critical_field_accuracy | 99.8% | 100.0% | 99.6% |
| critical_escaped_errors | 0 of 12 straight-through docs | 0 of 8 straight-through docs | 0 of 4 straight-through docs |
| straight_through (policy critical) | 95.0% | 100.0% | 87.5% |
| critical_escaped_errors (policy critical) | 0 of 19 straight-through docs | 0 of 12 straight-through docs | 0 of 7 straight-through docs |
| text_errors_auto_approved (policy critical) | 9 docs | 6 docs | 3 docs |

## Cost and speed
- tokens in/out per doc: 3098 / 2444
- cost per doc: n/a (set LLM_PRICE_*_PER_M)
- latency p50 / max: 14.5s / 60.7s

## Accuracy per field
| metric | all | clean | degraded |
|---|---|---|---|
| invoice_no | 100.0% | 100.0% | 100.0% |
| invoice_date | 100.0% | 100.0% | 100.0% |
| seller | 95.0% | 91.7% | 100.0% |
| client | 100.0% | 100.0% | 100.0% |
| seller_tax_id | 100.0% | 100.0% | 100.0% |
| client_tax_id | 100.0% | 100.0% | 100.0% |
| iban | 95.0% | 100.0% | 87.5% |
| total_net | 100.0% | 100.0% | 100.0% |
| total_vat | 100.0% | 100.0% | 100.0% |
| total_gross | 100.0% | 100.0% | 100.0% |
| items.description | 89.2% | 87.2% | 91.7% |
| items.qty | 100.0% | 100.0% | 100.0% |
| items.net_price | 100.0% | 100.0% | 100.0% |
| items.net_worth | 100.0% | 100.0% | 100.0% |
| items.vat_rate | 100.0% | 100.0% | 100.0% |
| items.gross_worth | 100.0% | 100.0% | 100.0% |

## Wrong values (gold vs read)
- test-001 (degraded) `items.0.description`: `R&M; RICHARDS WOMAN'S BLUE DRESS With Rhinestone Accent Short Sleeves Sz 16W` vs `R&M; RICHARDS WOMAN'S BLUE DRESS With Rhinestone Accent Short Sleeves Sz 16W NWT` (NOT flagged)
- test-003 (clean) `items.5.description`: `Dell Desktop ComputerlIntel Core 2 Duo 8GB 1TB HD Windows 10 PC 22" LCD Wifi` vs `Dell Desktop Computer□Intel Core 2 Duo 8GB 1TB HD □Windows 10 PC 22" LCD Wifi` (flagged)
- test-004 (degraded) `iban`: `GB49OKCD66731511692442` vs `GB49OKCD6731511692442` (flagged)
- test-008 (clean) `items.2.description`: `A boy who grew up eating nightmare It's Okay to Not Be Okay Picturebook 00000000` vs `A boy who grew up eating nightmare It's Okay to Not Be Okay Picturebook □□□□□□□` (flagged)
- test-009 (degraded) `items.1.description`: `Floral Style Vintage 5X7 Handmade Bidjar Foyer Rug Oriental Home Decor Carpet` vs `Fioral Style Vintage SX7 Handmade Bidjar Foyer Rug Oriental Home Decor Carpet` (flagged)
- test-012 (clean) `items.0.description`: `B0028NA06C Shoeless Joe` vs `B0028NAO6C Shoeless Joe` (NOT flagged)
- test-013 (clean) `items.4.description`: `Playstation 2 Slim console white SCPH-90000 boxed Japan PS2` vs `Playstation 2 Slim console white SCPH-90000 boxed Japan PS2 System` (NOT flagged)
- test-014 (clean) `seller`: `Gonzales-Faulkner 2532 lan Springs Suite 638 Williamshire, NE 03882` vs `Gonzales-Faulkner 2532 Ian Springs Suite 638 Williamshire, NE 03882` (NOT flagged)
- test-014 (clean) `items.2.description`: `Jams World Hawaiian 0 Dress Rayon SZ.L` vs `Jams World Hawaiian � Dress Rayon sz.L` (flagged)
- test-018 (clean) `items.0.description`: `Dell Desktop Computers 0 Core i5 16GB 2TB HD 512GB SSD 0 Windows 10 PC 22"LCD` vs `Dell Desktop Computers □ Core i5 16GB 2TB HD 512GB SSD □ Windows 10 PC 22" LCD` (flagged)
- test-019 (degraded) `items.2.description`: `15"x15" White Decorative Coffee Table Top Lapis Lazuli Marquetery Patio Décor` vs `15"x15" White Decorative Coffee Table Top Lapis Lazuli Marquetry Patio Décor` (NOT flagged)
