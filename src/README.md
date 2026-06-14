# HTS-Net BraTS Reproduction

This project is a TensorFlow 2 / tf.keras reproduction scaffold for
"A hierarchical teacher-student learning framework with adaptive cross-modal
fusion for brain tumor segmentation".

## Structure

```text
configs/
data/mini_brats/
datasets/brats_dataset.py
models/blocks.py
models/mgm.py
models/cmfm.py
models/hts_net.py
losses/dice_loss.py
utils/
train.py
test.py
infer.py
requirements.txt
```

## Local smoke test

```bash
pip install -r requirements.txt
python train.py --config configs/local_cpu.yaml
```

`configs/local_cpu.yaml` reads the small HDF5 subset in `data/mini_brats`.
This folder is intended to contain a few copied slices from the full dataset
under the repository-level `../data` directory, so CPU debugging does not scan
the full archive.

On Windows CMD, use backslashes if preferred:

```bat
cd D:\srt2026\teacher_student\src
python train.py --config configs\local_cpu.yaml
```

## AutoDL training

```bash
pip install -r requirements.txt
python train.py --config configs/autodl_gpu.yaml
```

The AutoDL config uses `128 x 128 x 128`, six levels, `base_channels=8`, Adam,
initial learning rate `0.0005`, ReduceLROnPlateau and EarlyStopping with
patience 50, matching the implementation plan and paper description.

## Data layout

For the local dataset currently used in this workspace, each HDF5 file stores
one 2D slice with:

```text
image: (H, W, 4)
mask:  (H, W, 3)
```

Files named like `volume_1_slice_67.h5` are grouped by volume id and stacked
into a small 3D patch. The loader also supports the common BraTS layout where
each case lives in its own folder and contains four modalities plus a
segmentation file. Common `.nii`, `.nii.gz`, `.npy`, and `.npz` files are
supported for that layout.

```text
data/mini_brats/Case001/
  Case001_flair.nii.gz
  Case001_t2.nii.gz
  Case001_t1.nii.gz
  Case001_t1ce.nii.gz
  Case001_seg.nii.gz
```

Internally, modality names are normalized to `Flair`, `T2`, `T1`, and `T1c`.
BraTS label value `4` is remapped to class `3`.

## Evaluation

```bash
python test.py --config configs/autodl_gpu.yaml --run_dir result/train/<train_run_name>
```

The evaluator writes a new folder under `result/test/` with WT, TC, and ET
DSC/HD95 values plus preview images.

## Engineering run guide

Run all commands from the `src` directory:

```bash
cd /path/to/teacher_student/src
```

On this Windows workspace:

```bat
cd D:\srt2026\teacher_student\src
```

### 1. Train with `train.py`

`train.py` builds the HTS-Net model, reads the dataset configured in the YAML
file, trains the model, saves model checkpoints, writes logs, and generates
preview images.

Local CPU smoke test:

```bat
python train.py --config configs\local_cpu.yaml
```

AutoDL/GPU training:

```bash
python train.py --config configs/autodl_gpu.yaml
```

For the extracted BraTS 2018 20-case subset on GPU:

```bash
python train.py --config configs/brats2018_20cases_gpu.yaml
```

After startup, the script asks for the dataset fraction:

```text
Enter training dataset fraction (0-1), e.g. 0.2 means 20%; press Enter for default:
```

- Press Enter to use the default value from the config.
- Enter `1` to use all discovered cases.
- Enter `0.1` to use 10% of the dataset for a quick test.

Training output is saved under:

```text
result/train/<run_name>_<timestamp>/
```

Example:

```text
result/train/brats2018_20cases_cpu_20260613_200037/
```

### 2. Test a trained model with `test.py`

`test.py` loads a trained checkpoint, evaluates it on the validation/test split,
computes segmentation metrics, and saves CSV/JSON/image outputs.

Recommended command:

```bat
python test.py --config configs\local_cpu.yaml --run_dir result\train\brats2018_20cases_cpu_20260613_200037
```

For Linux/AutoDL:

```bash
python test.py --config configs/autodl_gpu.yaml --run_dir result/train/brats2018_20cases_gpu_20260613_200037
```

You can also specify the checkpoint directly:

```bat
python test.py --config configs\local_cpu.yaml --checkpoint result\train\brats2018_20cases_cpu_20260613_200037\best_model.keras
```

If neither `--run_dir` nor `--checkpoint` is provided, `test.py` searches for
the latest train run containing `best_model.keras`.

After startup, the script asks for the test dataset fraction:

```text
Enter test dataset fraction (0-1), e.g. 0.2 means 20%; press Enter for default:
```

Use the same rule as training: Enter uses the saved/default value; `1` means all
selected cases; `0.3` means 30%.

Test output is saved under:

```text
result/test/<train_run_name>_<test_timestamp>/
```

Example:

```text
result/test/brats2018_20cases_cpu_20260613_200037_20260613_200204/
```

### 3. Infer one unlabeled case with `infer.py`

`infer.py` is for single-case prediction. It requires a case directory that
contains four modality files whose names include `flair`, `t2`, `t1`, and
`t1ce`/`t1c`.

Example case layout:

```text
data/mini_brats/Case001/
  Case001_flair.nii.gz
  Case001_t2.nii.gz
  Case001_t1.nii.gz
  Case001_t1ce.nii.gz
```

Run inference:

```bat
python infer.py --config configs\local_cpu.yaml --checkpoint result\train\20260613_200037\best_model.keras --case_dir data\mini_brats\Case001 --output results\Case001_pred.npy
```

Linux/AutoDL form:

```bash
python infer.py --config configs/autodl_gpu.yaml --checkpoint result/train/brats2018_20cases_gpu_20260613_200037/best_model.keras --case_dir /root/autodl-tmp/BraTS/Case001 --output results/Case001_pred.npy
```

The output is a NumPy `.npy` file containing the predicted label map.

### 4. How to verify that a model worked

A run is considered technically successful if these checks pass:

1. `train.py` prints epoch logs and finishes with:

```text
Saved training run to ...\result\train\<timestamp>
```

2. The training folder contains:

```text
best_model.keras
last_model.keras
training_log.csv
run_config.yaml
run_info.json
model_summary.txt
images/training_loss.png
images/validation_preview.png
```

3. The training loss curve in `images/training_loss.png` is generated. A
decreasing loss means the training loop and gradient updates are working, but it
does not guarantee final accuracy.

4. `test.py` finishes with metric output such as:

```text
WT_DSC: 0.2428
WT_HD95: 14.8997
TC_DSC: 0.0599
TC_HD95: 17.9165
ET_DSC: 0.0965
ET_HD95: 16.1555
```

5. The test folder contains:

```text
results.csv
test_info.json
images/*.png
```

6. Open the preview images. Each preview shows:

```text
image          original MRI slice
ground truth   manual label
prediction     model prediction
overlay        prediction overlaid on the image
```

For a local smoke test with `epochs: 2`, low DSC values and rough prediction
images are expected. The purpose is to verify the engineering pipeline. Final
accuracy should be evaluated after GPU training with the full dataset.

### 5. What is stored in `result/`

Current result layout:

```text
result/
  train/
    <run_name>_<timestamp>/
      best_model.keras
      last_model.keras
      training_log.csv
      run_config.yaml
      run_info.json
      model_summary.txt
      images/
        training_loss.png
        validation_preview.png
  test/
    <train_run_name>_<test_timestamp>/
      results.csv
      test_info.json
      images/
        batch0_item0.png
        ...
```

Training files:

- `best_model.keras`: checkpoint with the best validation loss.
- `last_model.keras`: model saved at the end of training.
- `training_log.csv`: per-epoch loss and learning-rate log.
- `run_config.yaml`: config values used for that run.
- `run_info.json`: runtime metadata, paths, dataset size, final loss, and saved file paths.
- `model_summary.txt`: Keras model structure summary.
- `images/training_loss.png`: train/validation loss curve.
- `images/validation_preview.png`: one validation sample with image, ground truth,
  prediction, and overlay.

Test files:

- `results.csv`: per-sample WT/TC/ET DSC and HD95 metrics.
- `test_info.json`: test metadata, checkpoint path, dataset settings, and mean metrics.
- `images/*.png`: visual prediction previews.

### 6. Important notes

- Native Windows TensorFlow 2.11+ does not use NVIDIA CUDA GPU directly. If the
  log says `No GPU detected, using CPU`, this is normal for local Windows tests.
- For real GPU training, use Linux/AutoDL or WSL2 with a compatible TensorFlow
  setup.
- Local `configs/local_cpu.yaml` is intentionally small and low-accuracy. It is
  for engineering verification.
- Server `configs/autodl_gpu.yaml` is intended for formal training with larger
  `patch_size`, more `epochs`, and data augmentation.
- For the extracted BraTS 2018 20-case subset, use
  `configs/brats2018_20cases_cpu.yaml` on local CPU and
  `configs/brats2018_20cases_gpu.yaml` on the AutoDL GPU server.

### 7. Learning rate

The current initial learning rate is:

```yaml
learning_rate: 0.0005
```

It is configured in each YAML file:

```text
configs/local_cpu.yaml
configs/autodl_gpu.yaml
configs/brats2018_20cases_cpu.yaml
configs/brats2018_20cases_gpu.yaml
```

`train.py` reads this value and passes it to Adam:

```python
tf.keras.optimizers.Adam(learning_rate=float(cfg.get("learning_rate", 0.0005)))
```

For the current model, `0.0005` is the recommended starting point. If validation
loss is unstable, try `0.0002` or `0.0001`. If training is stable but too slow,
try `0.001` carefully.
