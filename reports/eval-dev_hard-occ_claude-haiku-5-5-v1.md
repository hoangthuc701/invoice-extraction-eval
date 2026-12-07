# Eval: split `dev_hard`, model `occ/claude-haiku-5-5`, prompt `v1`
Run 2026-12-07. 30 documents (0 degraded).

| metric | all | hard |
|---|---|---|
| documents | 30 | 30 |
| failed_runs | 0 | 0 |
| field_accuracy | 98.4% | 98.4% |
| docs_fully_correct | 60.0% | 60.0% |
| straight_through | 93.3% | 93.3% |
| escaped_errors | 10 of 28 straight-through docs | 10 of 28 straight-through docs |
| wrong_docs_caught | 16.7% | 16.7% |
| flag_recall | 22.2% | 22.2% |
| flag_precision | 57.1% | 57.1% |
| critical_field_accuracy | 99.9% | 99.9% |
| critical_escaped_errors | 0 of 28 straight-through docs | 0 of 28 straight-through docs |
| straight_through (policy critical) | 96.7% | 96.7% |
| critical_escaped_errors (policy critical) | 0 of 29 straight-through docs | 0 of 29 straight-through docs |
| text_errors_auto_approved (policy critical) | 11 docs | 11 docs |

## Cost and speed
- tokens in/out per doc: 3919 / 1094
- cost per doc: n/a (set LLM_PRICE_*_PER_M)
- latency p50 / max: 7.1s / 15.2s

## Accuracy per field
| metric | all | hard |
|---|---|---|
| invoice_no | 100.0% | 100.0% |
| invoice_date | 100.0% | 100.0% |
| seller | 100.0% | 100.0% |
| client | 96.7% | 96.7% |
| seller_tax_id | 100.0% | 100.0% |
| client_tax_id | 100.0% | 100.0% |
| iban | 96.7% | 96.7% |
| total_net | 100.0% | 100.0% |
| total_vat | 100.0% | 100.0% |
| total_gross | 100.0% | 100.0% |
| items.description | 88.1% | 88.1% |
| items.qty | 100.0% | 100.0% |
| items.net_price | 100.0% | 100.0% |
| items.net_worth | 100.0% | 100.0% |
| items.vat_rate | 100.0% | 100.0% |
| items.gross_worth | 100.0% | 100.0% |

## Wrong values (gold vs read)
- devhard-001 (hard) `items.0.description`: `Oomphies Boys Ankle Boots Shoes Gray Green Kids Size 2 EUC` vs `Domphies Boys Ankle Boots Shoes Gray Green Kids Size 2 EUC` (NOT flagged)
- devhard-002 (hard) `items.2.description`: `Custom Built Windows 98 Retro Gaming Industrial PC Computer P2 B Montego II 5GB` vs `Custom Built Windows 98 Retro Gaming Industrial PC Computer P2 8 Montego II 5GB` (NOT flagged)
- devhard-004 (hard) `items.0.description`: `Yilong 1'x1.5' 400Lines Area Rug High Density Hand knotted Silk Carpet 221H` vs `Vitong 1'x1.5' 400Lines Area Rug High Density Hand knotted Silk Carpet 221H` (NOT flagged)
- devhard-005 (hard) `items.1.description`: `NEW Wall Mounted Metal Relax Glass and Bottle Holder Wine Cork Storage 4 Rack` vs `NEW Wall Mounted Metal Relax Glass and Bottle Holder Wine Cork Storage & Rack` (NOT flagged)
- devhard-006 (hard) `iban`: `GB48EAPQ46997886926034` vs `GB48EAPO46997886926034` (flagged)
- devhard-009 (hard) `items.5.description`: `Intel Compute Stick PC (32GB, 1.33GHz, 2GB) - BOXSTCK1A32WFC + Wireless Keyboard` vs `Intel Compute Stick PC (32GB, 1.33GHz, 2GB) - BOXSTCK1A32WPC + Wireless Keyboard` (NOT flagged)
- devhard-019 (hard) `items.1.description`: `Nintendo Switch Lite Yellow CONSOLE ONLY No Accessories or Charger [B1-1]` vs `Nintendo Switch Lite Yellow CONSOLE ONLY - No Accessories or Charger [81-1]` (NOT flagged)
- devhard-019 (hard) `items.5.description`: `Sega V Saturn Victor Console RG-JX1 Gray Tested Working Japan` vs `Sega V Saturn Victor Console RG-[X1 Gray Tested Working Japan` (NOT flagged)
- devhard-019 (hard) `items.6.description`: `Nintendo Gameboy Original Console Gray with Box Manual DMB-01 Japan Tested 67` vs `Nintendo Gameboy Original Console Gray with Box Manual DMG-01 Japan Tested 67` (NOT flagged)
- devhard-022 (hard) `items.0.description`: `Toddler Car Rain boots 5` vs `Toddler Car Ram boots 5` (NOT flagged)
- devhard-022 (hard) `items.1.description`: `Skechers Kids' Snap Sprints Sneaker Size 4 Blue/Black 97546l` vs `Skechers Kids' Snap Sprints Sneaker Size 4 Blue/Black 97546I` (NOT flagged)
- devhard-022 (hard) `items.3.description`: `Joma Youth Boy Supercopa 201 Soccer Cleats 4.5 Negro Verde Multitaco Black Green` vs `Joma Youth Boy Supercopa 201 Soccer Cleats 4.5 Negro Verde Multicolor Black Green` (NOT flagged)
- devhard-023 (hard) `items.1.description`: `Nintendo Switch Lite Gray CONSOLE ONLY No Accessories or Charger [B5-2]` vs `Nintendo Switch Lite Gray CONSOLE ONLY - No Accessories or Charger [85-2]` (NOT flagged)
- devhard-026 (hard) `items.0.description`: `Ol Red Wine Glasses Ball Mason Jar Fancy Rednecks Set of 2 New in Box` vs `Of Red Wine Glasses Ball Mason Jar Fancy Rednecks Set of 2 New in Box` (NOT flagged)
- devhard-027 (hard) `items.1.description`: `All Mattel Disney Pixar Model Cars McQueen 1:55 Diecast Lot Choose Loose Kid Toy` vs `All Mattel Disney Pixar Model Cars McQueen 1:55 Diecast Lot Chase Loose Kid Toy` (flagged)
- devhard-027 (hard) `items.3.description`: `foamposite Size 6c` vs `Nasmpsnlke Size 4c` (flagged)
- devhard-027 (hard) `items.5.description`: `Joma Boys Youth Gol-102 Soccer Cleats Shoes Size 1.5 White Red 1.5Y NEW` vs `Jima Boys Youth Girl-102 Soccer Cleats Shoes Size 1.5 White Red 1.5Y NEW` (flagged)
- devhard-028 (hard) `client`: `Allen Inc USS Smith FPO AP 40020` vs `Alien Inc USS Smith FPO AP 40020` (NOT flagged)
