# P10 — Image-only transfer

[Main plan](../README.md) · [Decisions](../DECISIONS.md)

**Current status (December 30, 2026):** Optional future branch; current inference uses images and reviews.

## Current documents and evidence

- [Long-term extensions](../LONG_TERM_EXTENSIONS.md)

## Phase contract

### image-only transfer

**Dependencies:** usable multimodal teacher and matched data; see [extension protocol](../LONG_TERM_EXTENSIONS.md).

**Tasks:** freeze/version the teacher; generate geographically out-of-fold teacher guidance for student training locations; train a location image-only student with direct PP supervision plus optional teacher loss. Compare with the same student trained without guidance and with simple missing-review robustness training where justified.

**Checkpoint G10:** improvement or a prespecified acceptable non-inferiority result on untouched PP references, with no inference review dependency. Teacher imitation alone does not pass. Measure transfer per dimension, coverage and geography; record irreducible review-only context.

**Milestone MS10:** validated scope of image-only transfer, or evidence that current reviews do not improve the student. The multimodal model remains useful even if transfer fails.

