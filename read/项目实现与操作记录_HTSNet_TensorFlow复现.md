# HTSNet TensorFlow 复现项目实现与操作记录

本文记录本次根据 `read` 目录中的论文和技术方案，对 `src` 项目进行搭建、实现、数据处理、训练验证和评估验证的全过程。

参考文件：

- `read/A hierarchical teacher-student learning framework with adaptive cross-modal fusion for brain tumor segmentation.pdf`
- `read/翻译.pdf`
- `read/论文复现环境方案_TensorFlow_Windows_AutoDL_含原论文引用_二次修订版.md`

---

## 1. 本次实现目标

本次目标不是直接完成完整论文级实验，而是先在 Windows 本地 `conda srt` 环境中搭建一个可以运行的 TensorFlow / tf.keras 复现工程。

当前阶段重点是：

1. 按论文和方案建立统一项目结构；
2. 实现四模态输入的 3D 分割模型骨架；
3. 实现论文中的教师-学生模态指导思想；
4. 实现跨模态融合、Dice loss、DSC 和 HD95 指标；
5. 使用真实 BraTS2020 HDF5 小样本跑通训练和测试流程；
6. 为后续迁移到 AutoDL GPU 完整训练打基础。

---

## 2. 已建立的项目结构

当前主要代码位于：

```text
src/
├── configs/
│   ├── local_cpu.yaml
│   └── autodl_gpu.yaml
│
├── data/
│   └── mini_brats/
│
├── datasets/
│   ├── __init__.py
│   └── brats_dataset.py
│
├── models/
│   ├── __init__.py
│   ├── blocks.py
│   ├── mgm.py
│   ├── cmfm.py
│   └── hts_net.py
│
├── losses/
│   ├── __init__.py
│   └── dice_loss.py
│
├── utils/
│   ├── __init__.py
│   ├── config.py
│   ├── io.py
│   ├── metrics.py
│   └── seed.py
│
├── train.py
├── test.py
├── infer.py
├── requirements.txt
└── README.md
```

---

## 3. 数据集处理记录

### 3.1 原始数据位置

用户的完整数据集位于仓库根目录：

```text
data/archive/BraTS2020_training_data/content/data/
```

数据格式不是传统的 “一个病例一个文件夹 + nii.gz 四模态”，而是 HDF5 切片文件：

```text
volume_1_slice_0.h5
volume_1_slice_1.h5
...
```

抽查 HDF5 文件结构：

```text
keys: image, mask
image: (240, 240, 4), float64
mask:  (240, 240, 3), uint8
```

其中：

- `image` 表示 4 个 MRI 模态；
- `mask` 表示 3 个肿瘤区域通道；
- 文件名中的 `volume_X` 用于聚合同一个病例；
- 文件名中的 `slice_Y` 表示该病例中的切片编号。

### 3.2 mini 数据集复制

为了避免本地 smoke test 直接扫描数万数据文件，已从完整数据中复制一小部分到：

```text
src/data/mini_brats/
```

一开始复制了 `volume_1` 的前 40 张切片，但检查发现前几张多为空背景。随后重新扫描 `volume_1` 的 mask 分布，发现：

```text
volume_1 总切片数: 155
正样本切片数: 83
最大肿瘤区域切片: volume_1_slice_67.h5
```

最终将 mini 数据替换为：

```text
volume_1_slice_48.h5
...
volume_1_slice_87.h5
```

共 40 张连续切片，覆盖肿瘤区域。

验证结果：

```text
files: 40
positive_files: 40
mask_rows:
  (0, 0, 0)
  (0, 0, 1)
  (0, 1, 0)
  (1, 0, 0)
```

loader 输出的 3D 标签覆盖：

```text
labels: 0, 1, 2, 3
```

### 3.3 本地配置

当前 `src/configs/local_cpu.yaml` 读取的是 mini 数据：

```yaml
device: cpu
data_root: ./data/mini_brats
patch_size: [32, 32, 32]
num_levels: 4
batch_size: 1
epochs: 2
base_channels: 4
learning_rate: 0.0005
synthetic_if_empty: false
max_cases: 1
```

重要说明：

- `synthetic_if_empty: false` 已关闭；
- 如果 mini 数据不存在或格式不对，会直接报错；
- 不会再偷偷使用合成数据；
- 本地训练只使用 `src/data/mini_brats` 中的小样本。

---

## 4. 数据读取实现

实现文件：

```text
src/datasets/brats_dataset.py
```

主要功能：

1. 自动发现 HDF5 切片文件；
2. 根据 `volume_X_slice_Y.h5` 聚合同一病例；
3. 按 slice 编号排序；
4. 选取中心连续切片构造 3D patch；
5. 将 `image: (H, W, 4)` 堆叠为 `(D, H, W, 4)`；
6. 将 `mask: (H, W, 3)` 转为 4 类 one-hot 标签；
7. 支持中心裁剪或补零到 `patch_size`；
8. 保留对 `.nii`、`.nii.gz`、`.npy`、`.npz` 常见 BraTS 数据布局的支持。

当前 mini 数据读取验证：

```text
root E:\srt2026\src\data\mini_brats
cases 1
first volume_1 40
batch image shape: (1, 32, 32, 32, 4)
batch label shape: (1, 32, 32, 32, 4)
```

---

## 5. 模型实现说明

模型入口：

```text
src/models/hts_net.py
```

辅助模块：

```text
src/models/blocks.py
src/models/mgm.py
src/models/cmfm.py
```

### 5.1 是否是师生模型

是。

但这篇论文中的“师生”不是传统的两个独立模型：

```text
Teacher network -> Student network
```

而是模态之间的教师-学生关系。

论文中的教师模态和学生模态为：

```text
教师模态: Flair, T1c
学生模态: T2, T1
```

对应关系：

```text
Flair -> T2
T1c  -> T1
```

因此当前实现采用四个独立编码器：

```text
Flair encoder
T2 encoder
T1 encoder
T1c encoder
```

再通过 MGM 模块实现教师模态对学生模态的特征指导。

### 5.2 MGM 实现

实现文件：

```text
src/models/mgm.py
```

对应论文中的 Modality Guidance Module。

当前实现包含：

- `modality_enhancement_module`
- `modality_fusion_module`
- `modality_guidance_module`

逻辑为：

```text
Flair 经 MEM 增强后指导 T2
T1c 经 MEM 增强后指导 T1
```

### 5.3 CMFM 实现

实现文件：

```text
src/models/cmfm.py
```

对应论文中的 Cross-Modal Fusion Module。

当前实现根据四个模态特征和可选上采样特征构造上下文，通过逐模态权重进行跨模态融合。

### 5.4 编码器和解码器

实现文件：

```text
src/models/blocks.py
```

包含：

- 3D convolution；
- Instance Normalization；
- LeakyReLU；
- dilated convolution residual block；
- stride=2 下采样；
- UpSampling3D 上采样；
- deep supervision segmentation heads。

### 5.5 Instance Normalization

论文 Table 1 中使用 Instance Normalization，因此没有使用 Batch Normalization。

当前在 `blocks.py` 中实现了自定义：

```python
class InstanceNormalization(layers.Layer):
    ...
```

同时已通过 Keras serializable 注册，方便模型保存和加载。

### 5.6 模型输入输出

在 `srt` 环境中验证：

```text
model name: HTSNet
input shape:  (None, 32, 32, 32, 4)
output shape: (None, 32, 32, 32, 4)
params: 795040
```

输出 4 类分割概率：

```text
background + 3 foreground classes
```

---

## 6. 损失函数和指标

### 6.1 损失函数

实现文件：

```text
src/losses/dice_loss.py
```

包含：

- `soft_dice_loss`
- `dice_ce_loss`

训练时使用：

```text
Dice loss + categorical cross entropy
```

### 6.2 指标

实现文件：

```text
src/utils/metrics.py
```

包含：

- `dice_score`
- `region_dice`
- `hd95_score`

评估区域：

```text
WT: Whole Tumor
TC: Tumor Core
ET: Enhancing Tumor
```

输出列：

```text
WT_DSC
WT_HD95
TC_DSC
TC_HD95
ET_DSC
ET_HD95
```

---

## 7. 训练和测试入口

### 7.1 训练

入口文件：

```text
src/train.py
```

执行命令：

```bash
cd E:\srt2026\src
conda run -n srt python train.py --config configs/local_cpu.yaml
```

当前本地训练使用：

- CPU；
- mini HDF5 数据；
- patch size `32 x 32 x 32`；
- `num_levels = 4`；
- `base_channels = 4`；
- `epochs = 2`；
- learning rate `0.0005`；
- Adam；
- ReduceLROnPlateau；
- EarlyStopping；
- ModelCheckpoint。

训练输出 checkpoint：

```text
src/checkpoints/best_model.keras
src/checkpoints/last_model.keras
src/checkpoints/training_log.csv
```

### 7.2 测试

入口文件：

```text
src/test.py
```

执行命令：

```bash
cd E:\srt2026\src
conda run -n srt python test.py --config configs/local_cpu.yaml --checkpoint checkpoints/best_model.keras
```

输出文件：

```text
src/results/results.csv
```

---

## 8. 已完成验证

### 8.1 TensorFlow 环境

用户指定的 conda 环境：

```text
conda env: srt
TensorFlow: 2.21.0
devices: CPU
```

Windows 原生 TensorFlow 2.21 不使用 NVIDIA GPU，这符合本地 CPU smoke test 的定位。

### 8.2 语法检查

已执行：

```bash
conda run -n srt python -m compileall .
```

结果：

```text
全部源码通过，无基础语法错误。
```

### 8.3 模型构建检查

已执行模型 import 和 build：

```text
HTSNet
input:  (None, 32, 32, 32, 4)
output: (None, 32, 32, 32, 4)
params: 795040
```

### 8.4 mini 数据训练

已执行：

```bash
conda run -n srt python train.py --config configs/local_cpu.yaml
```

关键输出：

```text
Discovered 1 real cases. Synthetic mode: False
Epoch 1/2
loss: 3.5493
val_loss: 2.5641

Epoch 2/2
loss: 2.5641
val_loss: 2.0682
```

说明：

- 使用的是真实 mini 数据；
- 没有使用 synthetic；
- 训练流程跑通；
- checkpoint 保存成功。

### 8.5 评估脚本

已执行：

```bash
conda run -n srt python test.py --config configs/local_cpu.yaml --checkpoint checkpoints/best_model.keras
```

输出：

```text
Saved results to E:\srt2026\src\results\results.csv
WT_DSC: 0.8755
WT_HD95: 4.3589
TC_DSC: 0.5253
TC_HD95: 17.2337
ET_DSC: 0.4105
ET_HD95: 16.7631
```

说明：

这些指标只是 mini 数据 smoke test 结果，不是正式论文复现结果。

---

## 9. 与论文和方案的对应关系

当前实现已覆盖论文和方案中的主要工程要点：

| 论文/方案要求 | 当前实现 |
|---|---|
| TensorFlow 2.x + tf.keras | 已实现 |
| 四个 MRI 模态输入 | 已实现，输入通道为 4 |
| 四个独立编码器 | 已实现 |
| Instance Normalization | 已实现 |
| LeakyReLU | 已实现 |
| dilated convolution residual block | 已实现 |
| stride=2 下采样 | 已实现 |
| MGM | 已实现工程化版本 |
| Flair -> T2 | 已实现 |
| T1c -> T1 | 已实现 |
| CMFM | 已实现工程化版本 |
| Deep supervision | 已实现 |
| Dice loss | 已实现 |
| Adam 优化器 | 已实现 |
| 初始学习率 0.0005 | 已配置 |
| ReduceLROnPlateau | 已实现 |
| EarlyStopping patience=50 | 已实现 |
| DSC / HD95 指标 | 已实现 |
| local_cpu / autodl_gpu 配置 | 已实现 |

需要说明：

当前 MGM 和 CMFM 是按照论文思想实现的稳定 Keras 工程版本，并非论文官方源码的逐公式完全等价复刻。当前阶段重点是搭建可运行、可迁移、可逐步细化的复现工程。

---

## 10. 当前结果表格说明

`src/results/results.csv` 是 `test.py` 生成的评估结果表。

示例列：

```text
case
WT_DSC
WT_HD95
TC_DSC
TC_HD95
ET_DSC
ET_HD95
```

含义：

- `WT_DSC`: Whole Tumor Dice，越接近 1 越好；
- `WT_HD95`: Whole Tumor 95% Hausdorff Distance，越小越好；
- `TC_DSC`: Tumor Core Dice；
- `TC_HD95`: Tumor Core HD95；
- `ET_DSC`: Enhancing Tumor Dice；
- `ET_HD95`: Enhancing Tumor HD95。

当前只有一个 mini volume，因此表格只有一行：

```text
batch0_item0
```

---

## 11. 如何运行本项目

以下命令默认在 Windows 本地使用 `conda` 环境 `srt`。

### 11.1 进入项目源码目录

```powershell
cd E:\srt2026\src
```

后续所有命令都建议在 `src` 目录下执行。

### 11.2 确认 conda 环境

```powershell
conda activate srt
```

也可以不手动激活，直接使用：

```powershell
conda run -n srt python ...
```

检查 TensorFlow：

```powershell
conda run -n srt python -c "import tensorflow as tf; print(tf.__version__); print(tf.config.list_physical_devices())"
```

当前已验证：

```text
TensorFlow 2.21.0
CPU 可用
```

Windows 原生 TensorFlow 2.11 及以上通常不会使用 NVIDIA GPU，本地阶段使用 CPU 是正常的。

### 11.3 安装依赖

如果 `srt` 环境已经装好依赖，可以跳过。

否则在 `src` 目录下执行：

```powershell
conda run -n srt pip install -r requirements.txt
```

或先激活环境：

```powershell
conda activate srt
pip install -r requirements.txt
```

### 11.4 准备 mini 数据

当前 mini 数据已经准备好，位置为：

```text
src/data/mini_brats/
```

当前包含：

```text
volume_1_slice_48.h5
...
volume_1_slice_87.h5
```

共 40 张连续切片。

如果以后需要重新准备 mini 数据，可以从完整数据目录复制一段切片：

```powershell
$src = "E:\srt2026\data\archive\BraTS2020_training_data\content\data"
$dst = "E:\srt2026\src\data\mini_brats"
New-Item -ItemType Directory -Force -Path $dst
Remove-Item -LiteralPath (Get-ChildItem -LiteralPath $dst -Filter "*.h5").FullName -Force
48..87 | ForEach-Object {
    Copy-Item -LiteralPath (Join-Path $src ("volume_1_slice_$_.h5")) -Destination $dst -Force
}
```

### 11.5 检查源码是否有语法错误

```powershell
conda run -n srt python -m compileall .
```

如果输出只显示 `Listing` / `Compiling`，没有 traceback，就说明基础语法检查通过。

### 11.6 检查数据读取

```powershell
conda run -n srt python -c "from utils.config import load_config, project_path; from datasets.brats_dataset import discover_cases, make_dataset; cfg=load_config('configs/local_cpu.yaml'); root=project_path(cfg,cfg['data_root']); cases=discover_cases(root,cfg['modalities']); print(root); print(len(cases), cases[0].case_id, len(cases[0].h5_slices)); train,val,_=make_dataset(root,cfg['patch_size'],cfg['modalities'],cfg['num_classes'],cfg['batch_size'],cfg['validation_split'],False,cfg['synthetic_if_empty'],cfg['synthetic_cases'],cfg.get('max_cases')); x,y=next(iter(train)); print(x.shape, y.shape)"
```

正常结果类似：

```text
E:\srt2026\src\data\mini_brats
1 volume_1 40
(1, 32, 32, 32, 4) (1, 32, 32, 32, 4)
```

### 11.7 本地 CPU 训练

执行：

```powershell
conda run -n srt python train.py --config configs/local_cpu.yaml
```

当前 `local_cpu.yaml` 使用：

```yaml
data_root: ./data/mini_brats
patch_size: [32, 32, 32]
num_levels: 4
base_channels: 4
batch_size: 1
epochs: 2
synthetic_if_empty: false
```

训练成功后会生成：

```text
src/checkpoints/best_model.keras
src/checkpoints/last_model.keras
src/checkpoints/training_log.csv
```

如果日志中出现：

```text
Discovered 1 real cases. Synthetic mode: False
```

说明使用的是真实 mini 数据，不是 synthetic 数据。

### 11.8 本地测试与生成指标表

训练完成后执行：

```powershell
conda run -n srt python test.py --config configs/local_cpu.yaml --checkpoint checkpoints/best_model.keras
```

输出文件：

```text
src/results/results.csv
```

该表包含：

```text
case
WT_DSC
WT_HD95
TC_DSC
TC_HD95
ET_DSC
ET_HD95
```

其中：

- `DSC` 越接近 1 越好；
- `HD95` 越小越好。

### 11.9 单病例推理

当前 `infer.py` 更适合传统 BraTS 病例文件夹格式，即一个病例目录中包含四个模态文件，例如：

```text
case_dir/
├── xxx_flair.nii.gz
├── xxx_t2.nii.gz
├── xxx_t1.nii.gz
└── xxx_t1ce.nii.gz
```

执行示例：

```powershell
conda run -n srt python infer.py --config configs/local_cpu.yaml --checkpoint checkpoints/best_model.keras --case_dir E:\path\to\case
```

输出默认保存到：

```text
src/results/
```

注意：当前 mini 数据是 HDF5 切片格式，主要用于 `train.py` 和 `test.py` 的本地流程验证；如需对 HDF5 volume 单独推理，后续可以再扩展一个 `infer_h5.py`。

### 11.10 AutoDL GPU 训练

迁移到 AutoDL 后，建议仍然进入 `src` 目录：

```bash
cd /path/to/project/src
```

安装依赖：

```bash
pip install -r requirements.txt
```

确认配置：

```text
configs/autodl_gpu.yaml
```

关键参数：

```yaml
device: gpu
data_root: /root/autodl-tmp/BraTS
patch_size: [128, 128, 128]
num_levels: 6
batch_size: 1
epochs: 100
base_channels: 8
learning_rate: 0.0005
augmentation: true
synthetic_if_empty: false
```

开始训练：

```bash
python train.py --config configs/autodl_gpu.yaml
```

测试：

```bash
python test.py --config configs/autodl_gpu.yaml --checkpoint checkpoints/best_model.keras
```

### 11.11 常见问题

#### 1. 为什么本地没有 GPU？

Windows 原生 TensorFlow 2.11 及以上通常不支持 NVIDIA CUDA GPU。当前本地阶段只用于 CPU smoke test，正式训练应放到 AutoDL。

#### 2. 为什么 `results.csv` 只有一行？

因为当前 mini 数据只复制了 `volume_1` 的 40 张切片，loader 将其聚合为一个 3D volume，所以测试结果只有一个样本：

```text
batch0_item0
```

#### 3. 为什么结果不能当作正式论文复现结果？

当前只训练了 2 个 epoch，而且只用了一个 mini volume。它只能证明代码流程、模型结构、checkpoint 和评估脚本能跑通。正式复现需要完整数据、更多 epoch 和 GPU 训练。

#### 4. 如果想增加本地 mini 数据怎么办？

可以从完整数据目录复制更多 volume 的肿瘤切片到 `src/data/mini_brats`。建议每个 volume 复制一段连续切片，并保证 mask 中有前景区域。

---

## 12. 后续建议

### 12.1 本地阶段

继续使用：

```text
src/data/mini_brats
```

做代码调试，重点检查：

1. 数据读取；
2. shape 是否正确；
3. loss 是否下降；
4. checkpoint 是否能保存和加载；
5. test.py 是否能稳定输出结果。

### 12.2 扩大 mini 数据

可以从根目录完整数据中再复制更多 volume 到：

```text
src/data/mini_brats
```

例如：

```text
volume_1
volume_2
volume_3
```

这样验证集就不再和训练集共用同一个 volume。

### 12.3 AutoDL 阶段

迁移到 AutoDL 后使用：

```bash
python train.py --config configs/autodl_gpu.yaml
```

AutoDL 配置中建议使用：

```yaml
patch_size: [128, 128, 128]
num_levels: 6
base_channels: 8
epochs: 100
```

这更接近论文 Table 1 和实验设置。

---

## 13. 重要结论

当前项目已经完成：

1. 工程目录搭建；
2. TensorFlow / tf.keras 模型实现；
3. 师生模态指导机制实现；
4. 跨模态融合机制实现；
5. HDF5 BraTS 切片数据读取；
6. mini 数据复制和筛选；
7. 训练流程验证；
8. checkpoint 保存与加载验证；
9. DSC / HD95 评估表生成。

当前结果证明项目流程已跑通，但还不是正式论文复现性能。正式复现仍需完整数据、更多训练 epoch、AutoDL GPU 环境以及更严格的实验对比。
