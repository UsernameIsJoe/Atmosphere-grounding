# Processing reviews as model inputs

Updated December 19, 2026 (America/New_York).

Execution: [staged project plan](<../../12-19 execution plan/README.md>), [data/codebook specification](<../../12-19 execution plan/DATA_AND_CODEBOOK.md>), [experiment protocol](<../../12-19 execution plan/EXPERIMENT_PROTOCOL.md>) and [long-term plug-in preparation](<../../12-19 execution plan/LONG_TERM_EXTENSIONS.md>). No new human annotation/validation campaign is planned; existing PP references remain usable.

[Today's development](../milestones/2026-12-19.md) · [Architecture](MODEL_ARCHITECTURE.md) · [Attributes/evidence](SHARED_DIMENSIONS.md) · [Existing experiments](../experiments/README.md)

**Status: proposed processing design, not a new extraction run or validated feature set.** Reviews now remain available to the final model. Their useful content need not first become ground-truth emotion scores.

## December 21 implemented contract

[Codebook v0.1](REVIEW_CODEBOOK_V0_1.md), machine schema, source validator and candidate serializer are implemented under the [recorded owner instruction](<../../12-19 execution plan/DECISIONS.md>). [Executed receipt](../../evidence/placepulse/linked_review_contract_2026-12-21/README.md): sixty prepared requests and twenty mechanical checks passed; no extraction-model or embedding run. Original and linked text routes remain candidate representations, not validated features. Prior source-hold wording below predates this authorization.

## December 21 execution note

The [bounded source/setting audit](../../evidence/placepulse/review_source_feasibility_2026-12-21/README.md) provides authentic diagnostic cases, not new gold labels. Keep source establishment separate from discussed referent, preserve comparison targets and temporal/indoor–outdoor conditions, and distinguish complementary experience from unresolved setting membership. The two proposed text representations are unchanged. Source permission remains unresolved; inspected records are not admitted to training.

## Information to preserve

| Information | Examples of content | Intended contribution |
|---|---|---|
| Environmental descriptions | Entities, maintenance, arrangement, vegetation, facilities | Correspondence with image attribute groups where supported |
| Sensory conditions | Noise, smell, heat, shade, comfort | Context that images may only partially reveal; not an automatic addition to the core visual catalogue |
| Activities and use | Playing, resting, gathering, walking, suitability for an activity | How an environment is used or assessed |
| Perceived atmosphere | Lively, peaceful, intimidating | Characterization of the setting |
| Personal emotion | Reported relaxation, anxiety, delight, loneliness | A person's stated emotional experience, distinct from describing the setting |
| Conditions and comparisons | Time, crowding, activity, explicit expectations or comparisons | Preserve qualifications and meaningful differences in interpretation |
| Relationships | What description or situation a perception/emotion refers to | Preserve supported associations and explicitly stated explanations |

Examples above are possible information types, not claims that each occurs in every review. Do not infer a reviewer's demographic background or cultural identity from their language. Preserve explicitly stated viewpoints and comparisons without presenting them as representative of all residents.

## Processing proposal

1. Retain the original review and source identity; remove duplicates and apply eligibility/scope handling. The existing gate is a pilot baseline, not proof that every passage in a kept review is appropriate.
2. Keep short relevant reviews intact; use coherent passages for longer reviews, retaining negation, contrasts and enough context to resolve the referent. The earlier clause segmentation is not a mandatory new-model input format.
3. Ask the LLM to identify supported statements and attach original spans/offsets, the entity or setting described, relevant activity/person where stated, conditions, atmosphere or personal emotion, and the kind of link actually supported. Unstated information stays unspecified.
4. Encode the original relevant text and a consistent serialization of linked statements separately. These are the two proposed review representations. The exact encoder, serialization and vector dimensions remain to be validated.

Use extractive evidence wherever possible. Any normalization or paraphrase in a statement remains an LLM interpretation and must be traceable to original wording. Do not replace the source with an unconstrained generated summary or insert a generic emotion explanation.

Keep a description and its appraisal/conditions together when encoding a linked statement. Do not make independent bags of evidence words and emotion words. Descriptor membership is also retained explicitly when needed for attribute-conditioned routing. Neither a serialized relationship nor its embedding guarantees that the downstream model will use it.

## Actual example: source review 68

Source: [saved authentic reviews](../../archive/pre_milestone_2026-11-30/research_audit/embedding_representativeness_2026-11-24/selected_reviews.jsonl), `source_id=68`, review index 3. The following interpretation is a **manual illustration of the proposed processing**, not newly generated LLM output.

The review describes a maintained residential park, picnic suitability, basketball courts, children playing, liveliness and dog-waste bags. One exact passage is:

> There are 2 basketball courts and a bunch of children can be seen playing - super lively.

| Statement subject | Reported content, paraphrased | Relationship and boundary |
|---|---|---|
| Park appearance/condition | Cute; well maintained | Appraisal of appearance and maintenance, not proof of a personal emotional state |
| Park use | Suitable for picnics | Positive assessment of a particular activity; do not automatically translate to inviting |
| Recreational scene | Two basketball courts; children playing | Facilities and activity described together; children's exact count is unspecified |
| Park atmosphere | Very lively | Associated with the described scene; an explicit causal claim is not established |
| Entrance amenities | Dog-waste bags available | Reported facility; does not establish actual cleanliness |

An illustrative serialization of the atmosphere record is: `setting=park; scene=children playing; atmosphere=super lively; relation=associated in the same description; personal emotion=not stated`. For model encoding, preserve the supporting passage and avoid repeatedly injecting missing-field prose into every record. Schema missingness can remain metadata/masks instead. The final serialization is not selected.

## What reaches the MLP

| Proposed input | Numerical construction | Reason |
|---|---|---|
| Original-review embedding | Pretrained text encoder applied to original relevant wording | Retain context and information omitted by the annotation scheme |
| Linked-statement embedding | Text encoder applied to supported linked records | Make target–description–experience relationships more explicit |
| Descriptor membership, when needed | Defined tags/masks linking statements to descriptive groups | Route relevant statements to visual attribute features in candidate 2 |

The encoder produces numbers; an MLP does not directly read text or JSON. A trainable **projection** converts an input vector into a task-useful vector, often with fewer dimensions. For example, 4,096 to 128 dimensions was an illustration, not a chosen architecture. Projection parameters learn from Place Pulse prediction errors. Freezing the text encoder does not freeze these downstream layers.

There are not three compulsory original/experience/emotion embeddings. Emotional expressions are retained in the original and linked representations when present. They need not be restricted to the six output categories. Additional output categories still require their own supervision and independent validation.

## Fields that are not mandatory model inputs

- Exact element counts, a fixed six-emotion score vector and six emotion-observation flags are optional candidates, not prerequisites for using a review.
- Unknown content is not evidence of neutral emotion or environmental absence. Masks for genuinely missing input blocks or measurements remain useful.
- Source IDs, original quotes, offsets and review membership support auditing and split construction; they are not automatically predictor features.
- Native LLM probabilities and segment-to-review similarity are not adopted confidence or emotional-importance weights. Existing studies did not validate those interpretations.

The original and processed embeddings contain overlapping information. Retain the second branch only if it adds useful prediction or demonstrable bridge behavior beyond original-text encoding. Its interpretability alone does not establish a training benefit.

## Research basis

- [Aspect Sentiment Triplet Extraction, Xu et al., 2020](https://aclanthology.org/2020.emnlp-main.183/): precedent for connecting targets, opinions and sentiment. Restaurant/laptop results do not validate our atmosphere extractor; earlier project ABSA trials remain relevant limits.
- [SRL4E, Campagnano et al., 2022](https://aclanthology.org/2022.acl-long.314/): distinguishes emotional cues, experiencers, targets and stimuli rather than assigning only one overall emotion.
- [Oberländer et al., 2020](https://aclanthology.org/2020.peoples-1.12/): studies the information carried by emotion roles; benefits depend on corpus and role.
- [Singh et al., 2024](https://aclanthology.org/2024.naacl-short.51/): emotion-prediction success does not by itself demonstrate reliance on human-identified emotion triggers.
- [Qwen3 Embedding technical report, 2025](https://arxiv.org/abs/2506.05176): pretrained text representations and instruction-aware embeddings. Existing project representativeness tests are not validation of emotion fidelity or of the proposed two-embedding input.

These are component precedents. No paper here establishes the exact combined system as effective on our weakly associated locations.
