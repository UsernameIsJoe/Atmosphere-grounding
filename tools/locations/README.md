# CPU-only dynamic location prototype

[Owner's proposal](../../docs/topics/LOCATION_GROUPING.md) · [P2 rules](../../project_plan/P2_locations/DYNAMIC_GROUPING_V0_2.md) · [Executed results](../../project_plan/P2_locations/evidence/dynamic_cpu_2026-12-30/README.md)

**No Runpod for this task.** Use local CPU inference only. The adapter is a coarse physical-descriptor proxy; it is not semantic location truth or a full P5 extractor. The frozen square baseline and existing PP targets remain unchanged.

```bash
python -m pip install -r tools/locations/requirements.txt
python tools/locations/test_dynamic_regions.py
python tools/locations/fetch_candidate_images.py --membership project_plan/P2_locations/evidence/cambridge_reuse_2026-12-30/anchor_membership.csv --image-index /path/to/pp_metadata/image_index.csv --output /tmp/pp_candidate_views --cache /path/to/earlier_verified_PP_views
ORT_DISABLE_TELEMETRY=1 python tools/locations/cpu_descriptors.py --manifest /tmp/pp_candidate_views/image_manifest.json --pixels /tmp/pp_candidate_views --model /path/to/pinned_model --output /tmp/coverage.json --cache /tmp/coverage_cache
python tools/locations/run_dynamic_pilot.py --images /tmp/pp_candidate_views/image_manifest.json --features /tmp/coverage.json --output /tmp/dynamic --config configs/locations/dynamic_prototype_v02.json
python tools/locations/validate_dynamic_pilot.py --output /tmp/dynamic --images /tmp/pp_candidate_views/image_manifest.json --features /tmp/coverage.json --config configs/locations/dynamic_prototype_v02.json --pixels /tmp/pp_candidate_views --owner-reference /path/to/private_owner_reference.json
python tools/locations/plot_dynamic_pilot.py --run /tmp/dynamic --output /tmp/membership_example.png
```

The source acquisition tool is bounded to 96 image IDs and four concurrent range reads; it verifies bytes and ZIP CRC. It fetches all images in the already recorded Cambridge 500 m frame, without inspecting emotion scores. It does not collect reviews. Partial fetches remain explicit. Raw review text, source pixels and model weights stay outside the repo.

Supply the pinned `model.onnx`, `config.json` and `preprocessor_config.json` from [Xenova/segformer-b0-finetuned-ade-512-512 at the recorded revision](https://huggingface.co/Xenova/segformer-b0-finetuned-ade-512-512/tree/d3e5499fa8701ff0453ca940a8dfeae39b2f1504). [Model/configuration manifest](../../configs/locations/cpu_descriptor_v1.json) verifies the expected weight checksum; [run provenance](../../project_plan/P2_locations/evidence/dynamic_cpu_2026-12-30/model_provenance.json) records all downloaded-file hashes. The model was not trained here. `ORT_DISABLE_TELEMETRY=1` is set before native import in the script as well as in the command; the runtime telemetry API is disabled before session creation. Only CPUExecutionProvider is allowed.

The experiment reads geography, image coverage fractions and source-review counts. It does not pass raw review text, sentiment, star ratings, PP human outcomes or target vectors to the grouping function. Text-descriptor integration remains pending validated source-linked features from P4. No proxy annotation is promoted to semantic gold or ABC labels.

Pass `--barriers /path/to/barriers.geojson` to `run_dynamic_pilot.py` only when an appropriate source layer exists; the file uses WGS84 geometries and is projected before graph-edge checks. No real layer was supplied in the recorded run. Graph gaps are not physical barriers. Every candidate seed and fringe is retained; overlap components and camera aliases are explicit. Do not count components as independently validated areas or combine alternate grids as separate observations.

The v0.1 configuration is preserved as an initial control. The v0.2 default retains fringe and corrects reporting; it does not silently change primary core membership. Use a new result/configuration version for further experiments. Do not optimize threshold values on PP test emotions.
