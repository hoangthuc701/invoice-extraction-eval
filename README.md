# Invoice extraction with measured accuracy and a review queue

Turns invoices (digital PDFs, scans, phone photos, email attachments) into structured
data with line items, checks the numbers, and sends only the doubtful documents to a
person. Accuracy is measured on a held-out set of labelled invoices, not on hand-picked
examples.

![Review screen: a receipt photo next to the extracted fields; the line items do not add up, so the total is highlighted and the invoice is held](docs/review-screen.png)

*A real model error, caught. On this receipt the model added VAT on top of prices that already
included it. The lines no longer add up to the total, so the invoice is held and the field is
highlighted with the reason.*

**In short** (claude-haiku-5-5, all numbers measured on documents the prompt and rules were
never tuned on):
- **Phone photos of real Portuguese receipts, 40 unseen:** 87–88% of labelled fields read
  correctly. As run, **no real misreading was auto-approved**; every wrong invoice that went
  through was a labelling error, checked against the photo. After later bug fixes in the
  checks, 1 of 40 would have slipped through (an invoice number, which nothing can verify).
- **The price of that safety:** on real receipts most invoices still go to a person. As run,
  5–25% went straight through; with the later fixes, 25–45%.
- **Digital invoices, 20 unseen (8 synthetically degraded):** 100% of amounts, IDs, dates and
  IBANs correct, 90% straight through, no critical error auto-approved.
- **Cost and speed:** about $0.0009 per invoice at list price, 5–7 s median per invoice.
- **Two models compared** on the same prompt: Haiku beat glm-5.3-flash on accuracy, speed and
  cost.

Details, caveats and every number's source are below.

The question this project answers:

> On invoices the prompt was never tuned on, what share goes straight through with no
> human touch, and when the model is wrong, does the system notice?

## Results

Test split, 20 invoices the prompt was never tuned on (8 synthetically degraded), run once
on 2026-12-07 with claude-haiku-5-5 and prompt v2. Full report:
[reports/eval-test-occ_claude-haiku-5-5-v2.md](reports/eval-test-occ_claude-haiku-5-5-v2.md).
The cached model replies are in `runs/`, so every number can be re-scored without new API calls.

| metric (test, 20 docs) | policy `all` | policy `critical` |
|---|---|---|
| critical field accuracy (amounts, IDs, dates, IBAN) | 100% | 100% |
| all fields, against the labels as given | 98.9% | 98.9% |
| straight-through (no human touch) | 90% | 100% |
| critical errors auto-approved | 0 | 0 |
| invoices auto-approved with a text disagreement | 5 | 7 |
| tokens in / out per invoice | 4032 / 1022 | |
| latency p50 / max | 5.1 s / 7.5 s | |
| cost per invoice, Anthropic list price | ~$0.0009 (about $0.90 per 1,000) | |

**Cost.** Measured tokens × list price for claude-haiku-5-5 ($0.10 in / $0.50 out per
million tokens, December 2026): 4032 × 0.10 / 1M + 1022 × 0.50 / 1M ≈ $0.0009 per invoice.
The runs here actually went through a discounted reseller that bills a flat minimum per
request, about $0.0001 per invoice; a client on the official API should budget the list price.

**What the 8 text disagreements were.** After the run, each one was checked by eye against
the image. The labels were not changed, so the numbers above stand as measured.
- 4 look like label errors, where the model matches the image and the label does not:
  - a description cut short ("...Sz 16W" with "NWT" missing; "...Japan PS2" with "System" missing);
  - "lan" for the street name "Ian";
  - a product code with O read as 0.
- 4 are characters the source font could not draw, shown as empty boxes. There is no
  correct reading: the label has "l", "0" or "00000000", and the model wrote "[", "[?]",
  "▯" or left it out.

**What this does and does not show.** On this test set the model made no misreading I could
confirm, so the test set cannot measure whether the review queue catches errors.
That evidence comes only from dev_hard (below), where the photos are much worse. The
synthetic degradation used for the test set turned out mild: the degraded invoices scored
higher than the clean ones.

### Second model: glm-5.3-flash, same prompt v2, no retuning

Run 2026-12-07 on the same splits, untouched prompt and rules. GLM is a reasoning model: it
needs `LLM_MAX_TOKENS=16000` or it can spend the whole output budget thinking and return
nothing.

| | Haiku test | GLM test | Haiku dev_hard | GLM dev_hard |
|---|---|---|---|---|
| critical field accuracy | 100% | 99.8% | 99.8% | 99.3% |
| all fields | 98.9% | 98.4% | 98.3% | 95.5% |
| critical errors auto-approved (either policy) | 0 | 0 | 0 | 0 |
| policy `all`: straight-through | 90% | 60% | 33.3% | 0% |
| policy `critical`: straight-through | 100% | 95% | 93.3% | 16.7% |
| policy `critical`: auto-approved with a text error | 7 | 9 | 11 | 4 |
| tokens out per invoice | 1022 | 2444 | | 2671 |
| latency p50 | 5.1 s | 14.5 s | | 17.5 s |

- GLM misread more critical values (tax IDs, a quantity, IBAN characters), and every one of
  them was flagged: the arithmetic, the checksum or GLM's own low confidence caught it.
  This is the review queue doing its job on a weaker reader.
- GLM marks far more fields as doubtful, so fewer invoices go straight through. On bad photos
  under policy `all` it sends every invoice to a person.
- Haiku is more accurate, about 3x faster and writes fewer than half the output tokens.
- Cost, same reseller for both, test split tokens × its per-token prices: Haiku ≈ 0.96 ₫ and
  GLM ≈ 1.81 ₫ per invoice. Both are below the reseller's per-request minimum, so the bill was
  3 ₫ (Haiku) and 4 ₫ (GLM) per invoice. GLM is cheaper per token but spends more tokens, so it
  ends up costing more. For this task Haiku wins on every axis measured.

### Real phone photos (real_photo, 20 Portuguese receipts and invoices)

Photos taken with a phone of real purchase receipts, annotated by other people (source below).
This is the first split here that is not synthetic, and it is much harder: thermal paper,
faded print, folds, handwriting on top, day-first dates, two VAT rates on one receipt. Only
the 6 fields the annotators labelled are scored: invoice number, date, seller and client tax
ID, VAT and total. The labels are kept exactly as annotated, errors included.

**As run** (prompt v2 and rules unchanged from the test run, 2026-12-07; reports
[Haiku](reports/eval-real_photo-occ_claude-haiku-5-5-v2-as-run.md),
[GLM](reports/eval-real_photo-hada_zai-org_glm-5.3-flash-v2-as-run.md)):

| | Haiku | GLM |
|---|---|---|
| field accuracy, against the labels as given | 77.5% | 66.7% |
| failed runs | 0 | 2 (thinking used all 16,000 output tokens) |
| straight-through, policy `all` / `critical` | 5% / 5% | 0% / 0% |
| wrong invoices auto-approved | 0 | 0 |
| tokens in / out per invoice | 4151 / 1022 | 2877 / 5012 |
| latency p50 / max | 6.2 s / 11.9 s | 43.4 s / 90.5 s |
| cost per invoice at list price | ~$0.0009 | ~$0.0029 |

"0 auto-approved" here is luck, not the review queue working. Receipts print the time next
to the date ("2019-02-05 14:41"), the model copied it, the date rule could not parse it, and
that one flag held almost every invoice. Every one of Haiku's 27 disagreements was checked
by eye against the photo:

| cause | fields | what it is |
|---|---|---|
| date copied with the time, or as "2019 10 15" | 9 | a gap in the rules and scoring, not a misreading |
| prefix or label word kept ("FT 014/6892", "PT 514407395", "NIPC 503…") | 7 | labelling convention: both forms are printed |
| label error, the model matches the photo | 3 | seller tax ID ends 526 not 525 (checksum agrees); invoice number digit; VAT "10.100" for 10,10 |
| **real model error** | 8 | 4 tax IDs with a wrong digit, 1 invoice number written as "[obscured]", 1 VAT taken from one of two VAT rates, 2 values left empty (a faint client tax ID; VAT on another two-rate receipt) |

5 of the 8 real errors were flagged. The 3 that were not, a tax ID misread and the 2 empty
values, sat on invoices held only by the date flag.

**After two rule fixes found on this split** (post-hoc, so these numbers are tuned on
real_photo and are not a held-out result; current reports
[Haiku](reports/eval-real_photo-occ_claude-haiku-5-5-v2.md),
[GLM](reports/eval-real_photo-hada_zai-org_glm-5.3-flash-v2.md)):
1. a date followed by a time is read as the date;
2. with `country = PT` (a per-client setting) dates are day-first, and tax IDs must pass the
   Portuguese NIF check digit (mod 11). Across both models, every tax ID with a wrong
   digit (4 Haiku, 6 GLM) fails it, and every correct reading passes except real-013
   (below).

| | Haiku | GLM |
|---|---|---|
| field accuracy | 85.0% | 77.5% |
| straight-through, policy `all` / `critical` | 35% / 50% | 5% / 15% |
| wrong invoices auto-approved, `all` | 3 of 7 | 1 of 1 |
| … of which a real misreading (rest: prefix convention) | **1** (VAT left empty) | 0 |
| wrong invoices auto-approved, `critical` | 5 of 10 | 2 of 3 |
| … of which a real misreading | **2** (VAT empty; faint client tax ID empty) | 0 |

The GLM column includes one retry: real-003, which failed in the as-run, succeeded when the
re-score called the model again. real-018 still fails.

What this shows:
- With the date gap closed, the checksum catches every misread tax ID, and real misreadings
  slip through only as **empty values the model marked high confidence**. A missing VAT or
  client tax ID breaks no rule, so nothing flags it. That is the next rule to add, and it
  needs fresh photos to test it on.
- Haiku is far better than GLM on real photos: more accurate, 7x faster, a fifth of the
  output tokens, no failed runs. GLM marks so much as doubtful that almost nothing goes
  straight through.
- Straight-through on real receipts is 35-50% for Haiku, not the 90-100% of the clean test
  set. Quote real-photo numbers to a client whose documents are photos.
- real-013's seller tax ID is labelled 502507920, which fails the check digit. The print is
  unclear between 5 and 6. fresh-009 (below) is the same seller, Auchan Retail Portugal, and
  is labelled 502007920, which also fails. On both photos Haiku read 502607920, which passes,
  so the label is wrong. It is kept as annotated.

### Fresh real photos (real_photo_fresh, 20 more, held out)

These are 20 more photos from the same source. None of them is in real_photo. One more rule
was added before they were run: with `country = PT`, an empty seller tax ID, client tax ID or
VAT is flagged. PT invoices print the seller NIF and the VAT by law. A purchase without the
buyer NIF is not deductible, so a person should look at it whether the NIF is printed or not.
This rule targets the two real escapes found on real_photo. The split was run once, on
2026-12-07, with prompt v2 and the rules frozen
([Haiku](reports/eval-real_photo_fresh-occ_claude-haiku-5-5-v2.md),
[GLM](reports/eval-real_photo_fresh-hada_zai-org_glm-5.3-flash-v2.md)).

| | Haiku | GLM |
|---|---|---|
| failed runs | 0 | 10 of 20 (4 used all 16,000 output tokens; 6 got HTTP 503 from the provider) |
| field accuracy, against the labels as given | 86.7% | 42.5% (failed runs count as wrong) |
| straight-through, policy `all` / `critical` | 20% / 25% | 10% / 10% |
| wrong invoices auto-approved, `all` / `critical` | 1 of 4 / 2 of 5 | 1 of 2 / 1 of 2 |
| … of which a real misreading | **0 / 0** | **0 / 0** |
| tokens in / out per invoice | 4151 / 831 | not comparable (see below) |
| latency p50 / max | 6.8 s / 11.7 s | 45.3 s / 77.3 s |

Every auto-approved "wrong" invoice was checked against the photo, and every one is a label
error:
- **fresh-016:** "500223840" is printed twice. The model read it; the label says 500223810,
  which fails the check digit.
- **fresh-008:** there are two VAT rates, 0,43 + 0,02 = 0,45. The model gave the total; the
  label took one line.
- **fresh-006 (GLM):** VAT is 1,84 at 23%. The label took the 0% row, 0,00.

What this shows, and what it does not:
- No real misreading went straight through on 20 unseen photos. That is a small sample: on
  real_photo the escapes were 1 to 2 in 20.
- The empty-field rule caught nothing new here. The one invoice where it fired on a wrong
  read, fresh-004, was already held because a required field was missing. It cost one correct
  invoice, fresh-017, a receipt with no buyer NIF printed. Re-scored on real_photo, it removes
  both known empty-value escapes, but that split is where the rule came from. Its benefit is
  not yet shown on held-out data.
- Straight-through on real receipts is held down by a different rule. Retail receipts list
  line prices with VAT included, so the line items add up to the gross total, not the net.
  This held 4 of Haiku's 10 correct invoices and nothing else held them. The rule was fixed
  after this run (see the next section). Re-scored from the cached replies, Haiku's
  straight-through here goes to 45% under both policies with the same single escape
  (fresh-016, the label error). That number is post-hoc: this split showed the problem.
- GLM could not be measured. ViLao returned HTTP 503 "failed to resolve provider" for this
  model on every retry, and the cache of the 4 token-limit failures was overwritten by 503s,
  so its token counts are incomplete. Haiku remains the model to quote.

### Third set (real_photo_3, 20 more, held out)

The line rule was changed first:
- A line whose quantity × unit price matches the line gross is accepted, because retail
  prices include VAT.
- A line that prints one amount (net = gross) is not checked on its own. Instead, those
  amounts must add up to the gross total. On an invoice with net lines, a wrong total net is
  still caught.

Then 20 more unseen photos were run once with Haiku, on 2026-12-07
([report](reports/eval-real_photo_3-occ_claude-haiku-5-5-v2.md); the report file now holds
the post-hoc re-score below). GLM was not run.

| Haiku, 20 docs | as run | post-hoc, 3-decimal + NIB fixes |
|---|---|---|
| field accuracy, against the labels as given | 88.3% | 88.3% |
| invoices fully correct | 12 of 20 | 12 of 20 |
| straight-through, policy `all` / `critical` | **5% / 10%** | 25% / 40% |
| wrong invoices caught | 8 of 8 | 7 of 8 |
| tokens in / out per invoice | 4151 / 711 | |
| latency p50 / max | 7.3 s / 12.0 s | |

**Straight-through collapsed** on this set, from 20–45% to 5–10%. Under `critical`, 10 of the
12 correct invoices were held. The main reasons, from the per-document flags:
- **Unit prices with 3 decimals.** "1.424 EUR / L" or "2.400" was parsed as 1424 or 2400, a
  thousands separator, so qty × price failed on correct fuel and weighed-goods receipts. This
  is a parser bug, not a model error. It was the only flag on 2 correct invoices (photo3-008,
  011) and on one wrong one (photo3-004, below).
- **The empty-field rule:** 2 correct receipts with no buyer NIF printed (photo3-002, 014).
- **IBAN checksum fails:** 3 correct invoices (photo3-005, 006, 016). They print a
  Portuguese NIB, the 21-digit domestic account number, not an IBAN, so an IBAN checksum
  can never pass. A NIB is the IBAN without "PT50" and shares its mod-97 check. With the
  prefix added, all three readings pass, so the model read them correctly. After the run,
  `country = PT` was set to check a 21-digit NIB this way (post-hoc).
- **Real disagreements on line items:** 2 more invoices. On photo3-015 the model added VAT on
  top of prices that already included it.

**The empty-field rule earned its place here.** It was the only flag on 3 wrong invoices:
- photo3-010: the buyer NIF was missed;
- photo3-018 and 020: the buyer NIF was put in the seller field, so the buyer field was empty.

Without the rule, all 3 would have been auto-approved. It also held 2 correct invoices.

**The 3-decimal fix, and what it exposed.** After the run, the parser was changed so that a
number like "1.424", with one separator before exactly 3 digits, is tried both ways in the
line check. This is tuned on this split, so the right column is not a held-out number. With
the NIB fix it lets 5 correct invoices through. Both were bugs in the checks, not model errors. It also releases photo3-004, a Galp fuel receipt, which the
bug had been holding by luck:
- The total is printed as 44.43 and the model read 44.43. The label says 44.13, so the label
  is wrong.
- The invoice number is a real model error. The model took "11272", the station code next to
  the shop name, instead of the long "Doc. Nº" string. Nothing can check an invoice number,
  and the model gave it medium confidence.

So the as-run "8 of 8 caught" was partly luck, the same pattern as the date flag on
real_photo. An unchecked field read with medium confidence is where escapes come from. A
format rule for this country's document numbers, which have a series and a sequence, is the
obvious next rule. It too would need a fresh set to test on.

### What tuning on dev showed (dev only, not the result)

claude-haiku-5-5, 30 invoices each. "Critical" fields are amounts, quantities, VAT, invoice
number, date, tax IDs and IBAN; free text is names, addresses, descriptions.

| | dev v1 | dev_hard v1 | dev_hard v2 |
|---|---|---|---|
| critical field accuracy | 100% | 99.9% | 99.8% |
| all fields | 100% | 98.4% | 98.3% |
| policy `all`: straight-through | 100% | 93.3% | 33.3% |
| policy `all`: wrong invoices caught | n/a | 16.7% | 76.9% |
| policy `critical`: straight-through | 100% | 96.7% | 93.3% |
| policy `critical`: critical error auto-approved | 0 | 0 | 0 |
| policy `critical`: invoices auto-approved with a text error | 0 | 11 | 11 |

- On bad photos every amount was still read correctly. The only critical errors were IBANs
  (1 with v1, 2 with v2), and the checksum caught every one. All other errors were in free text: look-alike characters (B/8, O/D, l/I) and the
  model "correcting" unfamiliar words into familiar ones ("Multitaco" -> "Multicolor").
- v1's self-reported confidence did not separate right from wrong (8 of 18 errors were
  "high"). v2 asks for low confidence on any ambiguous character: it catches far more text
  errors, at the cost of flagging many correct fields, which only the `all` policy pays for.
- v2 is the prompt used for the test run.
- Rule of thumb from both sets: amounts and IDs are safe to auto-approve when the
  arithmetic and checksums pass. Free text from a bad photo is not, so use `all` if
  descriptions or names must be exact.

## How it works

```
file / folder / .eml ──► intake ──► route ──► extract ──► validate ──► store
                         (dedupe     │          (LLM,      (rules)     (SQLite)
                          by hash)   │          JSON)                     │
                     text layer? ────┤                         no flags ──┼──► auto-approved ──► CSV / webhook
                     yes: send text  │                         flags ─────┴──► review queue ──► approved ──► CSV / webhook
                     no: send image ─┘
```

1. **Intake** ([intake.py](invoice_extract/intake.py)): files, folders, or `.eml` emails
   (attachments are pulled out). The same file twice is skipped by content hash.
2. **Route** ([documents.py](invoice_extract/documents.py)): a digital PDF's text layer is
   sent as text (cheaper, exact). Scans, photos and image-only PDFs go to a vision model.
3. **Extract** ([extract.py](invoice_extract/extract.py)): one call returns every header
   field, every line item and the totals, each value copied verbatim with a confidence.
   Malformed JSON gets one repair retry; any failure is recorded, never silently dropped.
4. **Validate** ([validate.py](invoice_extract/validate.py)): an invoice's arithmetic is
   redundant, so a misread digit usually breaks an equation:
   - qty x unit price = line net; line net + VAT = line gross
   - line items add up to the total net; net + VAT = gross
   - required fields present, date parses, IBAN checksum (ISO 13616)
   - with a client country set (`INVOICE_COUNTRY=PT` in `.env`; the eval takes it from each
     label): that country's date order and tax-ID check digit
     (Portugal's NIF so far), the fields every document there carries (an empty
     seller NIF, buyer NIF or VAT is flagged), and the domestic account format (a PT NIB
     is checked as an IBAN)
   - same seller + invoice number already seen: possible duplicate
   - low model confidence, **unless the field already passed an independent check**: a
     doubtful digit in an equation that balances, or a doubtful IBAN whose checksum holds,
     is not flagged. The arithmetic is better evidence than the model's own opinion.
   Each failed rule flags the exact fields involved. `REVIEW_POLICY` decides what holds a
   document for a person: `all` (any flag) or `critical` (every failed rule, but model
   doubt only on amounts, IDs, dates and IBAN; doubtful names and descriptions are
   highlighted for whoever opens the document, not held).
5. **Review** ([app.py](invoice_extract/app.py)): page image on the left, fields on the
   right, flagged fields highlighted with the reason. The reviewer fixes, adds or deletes
   line items and approves. The rules run again on the corrected values.
6. **Export** ([export.py](invoice_extract/export.py)): CSV (one row per line item) and an
   optional webhook, with normalised values (ISO dates, plain decimals).

The model client ([providers.py](invoice_extract/providers.py)) speaks both the Anthropic
Messages API and the OpenAI Chat Completions API over plain HTTP, so comparing models is a
change to `.env`.

## Evaluation data

- Source: [katanaml-org/invoices-donut-data-v1](https://huggingface.co/datasets/katanaml-org/invoices-donut-data-v1)
  (MIT). 76 labelled invoices; 2 have malformed labels and are dropped.
- 50 are used: **dev 30** (prompt and rules are tuned only here) and **test 20**
  (run once at the end). Fixed seed, see [scripts/prepare_dataset.py](scripts/prepare_dataset.py).
- The source images are clean renders. To stand in for phone photos and bad scans,
  **20 of 50 are synthetically degraded** (rotation, blur, low resolution, uneven lighting,
  noise, JPEG). Each label lists exactly what was applied, and results are reported
  separately for clean and degraded documents. 5 are wrapped as image-only PDFs.
- **dev_hard**: the same 30 dev invoices with the same labels, re-rendered from the clean
  original as bad phone photos (keystone, 3-7 deg rotation, ~0.3x resolution, heavy blur,
  strong shadow, noise, JPEG q=30). Still readable by a person with effort. Used for tuning
  only, like dev.
- **Label fixes**: the upstream labels were produced by OCR and contain errors. 22 of the
  50 documents needed at least one correction, each checked by eye against the image and
  listed in [scripts/label_fixes.json](scripts/label_fixes.json):
  - 3 labels failed their own arithmetic (missing or wrong line values, a total with a
    stray digit);
  - 11 IBANs failed the ISO 13616 checksum because the OCR confused O/0, S/5, I/1 or
    repeated digits; the printed IBANs are all valid;
  - 11 dev documents had text errors (a description cut short, "|" read as "I", a tax ID
    in the seller field), found where the model's reading disagreed with the label.
  A test asserts every label now passes every validation rule. Test-split labels were
  corrected only by the arithmetic and checksum checks, never by comparing against model
  output, so text errors may remain there; the report lists every disagreement.

- **real_photo**: 20 phone photos of a Portuguese company's purchase receipts and invoices,
  drawn with a fixed seed from the 781 photos that have an invoice number, date and total in
  Cruz & Castelli, *Dataset of invoices and receipts including annotation of relevant
  fields*, Zenodo [10.5281/zenodo.6371710](https://doi.org/10.5281/zenodo.6371710),
  CC BY 4.0. Images resized to 2000 px on the long side. Built by
  [scripts/prepare_real_photos.py](scripts/prepare_real_photos.py). Seller name is not scored:
  the annotators wrote the brand and head-office address, not what the receipt prints.
  Cardholder names printed on card slips were blacked out after the runs: real-001,
  real-014, fresh-014, fresh-020, photo3-001, photo3-017 and photo3-018. The cached model replies were made from the original photos, and the name
  is in no scored field. On photo3-018 the model copied the cardholder name into the client
  field; that value in the cached reply was replaced with "[cardholder name removed]".
- **real_photo_fresh**: 20 more from the same pool with another seed. No photo in it is in
  real_photo. Held out: run once. The VAT-inclusive line fix came from it afterwards.
- **real_photo_3**: 20 more with seed 13, none in the other two. Run once with the line fix;
  the 3-decimal fix came from it afterwards.

### Metrics

- **field accuracy**: share of labelled values read correctly after normalisation
  ("$ 1 234,56" = "1234.56", date formats, whitespace and punctuation in names).
  Line items are compared row by row; a missing or extra row counts all its fields wrong.
- **straight-through rate**: documents with no flag at all.
- **wrong documents caught**: of the documents with at least one wrong value, the share
  sent to review. **Escaped errors** are the rest: wrong and auto-approved. This is the
  number that costs money.
- **flag precision / recall** at field level.

## Run it

```bash
pip install -r requirements.txt
cp .env.example .env                 # set LLM_PROVIDER, LLM_BASE_URL, LLM_API_KEY, LLM_MODEL
python -m invoice_extract ping       # checks the API settings with one tiny call

# evaluation (labelled data and splits are committed; prepare_dataset.py rebuilds them)
python -m invoice_extract eval --split dev
python -m invoice_extract eval --split test   # once, at the end
python -m invoice_extract eval --split real_photo
python -m invoice_extract eval --split real_photo_fresh   # once
python -m invoice_extract eval --split real_photo_3       # once
# prepare_real_photos.py --ann-dir <unzipped 2_Annotations_Json from the Zenodo record> rebuilds
# real_photo; add --split real_photo_fresh --prefix fresh --seed 11 for the fresh set,
# --split real_photo_3 --prefix photo3 --seed 13 for the third

# the pipeline
python -m invoice_extract process path/to/folder-or-file.eml
python -m invoice_extract serve      # review queue at http://127.0.0.1:8000
python -m invoice_extract export approved.csv

pytest                               # deterministic parts: parsing, rules, scoring, intake, UI
```

## Limits

- One invoice layout family. Real supplier invoices vary far more; on a new client's
  documents the first step would be labelling 30-50 of theirs and running the same eval.
- The test-split degradation is synthetic. Real photos come as three splits of 20, each run
  once and then used to fix the rules. Every held-out number is from one of these 20-photo
  sets, which is small, and all of them come from one company's purchases in Portugal.
  Straight-through varied from 5% to 25% across them as run.
- Invoice numbers, names and descriptions have no independent check. A confident misread
  there goes through: photo3-004.
- None of the evaluation documents has a text layer, so the text-layer route is covered by
  unit tests only.
- Single currency per invoice, single VAT rate per line, up to 4 pages.
- No authentication on the review UI; it is meant to run locally or behind a gateway.
