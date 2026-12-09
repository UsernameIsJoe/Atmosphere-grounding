# Current project guide

Updated December 8, 2026. [Repository](../README.md) · [Status](STATUS.md) · [Checklist](CHECKLIST.md)

## Reading order and authority

1. Read [status](STATUS.md) for what is agreed, implemented and unproven.
2. Read [current topics](topics/README.md): method, vectors/attributes, architecture, location grouping and data.
3. Before proposing experiments, read the [completed-experiment index](experiments/README.md), then its linked full reports for the relevant topic.
4. Use the [checklist](CHECKLIST.md) to identify the next unresolved work.

Current topic documents specify the design. Status summarizes progress; the checklist tracks tasks. [Milestones](milestones/README.md) are dated snapshots. [Archived proposals](../archive/README.md) describe their own date; archived experiment evidence remains relevant with its original limitations. User decisions supersede documents; reconcile affected current pages together when a decision changes.

## Latest discussion to read

[Review validation and emotion expansion](topics/REVIEW_VALIDATION_AND_EMOTION_EXPANSION.md) explains the clarified research ambition and three proposed routes: validate/improve extraction, compare separate models, and extend beyond the original human-labeled categories. Read it alongside the current architecture. It records proposals and open decisions, not new experiments or permission to treat LLM outputs as human ground truth.

## Agreed constraints

- A defined local location associates many images and many reviews; city IDs are not local locations. No manufactured individual image–review pairs.
- Image attributes describe entities, properties/amounts, relationships and overall structure. Review evidence identifies corresponding descriptive dimensions and their stated conditions, retaining linked emotion observations and source spans.
- CLIP supplies complementary visual information. Attributes are a bridge to review evidence, not an exhaustive visual bottleneck.
- Aggregate visual information into location representatives before location emotion prediction. Supporting image training has its own image targets.
- Place Pulse human-derived vectors are the sole adopted emotion targets. LLM-derived review emotion vectors are supporting inputs, never automatic ground truth.
- Final intended prediction is location-based without requiring new reviews. All six perceptions are separate dimensions, not a softmax.

## Updating the project

Change the owning topic first; reconcile status, checklist and affected diagrams in the same change. Record completed runs in the experiment index with links to protocol, artifacts and limitations. Add milestone snapshots only for dated decisions. Preserve original archived artifacts unchanged. Run `python tools/check_repository.py`; this checks preservation and navigation, not scientific agreement between documents.
