# Linked-review contract engineering — December 21, 2026

[Primary plan](../../../project_plan/ROADMAP.md) · [Owner authorization](../../../project_plan/DECISIONS.md) · [Codebook v0.1](../../../archive/superseded/P4/REVIEW_CODEBOOK_V0_1.md) · [Previous source/setting audit](../../../project_plan/P1_sources/evidence/review_source_feasibility_2026-12-21/README.md)

**Receipt state: engineering-only.** Owner authorization to proceed is recorded separately from third-party permission. No new review collection, extraction-model call, embedding computation, paid GPU or training occurred. This packet implements the first linked-review contract rather than restarting earlier model-capacity/probability trials.

## Completed work

| Deliverable | Actual result |
|---|---|
| Operational codebook and extraction prompt | Version `linked-reviews-0.1.0`, with referents, evidence, experience/atmosphere/emotion, conditions and descriptor tags |
| Machine schema and validator | Exact quotes → computed offsets; identity/hash, span, reference, allowed-field and abstention checks |
| Candidate serializer | Original passage and linked-statement text routes share passage selection; source descriptor membership remains explicit |
| Request preparation | 60 authentic reviews / 2 candidate anchors; 13–290 characters/review; schema/prompt/request hashes retained |
| Real-source structural illustrations | 4 assistant-authored response fixtures using existing inspected reviews; no expected semantic truth |
| Mechanical checks | 20 passed, 0 failed; no extraction accuracy or eligibility rate measured |

The original reviews and generated illustrative responses stay in local scratch. Published receipts contain hashes and check outcomes; offset recipes refer back to authentic source records without republishing their text. The local request file has no star scores, PP targets or reviewer attributes. Candidate anchor IDs are provenance, not final constructed locations or inserted embedding features. All 60 have unresolved relative-date metadata; these are not converted into timestamps.

## What the tests establish

Four structural illustrations exercise description versus atmosphere, a weekend condition, a comparison with another park, and withholding an unresolved-setting statement. These are assistant-authored diagnostic records, not outputs of a tested extraction model, human labels or training targets.

Fourteen fault injections are rejected: invented/case-altered quotes, changed input hash, wrong review ID/response hash, dangling referent/relation, an insufficient relation-evidence span, duplicate claim ID, claim outside passage, unapproved descriptor, invented emotion-score field, inconsistent abstention and an ambiguous repeated quote. Two additional checks establish arbitrary local-ID renumbering invariance and prevent routing an other-place claim into source attribute membership. See [all twenty outcomes](contract_receipt.json).

Exact provenance does not prove the claims or links are semantically right. The known earlier false-attribution cases remain relevant. No result here measures model generalization, source-setting coherence, perceived emotion accuracy, descriptor extraction accuracy or predictive gain.

## Scope and limits

The two review representations remain the agreed proposal; no third compulsory emotion embedding or review-supervised emotion head is added. The schema allows emotional language beyond PP's six outputs as input, without making it an extra target. CLIP/attributes/location prediction are unchanged. Descriptor tags preserve mention membership and original stated conditions, not numerical image measurements.

Candidate scope/target selection is not a validated replacement for adopted full-review gate v0.4. The current batch has not run that gate. Statement text is prepared only when the extractor-supplied scope is environmental, a source-setting referent exists and none is unresolved; the same selected passages feed both candidate branches. Comparisons retain other-setting context without assigning it to the source place. This mechanical routing cannot verify final location membership. Admission flags remain false because these are unverified illustrative candidates, not a frozen training cohort.

Token lengths/context suitability are not yet measured; no encoder/runtime is selected by this engineering packet. Exact-overlap passage deduplication and local-ID normalization are implemented; merging overlapping passages and review-balanced embedding pooling are future steps. The schema's limits are engineering bounds, not optimized scientific quantities.

## Reproduce

With Python and jsonschema installed, from the repository root and using the local unredistributed sixty-review JSON from T14:

```bash
python tools/reviews/linked_review.py prepare --sample /path/to/selected_for_inspection.json --candidates project_plan/P2_locations/evidence/philadelphia_feasibility_2026-12-21/candidate_coverage.csv --output /tmp/linked_review_batch
python tools/reviews/check_linked_contract.py --sample /path/to/selected_for_inspection.json --output /tmp/linked_review_checks
```

The [request manifest](request_manifest.json) and [contract receipt](contract_receipt.json) pin source/sample, schema, prompt and recipe hashes. The source text is not bundled: a full replay needs the same locally accessible records. The [execution manifest](execution_manifest.json) records authority/scope and validator dependency version. Do not rerun live source probing as though this were a new permitted corpus collector.

## Next packet

Use one already investigated extraction model under a pinned runtime/tokenizer to run a small initial subset, retain raw outputs and validate/quarantine them before completing this sixty-review batch. Record the v0.4 full-review gate separately. Do not compare capacity broadly or treat structural pass rates as semantic accuracy. Resolve remaining location association, split/target and feature checks before any model-performance claim. This receipt does not mark P1–P7 complete.
