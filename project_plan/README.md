# Atmosphere grounding — primary project plan

This P1–P12 structure is the main project guide. Updated December 30, 2026. **P4 is active; it is not yet validated for a full batch.** Current phase pages govern status. Dated experiment reports retain their original claims and do not override current decisions.

| Phase | Work | Status |
|---|---|---|
| [P1](P1_sources/README.md) | Usable data sources | Bounded pilot authorized; source yield and permitted scale still need evidence. |
| [P2](P2_locations/README.md) | Location association and geographic split | Candidate geography only; location coherence and leakage-safe split remain open. |
| [P3](P3_targets/README.md) | Place Pulse target preparation | 100-image component pilot: 86 complete, 14 partial. Matched, split-aware target release remains open. |
| [P4](P4_reviews/README.md) | Review processing | Active: owner ABC v1 and local pipeline checks are implemented. Live ABC baseline and independent evaluation remain open. |
| [P5](P5_visuals/README.md) | CLIP and attributes | Design documented; measured descriptor bank and frozen visual cache remain open. |
| [P6](P6_dataset/README.md) | Matched pilot release | Not frozen; depends on P2–P5. |
| [P7](P7_model/README.md) | First model | No trained multimodal pilot model yet. |
| [P8](P8_ablation/README.md) | Contribution tests | Not run; depends on P7. |
| [P9](P9_scale/README.md) | Evidence-led scale-up | Conditional on measured pilot bottlenecks. |
| [P10](P10_image_only/README.md) | Image-only transfer | Optional future branch; current inference uses images and reviews. |
| [P11](P11_category_extension/README.md) | Category expansion simulation | Optional future branch using existing references. |
| [P12](P12_new_outputs/README.md) | New emotion outputs | Research branch; no validated new targets claimed. |

[Detailed roadmap](ROADMAP.md) · [Execution register](EXECUTION_REGISTER.md) · [Decisions](DECISIONS.md) · [Data/codebook contract](DATA_AND_CODEBOOK.md) · [Experiment protocol](EXPERIMENT_PROTOCOL.md) · [Long-term extensions](LONG_TERM_EXTENSIONS.md) · [Reusable references](../references/README.md) · [Archive](../archive/README.md) · [Migration record](REORGANIZATION_2026-12-30.json).

P0 is the shared research contract in the roadmap. Technical codebooks, prompts, configurations and executable tools retain stable paths; phase pages link to them.
