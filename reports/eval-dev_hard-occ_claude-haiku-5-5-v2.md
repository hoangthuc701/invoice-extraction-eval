# Eval: split `dev_hard`, model `occ/claude-haiku-5-5`, prompt `v2`
Run 2026-12-07. 30 documents (0 degraded).

| metric | all | hard |
|---|---|---|
| documents | 30 | 30 |
| failed_runs | 0 | 0 |
| field_accuracy | 98.3% | 98.3% |
| docs_fully_correct | 56.7% | 56.7% |
| straight_through | 33.3% | 33.3% |
| escaped_errors | 3 of 10 straight-through docs | 3 of 10 straight-through docs |
| wrong_docs_caught | 76.9% | 76.9% |
| flag_recall | 68.4% | 68.4% |
| flag_precision | 22.4% | 22.4% |
| critical_field_accuracy | 99.8% | 99.8% |
| critical_escaped_errors | 0 of 10 straight-through docs | 0 of 10 straight-through docs |
| straight_through (policy critical) | 93.3% | 93.3% |
| critical_escaped_errors (policy critical) | 0 of 28 straight-through docs | 0 of 28 straight-through docs |
| text_errors_auto_approved (policy critical) | 11 docs | 11 docs |

## Cost and speed
- tokens in/out per doc: 4167 / 1107
- cost per doc: n/a (set LLM_PRICE_*_PER_M)
- latency p50 / max: 6.3s / 9.7s

## Accuracy per field
| metric | all | hard |
|---|---|---|
| invoice_no | 100.0% | 100.0% |
| invoice_date | 100.0% | 100.0% |
| seller | 96.7% | 96.7% |
| client | 96.7% | 96.7% |
| seller_tax_id | 100.0% | 100.0% |
| client_tax_id | 100.0% | 100.0% |
| iban | 93.3% | 93.3% |
| total_net | 100.0% | 100.0% |
| total_vat | 100.0% | 100.0% |
| total_gross | 100.0% | 100.0% |
| items.description | 88.9% | 88.9% |
| items.qty | 100.0% | 100.0% |
| items.net_price | 100.0% | 100.0% |
| items.net_worth | 100.0% | 100.0% |
| items.vat_rate | 100.0% | 100.0% |
| items.gross_worth | 100.0% | 100.0% |

## Wrong values (gold vs read)
- devhard-001 (hard) `items.0.description`: `Oomphies Boys Ankle Boots Shoes Gray Green Kids Size 2 EUC` vs `Domphies Boys Ankle Boots Shoes Gray Green Kids Size 2 EUC` (flagged)
- devhard-002 (hard) `items.2.description`: `Custom Built Windows 98 Retro Gaming Industrial PC Computer P2 B Montego II 5GB` vs `Custom Built Windows 98 Retro Gaming Industrial PC Computer P2 8 Montego II 5GB` (flagged)
- devhard-003 (hard) `items.5.description`: `Women Sexy Lingerie Lace Dress Underwear Babydoll Sleepwear G-string Bikini Lot` vs `Women Sexy Lingerie Lace Dress Underwear Babydoll Sleepwear G-string Bikini Set` (NOT flagged)
- devhard-004 (hard) `items.0.description`: `Yilong 1'x1.5' 400Lines Area Rug High Density Hand knotted Silk Carpet 221H` vs `Vitong 1'x1.5' 400Lines Area Rug High Density Hand knotted Silk Carpet 221H` (flagged)
- devhard-005 (hard) `items.1.description`: `NEW Wall Mounted Metal Relax Glass and Bottle Holder Wine Cork Storage 4 Rack` vs `NEW Wall Mounted Metal Relax Glass and Bottle Holder Wine Cork Storage & Rack` (NOT flagged)
- devhard-006 (hard) `iban`: `GB48EAPQ46997886926034` vs `GB48EAPO46997886926034` (flagged)
- devhard-019 (hard) `items.1.description`: `Nintendo Switch Lite Yellow CONSOLE ONLY No Accessories or Charger [B1-1]` vs `Nintendo Switch Lite Yellow CONSOLE ONLY - No Accessories or Charger [81-1]` (NOT flagged)
- devhard-019 (hard) `items.6.description`: `Nintendo Gameboy Original Console Gray with Box Manual DMB-01 Japan Tested 67` vs `Nintendo Gameboy Original Console Gray with Box Manual DMG-01 Japan Tested 67` (NOT flagged)
- devhard-022 (hard) `items.0.description`: `Toddler Car Rain boots 5` vs `Toddler Car Ram boots 5` (flagged)
- devhard-022 (hard) `items.1.description`: `Skechers Kids' Snap Sprints Sneaker Size 4 Blue/Black 97546l` vs `Skechers Kids' Snap Sprints Sneaker Size 4 Blue/Black 97546I` (flagged)
- devhard-022 (hard) `items.3.description`: `Joma Youth Boy Supercopa 201 Soccer Cleats 4.5 Negro Verde Multitaco Black Green` vs `Joma Youth Boy Supercopa 201 Soccer Cleats 4.5 Negro Verde Multibloco Black Green` (flagged)
- devhard-023 (hard) `items.1.description`: `Nintendo Switch Lite Gray CONSOLE ONLY No Accessories or Charger [B5-2]` vs `Nintendo Switch Lite Gray CONSOLE ONLY - No Accessories or Charger [85-2]` (flagged)
- devhard-026 (hard) `items.0.description`: `Ol Red Wine Glasses Ball Mason Jar Fancy Rednecks Set of 2 New in Box` vs `Of Red Wine Glasses Ball Mason Jar Fancy Rednecks Set of 2 New in Box` (flagged)
- devhard-027 (hard) `seller`: `Long, Craig and Ford 0825 Nathan Garden Apt. 573 Briannaside, GA 63563` vs `Long, Craig and Ford 0825 Nathan Garden Apt. 573 Brannaside, GA 63563` (NOT flagged)
- devhard-027 (hard) `items.1.description`: `All Mattel Disney Pixar Model Cars McQueen 1:55 Diecast Lot Choose Loose Kid Toy` vs `All Mattel Disney Pixar Model Cars McQueen 1:55 Diecast Lot Chase Loose Kid Toy` (flagged)
- devhard-027 (hard) `items.3.description`: `foamposite Size 6c` vs `Nasmpoitie Size 4c` (flagged)
- devhard-027 (hard) `items.5.description`: `Joma Boys Youth Gol-102 Soccer Cleats Shoes Size 1.5 White Red 1.5Y NEW` vs `Jima Boys Youth Girl-102 Soccer Cleats Shoes Size 1.5 White Red 1.5Y NEW` (flagged)
- devhard-028 (hard) `client`: `Allen Inc USS Smith FPO AP 40020` vs `Alien Inc USS Smith FPO AP 40020` (NOT flagged)
- devhard-029 (hard) `iban`: `GB27XROJ22702939702011` vs `GB27XRO[22702939702011` (flagged)
