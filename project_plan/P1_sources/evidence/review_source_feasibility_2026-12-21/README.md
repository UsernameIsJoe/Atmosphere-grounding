# Review-source and setting feasibility — December 21, 2026

[Execution plan](../../../ROADMAP.md) · [Register](../../../EXECUTION_REGISTER.md) · [Previous Philadelphia geometry audit](../../../P2_locations/evidence/philadelphia_feasibility_2026-12-21/README.md)

**State: bounded public-source inspection and mechanical validation only. G1 source-use permission and G2 location correspondence remain unresolved; no reviews are admitted to training.** The user confirmed there is no existing permission or data-use agreement. The current multimodal model remains unchanged.

**Later owner instruction, December 21:** [the bounded research pilot is authorized to proceed](../../../DECISIONS.md). The blanket workflow hold in this earlier receipt is superseded for pilot continuation. Its source-access findings and lack of an independently verified external permission remain historical facts. [Resumed WP03 receipt](../../../../references/P4/linked_review_contract_2026-12-21/README.md).

## What was executed

1. Traced the archived collector and recounted its 214 reviews across 43 establishments. The code identifies Google Places API (New), with 42 establishments contributing five records and one contributing four. All 214 records retain a publish-time field; no new training rights follow from their possession.
2. Read the primary Philadelphia park study and inspected its linked research repository at commit `90efed4ea6b894c84869bba241b035b36bc9e9fb`. Its tree contains a published filtered-review CSV, park-topic table, notebook, census table and README, with no LICENSE file or explicit reuse grant in the README at that revision.
3. Read bounded HTTP byte ranges from the published review CSV, totaling **265,820 bytes** including the first schema prefix. Retained **30 unique authentic review records for Clark Park and 30 for 48th & Woodland Playground** in transient local scratch for diagnostic inspection. No complete review corpus, paid API request, LLM inference or embedding/model fitting was performed.
4. Verified all 60 content-derived record hashes, per-candidate caps and exact published `PUBLIC_NAME` links to the two PPR candidate names. All 60 selected records have relative-date labels, not exact publication timestamps. These checks do not validate semantic correctness, a Google establishment-ID join, or temporal compatibility.
5. Checked candidate names against the authors' separate park-topic table: nine of our fifteen candidates have exact name matches. A failed name match is not evidence of absent reviews; names, scope and historical inventories can differ. The inspected table has 284 rows, while the article discusses 285 parks; no reconciliation or exhaustiveness claim is made.

The primary study analyzed Google reviews and used anchored CorEx topics, then compared some topic measures with independent park characteristics. It used manual reading in topic development. This is a useful descriptive bridge precedent; it does not validate each review, produce our six PP emotion targets, or authorize our reuse. [Paper and methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC10400556/) · [Published research repository](https://github.com/mattswalter/Philadelphia_Park_Scores/tree/90efed4ea6b894c84869bba241b035b36bc9e9fb).

## Source access findings

| Source | Finding | Execution consequence |
|---|---|---|
| New Google Places review collection | Standard [Maps Platform terms](https://cloud.google.com/maps-platform/terms), section 3.2.3(c)(vii), restrict using Maps Content to improve ML/AI models, including training, testing, validation and fine-tuning. No applicable exception/permission is recorded. | Do not build a new review training corpus on presumed standard API permission. Establish the applicable agreement and explicit permitted use. |
| Existing 214 Google reviews | API collector provenance and counts checked; no special agreement located. | Preserve historical artifacts; prior experiments do not clear the new benchmark. |
| Published Philadelphia research CSV | Public availability and original-text fields verified; separate CSV/third-party rights remain unresolved. Article CC BY is not automatic clearance for every separate review record. | Useful for bounded source/setting inspection; no raw-text redistribution, emotion targets or training admission. Ask about the actual reuse basis. |
| Yelp Open Dataset reserve | Inspected 2023-07-07 and older 2021-02-16 official agreement PDFs. The later text limits academic use and contains entity, sharing/publication and other restrictions; the older broader wording is not a current authorization. Live download pages were inaccessible through the search service. | No agreement accepted or dataset acquired; Philadelphia coverage and relevant-review yield are not verified from an actual release. It is a reserve access inquiry, not an adopted substitute. |
| PP images and human judgments | Existing release provenance and local metadata/pixel inspection are documented. Comprehensive intended pixel/storage/redistribution rights are not settled by the release audit alone. | Retain feasibility evidence; source gate remains open for the combined training dataset. |

This is a project access assessment, not a legal opinion or a finding that every possible research use is prohibited. See the [source-use matrix](source_use_matrix.json) for source-specific status and the user's confirmation. [2023 Yelp terms](https://s3-media0.fl.yelpcdn.com/assets/srv0/engineering_pages/f64cb2d3efcc/assets/vendor/Dataset_User_Agreement.pdf) differ from [2021 terms](https://s3-media0.fl.yelpcdn.com/assets/srv0/engineering_pages/dc1cabe7cb95/assets/vendor/Dataset_User_Agreement.pdf); the actual current download agreement still needs verification.

## A second bottleneck: the API sample is capped and selected

The [official Places API reference](https://developers.google.com/maps/documentation/places/web-service/reference/rest/v1/places) documents **at most five reviews per place, sorted by relevance**. A listing's total review count does not measure how many reviews the collector can access. The [collector receipt](existing_collector_receipt.json) explains the original 214/43 sample.

Our agreed scope is up to thirty raw reviews **per constructed location**, not per Google establishment. The cap remains useful, but the 10–20 eligible-review aim is not achievable from one ordinary API place response. Even with permission, it would require multiple genuinely related establishments or another permitted acquisition route. Three establishments would supply at most fifteen returned records before deduplication/eligibility; six would supply at most thirty. Do not enlarge locations or admit unrelated interiors to meet these arithmetic maxima. Relevance sorting introduces selection bias, and repeated requests do not establish new independent reviews.

## Setting correspondence: concrete diagnostic cases

These are concise assistant interpretations of seven observed records, **not human annotation, extractor outputs, semantic gold, or measured eligibility labels**. Their source hashes are preserved in [diagnostic cases](diagnostic_cases.json); original review text is not republished.

| Case | Reported material, paraphrased | Consequence for processing |
|---|---|---|
| Clark: personal history | Childhood memories and returning with children | Keep stated perspective; infer no demographics/residency |
| Clark: event | A weekend market | Preserve time/activity; absence of stalls in an image is not contradiction |
| Clark: description and atmosphere | Maintenance, seating and peacefulness | Keep the supported relation; invent no calm target or visual count |
| Woodland: referent | An auto-repair address | Flag unresolved setting association |
| Woodland: nearby use | Retail/shopping | Resolve what location the statement describes |
| Woodland: multiple settings | Outdoor play/courts, indoor cooling and community activities | Separate targets while retaining experience context |
| Woodland: comparison | Nighttime use versus a named alternative park | Retain both referents; do not transfer the alternative's claims |

The [earlier geometry audit](../../../P2_locations/evidence/philadelphia_feasibility_2026-12-21/README.md) found Clark has 2/13 distinct coordinates at 250/500 m, with the nearest coordinate about 6 m from its footprint. Its closest inspected image includes a park-like edge, but the sampled views cannot establish market/interior coverage. Woodland has 0/8 coordinates at 250/500 m and none within 50 m of its footprint; its nearest coordinate is about 164 m from the footprint. No Woodland image was visually inspected in this follow-up. Its review-rich listing therefore does not rescue the missing setting-level visual evidence.

Complementary experiences remain valuable input. Do not discard reviews merely because atmosphere, sensory conditions or activities are not visible in sampled pixels. **Different setting/referent, complementary experience and contradictory reports are distinct cases.** A source listing supplies candidate association, not automatic passage membership. None of this requires individual review–image pairs.

## Processing implications, preserving the agreed architecture

- Retain original relevant wording and the linked-statement branch. The authors' cleaned text removes information useful to our task; it should not replace original sentences for embedding.
- Reuse the existing proposed subject/target, evidence spans, experience, atmosphere/personal emotion, qualifiers and relation fields. No new three-embedding scheme or review emotion head is introduced.
- Retain source anchor separately from the discussed referent. Split statements when a review changes setting, preserving context and comparisons. Do not silently move an entire review to another location because it mentions one alternative park.
- Keep temporal labels explicitly relative/unresolved. Do not turn a relative label into an invented timestamp or use the visible image copyright year as capture date. The existing Cambridge corpus's publish-time field and this separate published table's relative labels are different source contracts.
- Eligibility/scope, source permission, setting membership and visual correspondence need separate state fields. An unpictured experience can be valid context; an unresolved referent remains unresolved. Review emotion is input content, not PP-equivalent ground truth.
- Original/linked branch scope policies must agree, so scope handling does not manufacture a favorable ablation. Preserve contextual raw features and missingness for later tests.

These are operational consequences of existing definitions, not a redesigned model or newly validated feature extractor. Do not use PP emotion agreement to decide review membership.

## Mechanical checks and evidence limits

[Inventory](review_inspection_inventory.csv) contains hashes, candidate IDs, date-kind and length metadata, with `admitted_to_training=False` throughout. [Receipt](mechanical_receipt.json) records sixty distinct source hashes, two exact published-name candidate associations and sixty relative-only dates. [Fault-injection checks](validator_checks.json) rejected altered text hashes, unknown candidate names and over-cap samples before creating an inventory. These are mechanical diagnostic transformations, not new natural reviews or semantic references.

Text-identical duplicates were collapsed within a published place using SHA-256(name + NUL + text); that is conservative deduplication, not proof of distinct authors or independent experiences.

Selection was purposive within retrieved byte windows, not random or exhaustive. An exploratory alphabetical byte search failed because the file's park ordering is nonmonotonic (Pennypack occurs before a later FDR block). The Clark window was found, but Rittenhouse/Schuylkill search failures have **no absence/yield interpretation**. We stopped that search, retained its probes in the [access manifest](bounded_access_manifest.json), and do not promote the failed method to a production collector. Window recovery admitted complete sixteen-field numeric/schema-shaped records and discarded incomplete boundaries; it is not a full release parser or semantic-validation method.

No proportion of eligible reviews, extraction accuracy, emotion accuracy, review-to-scene accuracy, city superiority or robust predictor performance is established. No reviewer attributes, star scores or the authors' topics were adopted as training targets.

## Next permitted packet

**G1 remains blocked for new corpus acquisition/model fitting.** First establish an explicit permitted review/image source path. A [prepared inquiry](PERMISSION_INQUIRY_DRAFT.md) is ready for review; no message was sent. Author permission is relevant only to rights they actually control and cannot automatically waive platform/third-party restrictions. Do not silently switch to Yelp, scrape another provider, or assume a third-party mirror clears the original rights.

Meanwhile, source-independent codebook/schema and input-pipeline work can continue, using the existing documented diagnostic examples without claiming a training corpus or semantic benchmark. The next modeling prerequisite is a permitted sample with defensible setting membership and recorded temporal uncertainty, followed by the planned PP split/target work. The pilot city and grouping are still provisional.

## Reproduce the mechanical receipt

The [audit tool](../../../../tools/reviews/audit_inspection_sample.py) accepts the local, unredistributed bounded-inspection JSON and the previously published candidate CSV:

```bash
python tools/reviews/audit_inspection_sample.py --sample /path/to/selected_for_inspection.json --candidates project_plan/P2_locations/evidence/philadelphia_feasibility_2026-12-21/candidate_coverage.csv --output /tmp/review_inspection
```

The local sample's SHA-256 is recorded in the receipt. The tool intentionally emits no raw text, labels, embeddings or trainable input. Full sample re-execution requires independently authorized access to the source records; published hashes do not supply that access. The access manifest preserves the inspected commit and byte-window hashes. No paid compute, GPU, new API review collection or LLM extraction was used.
