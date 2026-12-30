# Setting correspondence: keep four questions separate

[Current P2](README.md) · [Executed Philadelphia audit](evidence/setting_correspondence_2026-12-30/README.md) · [Cambridge reuse diagnostic](evidence/cambridge_reuse_2026-12-30/README.md)

The location unit remains a constructed local area with collections of images and reviews. It is not a required one-review/one-image match or a single park listing.

| Question | Evidence | What it establishes |
|---|---|---|
| Geographic association | Source anchor, declared area, PP camera coordinates and traceable membership | Weak area association; not proof that every passage describes that area |
| Discussed referent | Original passage, full-review context, explicit source/other-setting references | Which claims can reasonably concern the source area; unresolved identity stays unresolved |
| Visual coverage | Actual PP pixels, coordinate diversity, barriers and sampled-view composition | What the rated views represent; not a requirement that all reported activities appear in a photo |
| Useful review content | Current owner ABC gate | A/B/C content contribution; A does not prove setting identity or image correspondence |

A park and its surrounding streets can belong to a declared neighborhood. **Do not reject a neighborhood group merely because its reviews discuss a park while the available images show streets.** Record how strongly the sampled views represent the broader area and avoid claiming that street ratings measure the entire park. The PP target is derived from sampled views, not from every experience or the place's permanent character.

Likewise, markets, classes, indoor cooling, general staff experience and changing maintenance conditions can be complementary inputs. Pixel absence is neither proof of another setting nor an ABC rejection rule. A nearby indoor activity may belong to the same geographic area even though a street image cannot depict it.

Conversely, listing proximity does not turn an explicitly named shop, different address or comparison park into the source park. Preserve full review context and comparison links; resolve claims locally without deleting the original review or moving it wholesale to another place. Do not create individual image–review training pairs or invent an alternative location from a vague mention.

## Development decisions and benchmark admission

Assistant observations are diagnostic records, not new human labels, semantic gold, automatic keyword routes or an extra model gate. Source-context compatibility does not certify identity. Geographic membership can be mechanically verified while semantic identity and coverage remain uncertain.

A local development packet may be prepared from already authorized existing data with these uncertainty fields. It is not automatically an admitted training corpus or an independent benchmark. Source-use/delivery, geographic independence, exposure history, target support and semantic uncertainty remain separately visible.

Boundary changes require a new membership version and a rerun of target preparation/splits. In particular, an image near a long corridor footprint may lie outside its current centroid neighborhood. Never silently add that image to a frozen candidate or reuse the old target table after changing membership.

No new human annotation campaign, larger model or GPU run is necessary for these source and geometry checks. Do not optimize boundaries against PP emotion scores or semantic evaluation outcomes. Report rejected and sensitivity variants as well as the development candidate.
