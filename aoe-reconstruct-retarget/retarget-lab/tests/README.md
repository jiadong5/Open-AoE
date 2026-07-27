# Test Suite Guide

This directory contains regression tests for the Retarget Lab integration
layer. The tests do not run during a production reconstruction or retargeting
job. They protect the public runners, input adapters, provenance rules,
fail-closed quality gates, and narrow compatibility boundaries around pinned
third-party projects.

Run the complete suite from the Retarget Lab directory:

```bash
python -m pytest -q
```

The suite intentionally uses small synthetic fixtures and fake backend
entrypoints where possible. Native CUDA/backend smoke tests belong to the
clean-machine validation ladder documented in
`docs/REPRODUCTION_PRACTICES.md`; unit tests are not a substitute for those
runtime checks.

## Retention Policy

The files below are classified by the contract they protect:

- **Release-critical**: protects a supported public input, route, quality gate,
  or artifact. Removing it would leave a production behavior unguarded.
- **Compatibility regression**: protects a narrow Lab-owned boundary around a
  pinned, unmodified third-party backend. Keep it while that boundary exists.
- **Internal defense**: protects path safety, deterministic diagnostics, or a
  non-user-facing invariant. It may be merged into a nearby test module, but
  its assertions should not be deleted without removing the corresponding
  behavior.

File count is not a useful deletion criterion. Several small modules are
separate because they test different executables or failure boundaries.

## 1. Geometry, Coordinate Frames, and Input Quality

| Test module | Class | Contract protected |
| --- | --- | --- |
| `test_adapter_geometry_contact.py` | Release-critical | Rejects cross-source hand/object separation and requires measured contact geometry before admitting an Ego-hand/DAI-object adapter. |
| `test_adapter_rigid_invariance.py` | Release-critical | Ensures adapters preserve rigid HOI geometry, keep scale optimization diagnostic-only, and record exact-route provenance. |
| `test_dai_native_contact_alignment.py` | Release-critical | Checks native DAI object-pose continuity, visual overlap, and the policy that large automatic translations fail instead of silently moving the object. |
| `test_ego_source_layout.py` | Release-critical | Checks camera normalization, shared SE(3), MANO geometry, selected-hand evidence, projection coverage, and clean Ego adapter provenance. |
| `test_hoi_rigid_transform.py` | Release-critical | Validates true SE(3) transforms and detects object-only, hand-only, or hand-slot changes to the relative HOI geometry. |
| `test_object_scale.py` | Release-critical | Checks mask/depth scale evidence, deadbands, instability handling, and insufficient-frame behavior. |
| `test_retarget_input_qc.py` | Release-critical | Enforces pre-retarget scale, offset, selected-hand overlap/contact, bimanual, projection, and positive-depth gates. |
| `test_route_input_qc.py` | Release-critical | Binds processed assets to the exact route, cell, hand source, camera, mesh, and manifest, and rejects cross-route or legacy rewritten inputs. |
| `test_scale_anchor_selection.py` | Release-critical | Resolves left/right/bimanual scale anchors from explicit task intent and visual-contact evidence. |
| `test_validate_dai_raw_to_processed_hoi.py` | Release-critical | Verifies that raw-to-processed DAI conversion applies one common rigid transform and preserves bimanual/object-track identity. |

## 2. Provenance, Admission, and Failure Isolation

| Test module | Class | Contract protected |
| --- | --- | --- |
| `test_audit_provenance.py` | Release-critical | Revalidates route manifests, source hashes, backend identity, exact-route roots, output admission, and forbidden robot-RGB overlays. |
| `test_full_run_fail_closed.py` | Release-critical | Ensures full runners disable hidden fallbacks and never report a Demo while an admission error remains. |
| `test_index_fail_closed.py` | Release-critical | Prevents the asset index from promoting invalid adapters, stale bindings, missing semantic QC, or incomplete DAI identity. |
| `test_index_provenance_propagation.py` | Release-critical | Ensures route and hand-source identity survives copying, symlinking, indexing, reuse, and SPIDER propagation. |
| `test_stage_failure_isolation.py` | Release-critical | Keeps reconstruction and retarget routes isolated, records exact-stage failures, removes partial review products, and preserves valid sibling routes. |

## 3. DAI, SPIDER, and Matrix Execution

| Test module | Class | Contract protected |
| --- | --- | --- |
| `test_dai_hand_selection.py` | Release-critical | Selects the DAI/SPIDER hand source from task intent and mask/contact evidence without silently fusing unsupported inputs. |
| `test_exact_cell_asset_selection.py` | Release-critical | Requires each DAI/SPIDER cell to consume its exact hand/object/adapter bundle instead of a convenient fallback. |
| `test_native_dai_task_staging.py` | Internal defense | Stages the exact native DAI hand mesh and rejects unsafe task names or cross-task reuse. |
| `test_reuse_route_validation.py` | Release-critical | Revalidates reused exact-route manifests and keeps numerical-invalid review assets opt-in only. |
| `test_reuse_spider_thin_integration.py` | Release-critical | Checks SPIDER timebase evidence, native return-code propagation, and the absence of legacy success inference. |
| `test_reviewable_spider_matrix.py` | Release-critical | Distinguishes invalid object routes from valid hand-source siblings and records weak/invalid SPIDER inputs without promoting them. |
| `test_robot_asset_binding.py` | Release-critical | Binds the supported robot asset tree by hash and rejects missing, escaped, symlinked, unsupported, or incomplete assets. |
| `test_run_do_as_i_do_pristine.py` | Release-critical | Ensures the DAI wrapper calls only the pinned clean native CLI, rejects tuning/patch variables, isolates outputs, and propagates native failures. |
| `test_run_spider_retarget_thin.py` | Release-critical | Ensures the thin SPIDER wrapper only stages exact inputs and calls the original pinned pipeline without custom tuning or backend patching. |
| `test_v4_pristine_dai_binding.py` | Release-critical | Binds v4 matrix routes to pristine DAI outputs and exact native task identity before indexing. |

## 4. Third-Party Setup and Compatibility Boundaries

| Test module | Class | Contract protected |
| --- | --- | --- |
| `test_egoinfinity_sam3d_worker_compatibility.py` | Compatibility regression | Maps legacy EgoInfinity SAM3D sampling arguments to the current pinned inference pipeline without changing values or ignoring unknown arguments. |
| `test_fast_sam3d_notebook_compatibility.py` | Compatibility regression | Starts the pristine Fast-SAM3D notebook namespace, applies Lab-side Open3D dtype compatibility, and redirects only cached DINOv2 loads. |
| `test_pristine_sam3_video_binding.py` | Compatibility regression | Uses the Lab-owned SAM3 launcher without editing the backend and preserves prompt, instance, and reference-frame selection. |
| `test_reconstruction_script_roots.py` | Compatibility regression | Keeps the reconstruction/helper root independent from the pristine DAI retarget root. |
| `test_sam3_gpu_memory_gate.py` | Internal defense | Ensures SAM3 and SAM3D share the same GPU-memory selector and check capacity before segmentation. |
| `test_sam3_worker_compatibility.py` | Compatibility regression | Confirms the pipeline uses a narrow Lab-owned SAM3 launcher and does not patch third-party files. |
| `test_sam3d_notebook_compatibility.py` | Compatibility regression | Binds the pristine SAM3D notebook, noninteractive environment, full mesh path, and optional isolated Open3D runtime root. |
| `test_select_geocalib_gravity.py` | Release-critical | Selects aggregate or reference-frame gravity according to static/dynamic camera evidence. |
| `test_third_party_config_checkpoints.py` | Release-critical | Audits resolved executable roots, complete SAM3D/Fast-SAM3D bundles, checkpoint sizes/hashes, and the isolated Open3D package root. |
| `test_third_party_setup_pins.py` | Release-critical | Keeps the setup helper, release pin manifest, and expected upstream module layout synchronized. |
| `test_worker_socket_paths.py` | Internal defense | Keeps Unix worker socket paths short, deterministic, and length-checked. |

## 5. Fresh AoE Inputs and Candidate Screening

| Test module | Class | Contract protected |
| --- | --- | --- |
| `test_fresh_auto_window.py` | Release-critical | Quantizes and orders automatic windows, retries only temporal failures, locks runner-controlled options, and gives direct entry the same clock semantics. |
| `test_fresh_run_outcome.py` | Internal defense | Ensures fresh runs record machine-readable terminal outcomes and stable stage names. |
| `test_index_aoe_hands.py` | Release-critical | Selects the exact route hand mesh for indexing and SPIDER without diagnostic fallback. |
| `test_native_raw_video_provenance.py` | Release-critical | Binds native videos to frame grids and manifests and rejects unsafe output overlap, stale hashes, or cross-route video reuse. |
| `test_raw_video_materialization.py` | Release-critical | Materializes a contiguous canonical raw video atomically and rejects symlink, overlap, probe, and partial-output failures. |
| `test_screening_coordinates.py` | Release-critical | Checks encoded frame counts, source/local coordinates, prompt selection, temporal mask gates, scene deduplication, and candidate-history interpretation. |
| `test_screening_rigid_tokens.py` | Internal defense | Keeps common rigid-object aliases eligible while preventing deformable objects from being promoted as rigid candidates. |

## 6. Alignment, Tracking, Rendering, and Review Outputs

| Test module | Class | Contract protected |
| --- | --- | --- |
| `test_alignment.py` | Release-critical | Enforces DAI/SPIDER source-video, trajectory, time-grid, warmup, mesh-body, canonical-name, and review-video alignment. |
| `test_reconstruction_projection_texture.py` | Internal defense | Gives untextured reconstruction meshes a deterministic review color. |
| `test_render_mujoco_trajectory.py` | Release-critical | Rejects MuJoCo qpos-width mismatches unless legacy shape coercion is explicitly enabled. |
| `test_robot_rgb_policy.py` | Release-critical | Keeps review videos as plain robot renders and prevents a forbidden robot-over-RGB fallback pipeline. |
| `test_tracking_quality.py` | Release-critical | Recomputes post-retarget object, contact-distance, relative-motion, loss, and rotation metrics under the hard Demo-admission thresholds. |
| `test_tracking_quality_report_only.py` | Internal defense | Ensures tracking diagnostics do not alter the native backend return code; admission happens later in the audit layer. |

## Documentation Mapping

The public behavior protected by the suite is described in:

- `docs/INSTALL.md`: third-party pins, environments, checkpoints, workers,
  Open3D, DINOv2, GeoCalib, DAI, and SPIDER setup.
- `docs/API.md`: automatic/direct entry, matrix cells, exact inputs, backend
  commands, and artifact layout.
- `docs/PRINCIPLES.md`: route separation, pristine/thin backend policy,
  visualization rules, coordinates, and integration boundaries.
- `docs/AOE_DATASET_PRACTICES.md`: scene/window selection, SAM3 temporal
  failures, input-quality interpretation, and required evidence.
- `docs/REPRODUCTION_PRACTICES.md`: clean-machine validation, fail-closed
  classification, exact-route admission, post-retarget QC, and the test command.

The implementation-level assertions remain in this directory rather than being
duplicated as user-facing documentation. In particular, exact numerical
thresholds, schema fields, hash-binding rules, path-safety cases, and
route-local failure combinations should have one authoritative implementation
and regression test.

## Possible File Consolidation

The following small modules could be merged into nearby modules if reducing
the number of files is important:

- `test_tracking_quality_report_only.py` into `test_tracking_quality.py`;
- `test_reconstruction_projection_texture.py` into
  `test_ego_source_layout.py`;
- `test_screening_rigid_tokens.py` into `test_screening_coordinates.py`;
- `test_worker_socket_paths.py` into `test_sam3_worker_compatibility.py`;
- `test_fresh_run_outcome.py` into `test_stage_failure_isolation.py`;
- `test_native_dai_task_staging.py` into
  `test_run_do_as_i_do_pristine.py`;
- `test_sam3_gpu_memory_gate.py` into
  `test_sam3_worker_compatibility.py`.

This could reduce the file count from 49 to 42, but would not reduce the
required assertions or meaningful line count. Directly deleting those tests
would remove regression coverage and is not recommended.
