# Preparing the foundation for two long-term ambitions

Established December 19, 2026. [Roadmap P10–P12](ROADMAP.md) · [Evaluation protocol](EXPERIMENT_PROTOCOL.md) · [Current architecture](../docs/topics/MODEL_ARCHITECTURE.md)

**The initial training model remains images-plus-reviews.** These are later plug-in investigations, not a replacement of candidate 1/2 or extra mandatory losses now. Existing PP references remain available; no new human annotation/validation campaign is assumed.

## Preparation during foundation work

| Prepare now | Later use | Completion evidence |
|---|---|---|
| Separately saved visual, review, fusion and six-output modules | Reuse visual components or a multimodal teacher | Checkpoint inventory and loadable module interfaces |
| Exposed features immediately before the six-output layer | Attach future outputs without rebuilding every component | Feature extraction interface, shape/version contract |
| Original unprojected encodings, raw permitted sources and source-linked records | Recover information compressed away by six-target fitting | Cache/source manifests; retention documented |
| Untouched base encoder checkpoints and target-dimension switches | Genuine withheld-category training runs | Initialization provenance and exclusion tests |
| Fixed source IDs, geographic partitions and reusable fold generator | Out-of-fold teachers and matched comparisons | Split hashes and leakage checks |
| Saved training-only scalers and per-dimension masks | Compatible transfer and missing weak targets | Reproducible transforms, no unknown-to-zero conversion |

An internal feature trained for six targets may discard information needed for a seventh; access to it is useful, not a guarantee. Preserve the pretrained representations as well. Do not force Qwen text and CLIP image encodings into a presumed shared metric space without learning/validating a mapping.

Proposed interface contracts: `encode_visual(location_inputs)`, `encode_reviews(review_inputs)`, `fuse(visual, review)`, `predict_six(features)`, and an optional later `score_emotion(features, description)` or additional-output module. These names describe intended interfaces, not implemented functions. Keep observation-level identity/provenance accessible without putting raw location identifiers into prediction features.

## Branch A — image-only location student

### Entry conditions

A working multimodal teacher, a matched cohort, baseline image-only predictor, clean geographic evaluation partitions and a reproducible target protocol. Teacher superiority on development PP is useful evidence for attempting transfer; if absent, first investigate whether it has any helpful guidance. Do not assume teacher gain can all be recovered visually.

### Procedure

1. Freeze the teacher training/configuration protocol. Build out-of-fold predictions for student training locations: each teacher excludes that location's leakage/geographic fold from supervised fitting and tuning. Outer evaluation regions stay excluded from all teachers used for student training.
2. Begin the student with the same visual encoder/attribute inputs and capacity as the direct-supervision baseline. It predicts a location vector from visual representatives, not individual-image predictions averaged afterward.
3. Train with direct PP regression on observed training entries. Compare adding teacher-output imitation; optionally compare intermediate-feature guidance separately. Teacher outputs are model estimates, never new human truth.
4. Select guidance strength on development folds, including zero guidance. Do not use uncalibrated LLM probability weights. Respect scale/masks, and distinguish teacher uncertainty from verified reliability.
5. Evaluate the student with images only against untouched PP references. Report per-dimension effects versus direct supervision and the remaining teacher/student gap. An optional review-dropout model is a baseline, not a required redesign of today's foundation.

Teacher guidance can later use additional permitted unlabeled locations, but all source overlap rules still apply. This does not create additional independently human-labeled evaluation data.

### Exit and limits

Pass G10 only for a prespecified improvement or acceptable non-inferiority against independent human PP references. Imitation accuracy alone is insufficient. Report performance where review conditions are visibly supported versus plausibly review-only where such operational diagnostics exist, without treating those automatic assignments as gold.

A student may learn visual correlates of reported experience. It cannot reliably identify arbitrary personal history or unobserved events from identical visual inputs. If transfer fails, the multimodal model and the failure analysis remain research results. Do not remove reviews from the teacher's deployment merely because a student was trained.

## Branch B — human-grounded category extension

### B1: withheld-category simulation with known references

This is the strongest proposed no-new-annotation test of whether existing human grounding helps expansion.

1. Select one PP dimension to withhold and freeze the protocol. Remove its human supervision from all training losses, teacher fitting, feature selection, calibration, target-dependent grouping and prompt tuning. Natural occurrences of the emotion word in source reviews are allowed weak information and must be disclosed.
2. Start from the untouched pretrained checkpoints; train the foundation on the other five dimensions. The existing six-supervised model cannot be relabeled as an unseen-category foundation.
3. Specify one additional learning route: review-derived weak targets with explicit provenance/missingness, or an emotion-description scoring route trained with justified weak associations. A language input alone supplies no guarantee that the score is meaningful.
4. Compare identical pretrained starting points and weak data: five-dimension-grounded extension, extension without PP-specific grounding, and a weak-review baseline. Include unadapted language/CLIP semantic scoring where compatible. Match model size and tuning resources.
5. Use development PP references for the withheld dimension only in a declared selection partition; keep final evaluation judgments untouched. If the aim is strict zero-label method selection, select all settings without that dimension's labels and use them only for evaluation. Clearly distinguish these protocols.
6. Evaluate held-out-category ranking/order, retention of the original five and geographic transfer. Repeat withheld dimensions or report that a single dimension is a case study. Never choose only the successful withheld category after inspecting all results.

This can establish transfer into an annotation-withheld category using existing human references. It does not validate a genuinely new category or make the five trained perceptions universal emotion bases.

### B2: genuinely new categories

Select candidates from actual eligible review evidence, not merely a larger desired vocabulary. Earlier calm/inviting work provides development experience, not an independently validated new-output benchmark. For each candidate record definition, target type (atmosphere versus personal feeling), explicit phrase coverage, context dependence, visual plausibility, overlap with existing dimensions, and independent source availability. Keep ambiguous categories exploratory.

Two later modules are plausible: a small additional regression/output layer using weak review-derived targets, or an emotion-description-conditioned scorer. Both require a specified learning signal. Keep the six PP objectives as anchors and measure retention. This stage proposes explicitly weak supervision; it does not relax the initial model's PP-only adopted ground-truth rule.

**Avoid input/target copying:** a review cannot serve simultaneously as model input and independent emotional reference for the same output. Within geographically held-out evaluation locations, partition independently authored reviews into input and reference sets; track duplicates, copied text and shared sources. Image-only evaluation uses reference reviews that never entered that location's model input or training guidance. If author independence cannot be verified, report source-level independence limits.

**Operational evaluation without new labels:** use a frozen, transparent detector of explicit reported phrases with negation/qualifier handling on reference reviews; use different wording rules from training where possible; report yield and extraction uncertainty. A separate LLM can be a sensitivity check but not truth. Evaluate ranking or prediction of expressed reports among observed reviewers; absent mention is unknown, not proof of absent feeling. Define exposure/denominator if predicting report rates. Report positive-unlabeled limitations rather than assigning all silence to negatives.

Other checks: independently specified prompt paraphrases, held-city transfer, input-source resampling, shuffle controls and linked-evidence disruption. These test robustness and predictive association. They cannot establish absolute emotional intensity, general population emotion or causal design effects. Existing external human-labeled references can supplement evidence only if definitions/domains and permitted use genuinely match; none is presumed available by this plan.

If no reference independent of training signals is feasible, the result remains an exploratory semantic/weak-label model. Do not claim validated emotion expansion based only on its labeling model agreeing with it. A negative result at B1 should trigger reconsideration before expensive B2 scaling.

## Combining ambitions

Only after separate evidence is available, consider distilling an expanded multimodal teacher into an expanded image-only student. Preserve separate evaluation of original-six PP performance, new-category report prediction and modality transfer. A pipeline cannot acquire stronger validity merely by chaining weak stages.

## Research precedents and applicability

- [Lopez-Paz et al., generalized distillation, ICLR 2016](https://arxiv.org/abs/1511.03643): additional training information can guide a student without that information at inference; benefit is conditional, not guaranteed.
- [Aytar et al., SoundNet, NeurIPS 2016](https://arxiv.org/abs/1610.09001): transfers visual supervision to sound using synchronized unlabeled video; strong association differs from our geographic collections. No newly annotated pretraining collection does not mean no inherited labeled models or benchmark labels.
- [Zhang et al., EmotionCLIP, CVPR 2023](https://wang.ist.psu.edu/project/imsearch/Aesthetics/Emotion/CVPR23/): learns from naturally occurring video/dialogue and pretrained sentiment guidance. Downstream labeled evaluation and human-expression domain prevent claiming a directly annotation-free urban validation recipe.
- [Chu and Zhou, domain-adapted urban CLIP, 2026](https://www.mdpi.com/2075-5309/16/5/980): generated descriptions and emotion prompts support semantic scoring beyond PP categories. The study included manual checking and explicitly distinguishes structural coherence from direct perceptual accuracy. It is a mechanism precedent, not a complete fit to our no-new-validation constraint.
- [Current fusion references](../docs/topics/MODEL_ARCHITECTURE.md#research-basis-and-limits) support component choices; [review processing references](../docs/topics/REVIEW_PROCESSING.md#research-basis) support structured interpretation. No cited work validates the complete combination.
