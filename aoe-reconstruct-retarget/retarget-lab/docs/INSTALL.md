# Installation Guide

Language: **English** | [中文](INSTALL.zh-CN.md)

Navigation: [README](../README.md) | [API](API.md) | [Principles](PRINCIPLES.md)

This guide is for public users who want to clone AoE Retarget Lab, connect
their own Open-AoE data, install third-party packages, and run the demo scripts.

The clean Git checkout intentionally does not contain a `third_party/`
directory. This repository does not vendor `third_party/EgoInfinity`,
`third_party/do-as-i-do`, `third_party/SPIDER`, robot meshes/assets, model
weights, datasets, Hugging Face caches, MANO assets, conda environments, or
generated experiment outputs. `scripts/setup_third_party.sh` creates the
gitignored directory and fetches pinned source trees locally. It does not
download the other external assets or build the runtime environments.

## 1. System Requirements

Recommended:

```text
Linux x86_64
NVIDIA GPU with CUDA 12.x
conda or mamba
git
ffmpeg
gcc/g++, cmake, ninja, pkg-config
EGL-capable NVIDIA driver for headless MuJoCo rendering
```

Use separate environments because CUDA, MuJoCo, Warp, JAX, PyTorch, and Python
pins differ across upstream packages.

| Environment | Python | Used for |
| --- | --- | --- |
| `aoe-base` | 3.10+ | lightweight repo tools |
| `egoinfinity` | 3.10 | EgoInfinity and G1 retargeting |
| `sam3` | upstream-defined | SAM3/SAM3.1 segmentation worker |
| `sam3d` | upstream-defined | SAM3D Objects, Fast-SAM3D, MoGe |
| `hawor` | upstream-defined | HaWoR and projection diagnostics |
| `dai-retarget` | 3.12 | Do-as-I-Do Sharpa / MuJoCo-Warp |
| `spider` | 3.12 | SPIDER / MJWP / XHand |

Install only the environments needed for the pipelines you plan to run.

## 2. Clone This Repo

```bash
git clone https://github.com/ant-research/Open-AoE.git
cd Open-AoE/aoe-reconstruct-retarget/retarget-lab

conda create -y -n aoe-base python=3.10 pip
conda activate aoe-base
pip install -e .

export AOE_RETARGET_LAB_ROOT="$PWD"
```

## 3. Fetch Third-Party Source Trees

Run the setup script once after cloning:

```bash
bash scripts/setup_third_party.sh
```

If you are still at the Open-AoE repository root, use:

```bash
bash aoe-reconstruct-retarget/retarget-lab/scripts/setup_third_party.sh
```

It is expected that `third_party/` does not exist before this command. The
script creates it automatically; do not create or commit source snapshots
manually.

This helper manages source checkouts only:

- it clones or reuses the configured upstream Git repositories;
- it checks out the configured revisions and initializes required submodules;
- it verifies the pinned nested SAM3, SAM3D Objects, and Fast-SAM3D revisions;
- it records the resolved commits in `third_party/THIRD_PARTY_LOCK.tsv`.

It is not a one-command deployment of the complete Retarget Lab. It does not
create Conda environments, install all Python/CUDA dependencies, download
weights or MANO assets, or populate Hugging Face caches. Network failures can
also interrupt a clone or submodule update. Resolve the connectivity issue and
rerun the same command; do not treat an incomplete `third_party/` directory as
a successful setup.

The script creates:

```text
third_party/EgoInfinity/
third_party/do-as-i-do/
third_party/SPIDER/
third_party/dinov2/
third_party/GeoCalib/
third_party/THIRD_PARTY_LOCK.tsv
```

These paths are machine-local and should not be committed. By default the
script uses the official upstream repositories:

```text
EgoInfinity  -> https://github.com/Rice-RobotPI-Lab/EgoInfinity.git
Do-as-I-Do  -> https://github.com/malik-group/do-as-i-do.git
SPIDER      -> https://github.com/facebookresearch/spider.git
DINOv2      -> https://github.com/facebookresearch/dinov2.git
GeoCalib    -> https://github.com/cvg/GeoCalib.git
```

The setup script defaults to the commits recorded in
`configs/THIRD_PARTY_PINS.tsv`, including the SAM3, SAM3D Objects, and
Fast-SAM3D reconstruction modules nested under Do-as-I-Do. To deliberately
test different upstream revisions, override refs explicitly:

```bash
EGOINFINITY_REF=<commit-or-tag> \
DO_AS_I_DO_REF=<commit-or-tag> \
SPIDER_REF=<commit-or-tag> \
DINOV2_REF=<commit-or-tag> \
GEOCALIB_REF=<commit-or-tag> \
bash scripts/setup_third_party.sh
```

`THIRD_PARTY_LOCK.tsv` records all resolved commits in your local checkout.
The setup fails closed if Do-as-I-Do's required reconstruction modules do not
match the release pins.

## 4. Configure Local Paths

Create a machine-local `local_env.sh`; do not commit it.

```bash
export AOE_RETARGET_LAB_ROOT=/path/to/aoe-retarget-lab
export AOE_DATA_ROOT=/path/to/open-aoe
export AOE_MODEL_ROOT=/path/to/aoe-retarget-models

export HF_HOME=/path/to/huggingface_cache
export TORCH_HOME=/path/to/torch_cache
export HF_HUB_OFFLINE=0
export TRANSFORMERS_OFFLINE=0

export CUDA_HOME=/usr/local/cuda-12.4
export PATH=$CUDA_HOME/bin:$PATH
export LD_LIBRARY_PATH=$CUDA_HOME/lib64:${LD_LIBRARY_PATH:-}

export MUJOCO_GL=egl
export PYOPENGL_PLATFORM=egl
export PYTHONUNBUFFERED=1
```

After caches are populated, offline runs can use:

```bash
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
```

## 5. External Assets

Do-as-I-Do and EgoInfinity use different SAM versions:

```text
Do-as-I-Do reconstruction Stage 1 -> facebook/sam3, sam3.pt
EgoInfinity object segmentation     -> facebook/sam3.1, sam3.1_multiplex.pt
```

Do not substitute SAM3.1 for Do-as-I-Do Stage 1. Check local caches with:

```bash
find -L "$HF_HOME/hub/models--facebook--sam3" -name sam3.pt -print
find -L "$HF_HOME/hub/models--facebook--sam3.1" -name sam3.1_multiplex.pt -print
```

Other required assets may include:

```text
EgoInfinity retarget checkpoints, e.g. retarget/ckpts/g1.pt
MANO_LEFT.pkl / MANO_RIGHT.pkl
MANO_LEFT.npz / MANO_RIGHT.npz
MoGe weights
Fast-SAM3D / SAM3D Objects configs and checkpoints
TAPIR / BootsTAPIR checkpoint
HaWoR and Metric3D weights
```

Keep all of these outside the Git repo.

### 5.1 Choose persistent cache and weight directories

Use a work disk with enough free space. Do not put model caches in a temporary
home directory or inside a tracked source tree.

```bash
mkdir -p "$AOE_MODEL_ROOT" "$HF_HOME" "$TORCH_HOME"
export HF_HUB_CACHE="$HF_HOME/hub"
export TRANSFORMERS_CACHE="$HF_HOME/hub"
```

Install and authenticate the current Hugging Face CLI before downloading gated
models:

```bash
python -m pip install -U huggingface_hub
hf auth login
```

Accept each model's license on its upstream page first. Prefer the upstream
setup script when one is provided. Otherwise, download a pinned snapshot:

```bash
hf download <organization/model-repository> \
  --revision <commit-or-tag> \
  --local-dir "$AOE_MODEL_ROOT/<model-name>"
```

Record the repository revision and hash the downloaded files. Do not commit
tokens, cache directories, checkpoints, or generated hash reports containing
machine-private paths.

### 5.2 SAM3 and SAM3.1

The two workers use different checkpoints. Populate the shared Hugging Face
cache while online:

```bash
HF_HOME="$HF_HOME" hf download facebook/sam3
HF_HOME="$HF_HOME" hf download facebook/sam3.1
```

Verify that the expected files are present, then configure explicit paths when
the worker should not resolve them from the cache:

```bash
export SAM3_CHECKPOINT=/path/to/sam3.pt
export SAM3_BPE_PATH="$SAM3_REPO/assets/bpe_simple_vocab_16e6.txt.gz"
```

Keep `HF_HUB_OFFLINE=0` for the first real load. Only enable offline mode after
both workers have successfully deserialized their checkpoints.

### 5.3 SAM3D Objects and Fast-SAM3D

Follow the upstream SAM3D Objects download instructions because the checkpoint
bundle may be gated and its layout is part of the API. Both SAM3D Objects and
Fast-SAM3D must have a complete local bundle:

```text
pipeline.yaml
ss_generator.ckpt / ss_generator.yaml
slat_generator.ckpt / slat_generator.yaml
ss_decoder.ckpt / ss_decoder.yaml
slat_decoder_gs.ckpt / slat_decoder_gs.yaml
slat_decoder_gs_4.ckpt / slat_decoder_gs_4.yaml
slat_decoder_mesh.ckpt / slat_decoder_mesh.yaml
```

Place or symlink the bundle into both configured checkpoint directories:

```bash
export SAM3D_CHECKPOINT_DIR="$SAM3D_REPO/checkpoints/hf"
export FASTSAM3D_DIR=/path/to/Fast-SAM3D
export FASTSAM3D_CHECKPOINT_DIR="$FASTSAM3D_DIR/checkpoints/hf"
```

The directories may share immutable files through symlinks. Do not copy a
partially downloaded directory. For strict auditing, create a standard
`sha256sum` manifest with paths relative to the checkpoint directory:

```bash
cd "$SAM3D_CHECKPOINT_DIR"
find . -type f -print0 | sort -z | xargs -0 sha256sum \
  > "$AOE_MODEL_ROOT/sam3d-checkpoints.sha256"
cd "$AOE_RETARGET_LAB_ROOT"

export SAM3D_CHECKPOINT_SHA256_MANIFEST="$AOE_MODEL_ROOT/sam3d-checkpoints.sha256"
export FASTSAM3D_CHECKPOINT_SHA256_MANIFEST="$SAM3D_CHECKPOINT_SHA256_MANIFEST"
```

### 5.4 EgoInfinity transitive weights

Run the weight setup script shipped by the pinned EgoInfinity checkout rather
than guessing filenames:

```bash
cd "$AOE_RETARGET_LAB_ROOT/third_party/EgoInfinity"
bash scripts/setup_weights.sh
cd "$AOE_RETARGET_LAB_ROOT"
```

At minimum, verify the assets used by the stages you enable: detector, WiLoR,
SAM2, infiller, MANO, MoGe, and MEMFOF/ResNet34 optical flow. Some of these are
loaded only in later phases, so a successful detector smoke is not a complete
weight audit. Keep the MoGe and MEMFOF Hugging Face snapshots in `HF_HOME` and
perform one online load before switching to offline mode.

If the upstream setup places MANO files outside the WiLoR search path, create a
machine-local symlink or copy as directed by EgoInfinity. MANO assets are
licensed separately and must not be redistributed by this repository.

### 5.5 DINOv2, GeoCalib, TAPIR, and Open3D compatibility

DINOv2 is loaded as local source by the compatibility launcher:

```bash
git clone https://github.com/facebookresearch/dinov2.git \
  "$AOE_RETARGET_LAB_ROOT/third_party/dinov2"
export DINOV2_LOCAL_REPO="$AOE_RETARGET_LAB_ROOT/third_party/dinov2"
export DINOV2_REPO_DIR="$DINOV2_LOCAL_REPO"
```

Install GeoCalib and obtain its checkpoint using its pinned upstream
instructions. Configure reconstruction-only assets separately:

```bash
export GEOCALIB_DIR=/path/to/GeoCalib
export TAPNET_CKPT=/path/to/bootstapir_checkpoint_v2.pt
```

If the validated SAM3D runtime needs a machine-specific Open3D wheel, install
it into an isolated target directory and point the Lab boundary shim to it:

```bash
python -m pip install --target "$AOE_MODEL_ROOT/open3d-compat" \
  /path/to/validated/open3d.whl
export SAM3D_OPEN3D_COMPAT_ROOT="$AOE_MODEL_ROOT/open3d-compat"
```

Do not overwrite the upstream environment globally. The compatibility launcher
only changes the Open3D import at the affected SAM3D/Fast-SAM3D boundary.

## 6. EgoInfinity Environment

```bash
conda env create -f third_party/EgoInfinity/retarget/environment.yml
conda activate egoinfinity
pip install -e "$AOE_RETARGET_LAB_ROOT"

export EGOINFINITY_PYTHON=$(which python)
```

Verify:

```bash
python - <<'PY'
import mujoco, torch, trimesh
print("mujoco", mujoco.__version__)
print("torch", torch.__version__, "cuda", torch.cuda.is_available())
print("trimesh", trimesh.__version__)
PY
```

## 7. SAM3 and SAM3D Workers

Install SAM3 and SAM3D Objects according to their upstream instructions, then
export the Python binaries and source/model roots:

```bash
export SAM3_PYTHON=/path/to/sam3_env/bin/python
export SAM3_REPO=/path/to/sam3_source

export SAM3D_PYTHON=/path/to/sam3d_env/bin/python
export SAM3D_REPO=/path/to/sam-3d-objects
export SAM3D_REPO_ROOT=/path/to/fastsam3d_or_sam3d_config_root

export DINOV2_LOCAL_REPO=/path/to/facebookresearch_dinov2_main
export DINOV2_REPO_DIR=$DINOV2_LOCAL_REPO
```

Verify:

```bash
$SAM3_PYTHON -c "import torch; print('sam3 cuda', torch.cuda.is_available())"
$SAM3D_PYTHON -c "import torch; print('sam3d cuda', torch.cuda.is_available())"
```

If a run is interrupted, a stale SAM3D worker may keep GPU memory. Check before
starting a long run:

```bash
pgrep -af "egoinfinity_sam3d|sam3d_worker.py|sam3_worker.py"
nvidia-smi
```

Only kill a process after confirming it is an orphan from an old run.

## 8. HaWoR / Projection Diagnostics

Follow the upstream HaWoR and Do-as-I-Do reconstruction setup, then set:

```bash
export HAWOR_PYTHON=/path/to/hawor_env/bin/python
export TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD=1
```

Verify:

```bash
$HAWOR_PYTHON -c "import torch; print('hawor cuda', torch.cuda.is_available())"
```

Use an environment with `pytorch3d` for Do-as-I-Do mesh projection diagnostics;
the Do-as-I-Do retargeting environment does not necessarily provide it.

## 9. Do-as-I-Do Retargeting / Sharpa

```bash
conda create -y -n dai-retarget python=3.12 pip
conda activate dai-retarget

cd "$AOE_RETARGET_LAB_ROOT/third_party/do-as-i-do/retargeting"
pip install -e .
cd "$AOE_RETARGET_LAB_ROOT"

export RETARGETING_PYTHON=$(which python)
```

This package pins `mujoco==3.4.0`, `warp-lang==1.10.1`, and a pinned
`mujoco-warp` revision. Verify:

```bash
python - <<'PY'
import mujoco, torch, warp
print("mujoco", mujoco.__version__)
print("torch", torch.__version__, "cuda", torch.cuda.is_available())
print("warp", warp.__version__)
PY
```

The wrapper uses the official entrypoint:

```text
third_party/do-as-i-do/retargeting/launch.py
```

## 10. SPIDER / MJWP

```bash
conda create -y -n spider python=3.12 pip
conda activate spider

cd "$AOE_RETARGET_LAB_ROOT/third_party/SPIDER"
pip install -e .
cd "$AOE_RETARGET_LAB_ROOT"

export SPIDER_PYTHON=$(which python)
```

SPIDER uses a newer MJWP stack than Do-as-I-Do:

```text
mujoco == 3.7.0
mujoco-warp == 3.7.0.1
warp-lang == 1.12.1
```

If heavy GPU dependencies are already installed, re-apply only the editable
source link:

```bash
cd "$AOE_RETARGET_LAB_ROOT/third_party/SPIDER"
pip install --no-deps -e .
```

Verify:

```bash
python - <<'PY'
import pathlib, spider, mujoco, mujoco_warp, warp
print("spider", pathlib.Path(spider.__file__).resolve())
print("mujoco", mujoco.__version__)
print("mujoco_warp", getattr(mujoco_warp, "__version__", "unknown"))
print("warp", warp.__version__)
PY
```

The `spider` path should resolve inside `third_party/SPIDER/spider/`.

## 11. Prepare Open-AoE Inputs

For EgoInfinity:

```text
raw_video_undistorted.mp4
```

For Do-as-I-Do, provide a complete reconstruction directory containing:

```text
config.json
gravity.json
obj_tracking_out/<object>/combined_visualization/layout_camera_frame_optimized.json
video_segmentation/masks/frame_*_masks/<object>/<object>.obj
*/all_hand_meshes.npz
```

For `hand_source=aoe`, provide Open-AoE hand reconstruction such as
`ego_hands_reconstruction/hands.npz` and make sure the selected adapter can
convert it into the target retargeter format.

## 12. Preflight

```bash
source local_env.sh

python scripts/check_third_party_config.py \
  --json third_party_config_report.json

$EGOINFINITY_PYTHON -c "import torch, mujoco; print('egoinfinity ok', torch.cuda.is_available())"
$SAM3_PYTHON -c "import torch; print('sam3 ok', torch.cuda.is_available())"
$SAM3D_PYTHON -c "import torch; print('sam3d ok', torch.cuda.is_available())"
$RETARGETING_PYTHON -c "import mujoco, warp; print('dai-retarget ok')"
$SPIDER_PYTHON -c "import spider, mujoco, mujoco_warp, warp; print('spider ok')"
```

The configuration audit checks resolved executables, source directories, the
complete SAM3D/Fast-SAM3D bundle, and optional SHA manifests. For a migrated
machine, set `AOE_REQUIRED_EXECUTABLE_ROOT` so that interpreter symlinks cannot
silently resolve to an old disk:

```bash
export AOE_REQUIRED_EXECUTABLE_ROOT=/path/to/work-disk/environments
```

After the online loads pass, repeat the import/model smokes with
`HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1`. A path-only audit is not a
replacement for deserializing each model once.

## 13. Smoke Demo

```bash
source local_env.sh

V4_RUN_NAME=smoke_v4 \
V4_EGO_VIDEO=/path/to/raw_video_undistorted.mp4 \
V4_EGO_CLIP_ID=my_clip \
V4_EGO_OBJECTS="bottle of vinegar" \
V4_EGO_START=0.0 \
V4_EGO_END=3.0 \
V4_DAI_RAW_DIR=/path/to/do_as_i_do_raw_dir \
V4_DAI_CLIP_DIR=/path/to/do_as_i_do_clip_dir \
V4_TASK=vinegar_demo \
V4_HAND_TYPE=bimanual \
MAIN_CUDA=0 \
SAM3_WORKER_CUDA=1 \
SAM3D_WORKER_CUDA=2 \
scripts/run_v4_two_full_pipelines.sh
```

Expected:

```text
experiments/smoke_v4/videos/v4_egoinfinity_full__triptych.mp4
experiments/smoke_v4/videos/v4_do_as_i_do_full__triptych.mp4
experiments/smoke_v4/reuse/reuse_manifest.json
```

## 14. Git Hygiene

Do not commit `third_party/`, Open-AoE raw data, generated `experiments/`,
conda or venv directories, Hugging Face caches, model weights, generated `npz`
files, videos, robot meshes, or large simulator assets.
