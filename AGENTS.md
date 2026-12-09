# Working on Atmosphere Grounding

Before proposing research changes, read `README.md`, `docs/README.md`, `docs/topics/README.md`, `docs/STATUS.md`,
`docs/topics/METHOD.md`, `docs/topics/MODEL_ARCHITECTURE.md`, `docs/topics/SHARED_DIMENSIONS.md`,
`docs/experiments/README.md` and the specific archived reports linked by the experiment
index. Read `evidence/placepulse/README.md` and `evidence/placepulse/DENSITY.md` before processing
Place Pulse. Do not replace existing project findings with a generic literature
survey or propose already completed experiments as new work.

Also read `docs/topics/REVIEW_VALIDATION_AND_EMOTION_EXPANSION.md` before discussing review supervision or additional emotions. It records the larger ambition: human-annotated foundation, review-supported extension, and independent validation beyond the original labeled categories. Keep that ambition distinct from an adopted training protocol. Do not reduce the contribution to category count or present the proposed research sequence as a finalized schedule.

Current discussion decisions (December 7, 2026), with the December 8 discussion clarification above:

- Location is the weak image/review association unit. No manufactured individual
  image–review pairs. Final inference predicts a location emotion vector from
  representative location visual information, aggregated before prediction.
- CLIP is now favored as a complementary training channel. Explicit attribute
  vectors provide the descriptive bridge to text evidence, not a restriction on
  all visual information the predictor may use. The combined proposal retains representative CLIP vectors at inference. Fusion
  and encoder training remain open choices rather than tested results.
- The attribute proposal retains the entity inventory, then derives properties,
  amounts, relationships (including clustering/distribution) and overall spatial
  structure from regions/sets; optional depth and appearance are distinct inputs.
  Do not present this agreed structure as a new proposal.
- Preserve evidence membership, stated conditions, associated emotion claims,
  review membership and missingness. Evidence, relevance, eligibility, emotion
  and visual correspondence are different quantities. E/T is historical.
- Place Pulse human-derived ratings are the only adopted emotion ground-truth
  source. Review-derived emotion vectors are supporting observations; using them
  as training targets needs a separately proposed and accepted method.
- LLM capacity/context, directional extraction, probability repeatability,
  mapping/order, cache behavior, Gemma logits/softening, five decision candidates
  and embedding representativeness have already been investigated. Read T01–T10
  and the actual reports before making recommendations. Do not call the native
  readouts self-reported confidence or assume softened scores are calibrated.
- Keep all five documented decision-model candidates; no final ranking or
  probability-weight rule was adopted. Do not restart that paused side study.
- Original archived files and promoted audit implementations are preserved
  byte-for-byte. Add new processing tools instead of editing those copies.
- Processing a Place Pulse score sample is not an end-to-end multimodal pilot,
  a trained predictor or a cleaned independent evaluation benchmark. Report the
  actual scope and provenance, including missing observations and uncertainty.

The user's current instructions take precedence over older documents. When
documents conflict, identify their dates and reconcile the current editable
documentation without changing historical experiment artifacts.
