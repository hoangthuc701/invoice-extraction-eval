# Eval: split `dev_hard`, model `hada/zai-org/glm-5.3-flash`, prompt `v2`
Run 2026-12-07. 30 documents (0 degraded).

| metric | all | hard |
|---|---|---|
| documents | 30 | 30 |
| failed_runs | 0 | 0 |
| field_accuracy | 95.5% | 95.5% |
| docs_fully_correct | 26.7% | 26.7% |
| straight_through | 0.0% | 0.0% |
| escaped_errors | 0 of 0 straight-through docs | 0 of 0 straight-through docs |
| wrong_docs_caught | 100.0% | 100.0% |
| flag_recall | 98.0% | 98.0% |
| flag_precision | 18.4% | 18.4% |
| critical_field_accuracy | 99.3% | 99.3% |
| critical_escaped_errors | 0 of 0 straight-through docs | 0 of 0 straight-through docs |
| straight_through (policy critical) | 16.7% | 16.7% |
| critical_escaped_errors (policy critical) | 0 of 5 straight-through docs | 0 of 5 straight-through docs |
| text_errors_auto_approved (policy critical) | 4 docs | 4 docs |

## Cost and speed
- tokens in/out per doc: 3210 / 2671
- cost per doc: n/a (set LLM_PRICE_*_PER_M)
- latency p50 / max: 17.5s / 44.5s

## Accuracy per field
| metric | all | hard |
|---|---|---|
| invoice_no | 100.0% | 100.0% |
| invoice_date | 100.0% | 100.0% |
| seller | 90.0% | 90.0% |
| client | 90.0% | 90.0% |
| seller_tax_id | 93.3% | 93.3% |
| client_tax_id | 100.0% | 100.0% |
| iban | 90.0% | 90.0% |
| total_net | 100.0% | 100.0% |
| total_vat | 100.0% | 100.0% |
| total_gross | 100.0% | 100.0% |
| items.description | 71.9% | 71.9% |
| items.qty | 99.3% | 99.3% |
| items.net_price | 100.0% | 100.0% |
| items.net_worth | 100.0% | 100.0% |
| items.vat_rate | 100.0% | 100.0% |
| items.gross_worth | 100.0% | 100.0% |

## Wrong values (gold vs read)
- devhard-001 (hard) `seller_tax_id`: `986-85-0797` vs `986-83-0797` (flagged)
- devhard-001 (hard) `items.0.description`: `Oomphies Boys Ankle Boots Shoes Gray Green Kids Size 2 EUC` vs `Dompihes Boys Ankle Boots Shoes Gray Green Kids Size 2 EUC` (flagged)
- devhard-001 (hard) `items.3.description`: `INC International Concepts Children Shoes nvyzc7, Black, Size Little Kid 2.5` vs `RNC International Concepts Children Shoes nvyyc7, Black, Size Little Kid 2.5` (flagged)
- devhard-002 (hard) `items.2.description`: `Custom Built Windows 98 Retro Gaming Industrial PC Computer P2 B Montego II 5GB` vs `Custom Built Windows 98 Retro Gaming Industrial PC Computer P2 8 Montego II 5GB` (flagged)
- devhard-002 (hard) `items.5.description`: `Dell Optiplex Desktop Computer PC Quad Core i5 16GB 1TB HD Wifi Windows 10 Pro` vs `Dell Optiplex Desktop Computer PC Quad Core i5 16GB 1TB HD With Windows 10 Pro` (flagged)
- devhard-003 (hard) `seller`: `Gibson Ltd 92975 Scott Mount Lake Laurentown, ND 29361` vs `Gibson Ltd 92975 Scott Mount Lake Laurenttown, ND 29361` (flagged)
- devhard-003 (hard) `items.1.description`: `Lilly Pulitzer Lillywood California 8 Shift Dress` vs `Lilly Pulitzer Lillywood California S Shift Dress` (flagged)
- devhard-003 (hard) `items.6.description`: `Women's Almatrichi Madrid Dress Chevron Boho Ethnic Exotic Tribal Size 42 L` vs `Women's Almatrichi Madina Dress Chevron Boho Ethnic Exotic Tribal Size 42 L` (flagged)
- devhard-004 (hard) `items.0.description`: `Yilong 1'x1.5' 400Lines Area Rug High Density Hand knotted Silk Carpet 221H` vs `Yilong 3'x1.5' 400Lines Area Rug High Density Hand Knotted Silk Carpet 221M` (flagged)
- devhard-006 (hard) `items.0.description`: `2pcs baby boys clothes cotton hoodied top+pants baby boys Outfits gentleman` vs `2pcs baby boys clothes cotton hooded top+pants baby boys outfits gentleman.` (flagged)
- devhard-007 (hard) `items.0.description`: `12" Marble Lapis Inlay Chess Table Top With 2" Pieces & 15" Wooden Stand W537` vs `12" Marble Lapis Inlay Chess Table Top With 2" Pieces & 15" Wooden Stand WS17` (flagged)
- devhard-008 (hard) `items.4.description`: `SAMA RGB Gaming PC Desktop Computer i5 3.7GHz Nvidia GTX 1060 16GB Windows 10` vs `SAMA RGB Gaming PC Desktop Computer i5 3.1GHz Nvidia GTX 1060 16GB Windows 10` (flagged)
- devhard-009 (hard) `items.0.description`: `HP Desktop Computer 400 G1 Core i3 3.4GHz 8GB 256GB SSD 19" LCD Windows 10 PC` vs `HP Desktop Computer 400 G1 Core i3 3.40Ghz 8GB 256GB SSD 19" LCD Windows 10 PC` (flagged)
- devhard-009 (hard) `items.5.description`: `Intel Compute Stick PC (32GB, 1.33GHz, 2GB) - BOXSTCK1A32WFC + Wireless Keyboard` vs `Intel Compute Stick PC (32GB, 1.33GHz, 2GB) - BOXSTCK1A32WPC + Wireless Keyboard` (flagged)
- devhard-010 (hard) `items.1.description`: `Blue Shiny Stone Floral Art Dinning Table Top Marble Kitchen Table Top 48 Inches` vs `Blue Shiny Stone Floral Art Dining Table Top Marble Kitchen Table Top 48 inches` (flagged)
- devhard-010 (hard) `items.2.description`: `24" Sale Online Coffee Top Table Marquetry Inlay Floral Design Christmas Gift` vs `24" Sale Online Coffee Top Table Marquetry Inday Floral Design Christmas Gift` (flagged)
- devhard-011 (hard) `iban`: `GB78DQDN59792115898542` vs `GB78DQON59792115898542` (flagged)
- devhard-011 (hard) `items.0.description`: `That Quail Robert` vs `That Quai Robert` (flagged)
- devhard-013 (hard) `iban`: `GB10SIZT52690986751126` vs `GB10SI2T52690986751126` (flagged)
- devhard-013 (hard) `items.4.description`: `HP ProDesk 600 G5 Mini Desktop Computer i5-9500T 8GB 256GB SSD W10 (new)` vs `HP ProDesk 600 G5 Mini Desktop Computer i5-8500T 8GB 256GB SSD W10 (new)` (flagged)
- devhard-016 (hard) `seller`: `Potts, Reed and Miller USCGC Weeks FPO AA 06868` vs `Potte, Reed and Miller
USCGC Weeks
FPO AA 06868` (flagged)
- devhard-016 (hard) `items.0.description`: `PlayStation 5 Console Disc Version **PREORDER**` vs `PlayStation 5 Console Disc Version **PREORDER**[111]` (flagged)
- devhard-016 (hard) `items.2.description`: `Nintendo Gameboy Pocket Console Clear Purple with Box MGB-001 Japan Tested 53` vs `Nintendo Gameboy Pocket Console Clear Purple with Box MGB-001 Japan Tested S3` (flagged)
- devhard-017 (hard) `items.2.qty`: `5,00` vs `3.00` (flagged)
- devhard-019 (hard) `items.0.description`: `Sony PlayStation 5 Digital Edition 825GB Video Game Console White` vs `Sony PlayStation 5 Digital Edition B25GB Video Game Console - White` (flagged)
- devhard-019 (hard) `items.1.description`: `Nintendo Switch Lite Yellow CONSOLE ONLY No Accessories or Charger [B1-1]` vs `Nintendo Switch Lite Yellow CONSOLE ONLY * No Accessories or Charger [81-1]` (flagged)
- devhard-019 (hard) `items.3.description`: `Nintendo 64 N64 Console Black Japan Tested Working NUSHA` vs `Nintendo 64 N64 Console Black Japan Tested Working NUJSHA` (flagged)
- devhard-019 (hard) `items.5.description`: `Sega V Saturn Victor Console RG-JX1 Gray Tested Working Japan` vs `Sega V Saturn Vector Console RG-JX1 Gray Tested Working Japan` (flagged)
- devhard-019 (hard) `items.6.description`: `Nintendo Gameboy Original Console Gray with Box Manual DMB-01 Japan Tested 67` vs `Nintendo Gameboy Original Console Gray with Box Manual DMG-01 Japan Tested 67` (flagged)
- devhard-020 (hard) `items.0.description`: `Beach Lunch Lounge Striped Shirt Dress Large Navy Blue White Long Sleeve Causal` vs `Beach Lunch Lounge Striped Shirt Dress Large Navy Blue White Long Sleeve Casual` (flagged)
- devhard-020 (hard) `items.3.description`: `Johnny Was Medium Linen Wrap Dress Dessert Rose Embroiderd Bohemian` vs `Johnny Was Medium Linen Wrap Dress Dessert Rose Embroisderd Bohemian` (flagged)
- devhard-022 (hard) `seller`: `Adkins, Campbell and Butler PSC 8125, Box 9401 APO AA 65326` vs `Adkins, Campbell and Butler PSC 6125, Box 9401 APO AA 65326` (flagged)
- devhard-022 (hard) `client`: `Bird, Bates and Johnston 970 Rowe Street Kristieton, CO 20645` vs `Bird, Bates and Johnston 970 Rowe Street Kristieton, CO 20643` (flagged)
- devhard-022 (hard) `items.0.description`: `Toddler Car Rain boots 5` vs `Toddler Car Rain Boots 3` (flagged)
- devhard-023 (hard) `client`: `Stewart, Fields and Scott 07095 Robert Cape Marquezburgh, DC 81706` vs `Stewart, Fields and Scott 07095 Robert Cape Marquezburg, DC 81706` (NOT flagged)
- devhard-023 (hard) `items.0.description`: `SONY Playstation2 Console SCPH-50000 " Peal Color " / TESTED 11176` vs `SONY Playstation2 Console SCPH-50000 " Pearl Color " / TESTED 11176` (flagged)
- devhard-023 (hard) `items.1.description`: `Nintendo Switch Lite Gray CONSOLE ONLY No Accessories or Charger [B5-2]` vs `Nintendo Switch Lite Gray CONSOLE ONLY - No Accessories or Charger [85-2]` (flagged)
- devhard-023 (hard) `items.3.description`: `B351 Nintendo new 3DS console White Japan w/stylus pen` vs `B331 Nintendo new 3DS console White Japan w/stylus pen` (flagged)
- devhard-024 (hard) `items.2.description`: `Ann Taylor LOFT 3/4 Knit Sleeve Dress Size 0` vs `Ann Taylor LOFT 3/4 Knit Sleeve Dress Size 8` (flagged)
- devhard-026 (hard) `items.0.description`: `Ol Red Wine Glasses Ball Mason Jar Fancy Rednecks Set of 2 New in Box` vs `Of Red Wine Glasses Ball Mason Jar Fancy Rednecks Set of 2 New in Box` (flagged)
- devhard-026 (hard) `items.1.description`: `Single Bottle Wine Holder Mini Bar Painted & Signed by Artist Alejandro Lopez` vs `Single Bottle Wine Holder Mns Bar Painted & Signed by Artist Alejandra Lopez` (flagged)
- devhard-027 (hard) `seller_tax_id`: `919-96-0967` vs `819-96-0967` (flagged)
- devhard-027 (hard) `iban`: `GB85FXWI03764269520259` vs `GB85FXW03764269520259` (flagged)
- devhard-027 (hard) `items.0.description`: `Hot Toys COSB748 Mandalorian & The Child COSBABY Mini Figure Model Collection` vs `Jada Toys C3P0 & R2D2 Mandalorian & The Child C028ABBY Min Figure Model Collection` (flagged)
- devhard-027 (hard) `items.1.description`: `All Mattel Disney Pixar Model Cars McQueen 1:55 Diecast Lot Choose Loose Kid Toy` vs `All Matter Disney Pixar Model Cars McQueen 1:55 Diecast Lot Choose Loose Kid Toy` (flagged)
- devhard-027 (hard) `items.3.description`: `foamposite Size 6c` vs `Naamponte Size 4c` (flagged)
- devhard-027 (hard) `items.5.description`: `Joma Boys Youth Gol-102 Soccer Cleats Shoes Size 1.5 White Red 1.5Y NEW` vs `Joma Boys Youth Gol 802 Soccer Cleats Shoes Size 1.5 White Red 1.57 NEW` (flagged)
- devhard-028 (hard) `client`: `Allen Inc USS Smith FPO AP 40020` vs `Alien Inc
USS Smith
FPO AP 40020` (flagged)
- devhard-028 (hard) `items.2.description`: `Pre Order New Sony PlayStation 5 Console Disk Version Ships Fast 11/12 Confirmed` vs `Pre Order New Sony PlayStation 5 Console Disc Version Ships Fast 11/12 Confirmed!` (flagged)
- devhard-029 (hard) `items.1.description`: `Sony PlayStation 3 150GB Charcoal Black Console (Used)` vs `Sony PlayStation 3 160GB Charcoal Black Console (Used)` (flagged)
