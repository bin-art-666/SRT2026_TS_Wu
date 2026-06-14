# 论文复现环境方案整理（含原论文依据标注）

> 说明：文中带有 `[^论文-x]` 的位置，表示该方案直接参考了原论文中的实验设置、模型结构或消融实验描述；未加论文脚注的部分，主要是根据当前本机条件和迁移到 AutoDL 的工程实践安排。

## 1. 当前复现目标

本次论文复现的目标不是一开始就在本地完整训练出论文中的全部实验结果，而是采用分阶段策略：

```text
本地 Windows 原生环境：
先跑通小数据集、小 patch、模型前向传播和训练流程

AutoDL Linux GPU 环境：
迁移同一套代码，使用 GPU 进行更正式的训练实验
```

因此，本地电脑主要承担 **代码调试、流程验证、结构复现** 的任务；AutoDL 主要承担 **GPU 训练、较大数据实验、结果验证** 的任务。该分阶段策略主要是因为原论文实验是在 RTX 4090 24GB 上完成，而本地设备没有 NVIDIA 独立显卡，计算条件与原论文存在明显差异。[^论文-实验设置]

---

## 2. 论文原始实现框架

论文实验设置中说明，分割网络使用 **Keras** 实现，并在 **NVIDIA GeForce RTX 4090 24GB** 上训练。论文还提到数据预处理包括：[^论文-实验设置]

- BraTS 2018、2019、2020 数据集；[^论文-数据集]
- 每个病例包含 Flair、T2、T1、T1c 四个 MRI 模态；[^论文-数据集]
- 图像被裁剪并 resize 到 `128 × 128 × 128`；[^论文-预处理]
- 使用 N4ITK 进行偏置场校正；[^论文-预处理]
- 进行强度归一化；[^论文-预处理]
- 使用 Adam 优化器；[^论文-训练参数]
- 初始学习率为 `0.0005`；[^论文-训练参数]
- 验证集 50 个 epoch 不提升时 early stopping。[^论文-训练参数]

因此，为了贴近论文原实现，本项目采用：[^论文-实验设置]

```text
TensorFlow 2.x + tf.keras
```

而不是 PyTorch。

---

## 3. 为什么不用 PyTorch

PyTorch 当然也可以复现这篇论文的模型思想，但它不是论文中明确使用的框架；原论文明确说明网络实现框架为 Keras。[^论文-实验设置]

本次复现希望尽量保持和论文描述一致，因此统一采用 TensorFlow / tf.keras。这样在后续写复现报告时，可以更自然地说明：

```text
本文基于 TensorFlow 2.x 的 tf.keras 对论文中的 Keras 网络结构进行复现。
```

所以本项目不采用 PyTorch，避免出现“论文用 Keras，复现用 PyTorch”的框架差异。

---

## 4. Python 版本选择

> 注意：原论文只说明使用 Keras 实现，并未给出 Python 具体版本；这里选择 Python 3.10 是为了兼顾 TensorFlow、医学图像处理库、本地 Windows 和 AutoDL Linux 的工程兼容性。

推荐使用：

```text
Python 3.10
```

原因：

1. TensorFlow 2.x 对 Python 3.10 支持较稳定；
2. 医学图像处理相关库，如 `SimpleITK`、`nibabel`、`scikit-image` 等兼容性较好；
3. 不建议使用过新的 Python 版本，避免依赖库安装和兼容性问题；
4. 本地 Windows 和 AutoDL Linux 都可以统一使用 Python 3.10，方便迁移。

---

## 5. 本地 Windows 环境方案

本地电脑配置：

```text
华为 MateBook 14 Ultra 轻薄本
32GB 运行内存
无 NVIDIA 独立显卡
```

因此本地不进行 GPU 训练，只用于 CPU 跑通小规模实验。

### 5.1 创建 conda 环境

建议在 Windows 中打开 **Anaconda Prompt**，执行：

```bash
conda create -n srt python=3.10 -y
conda activate srt
```

### 5.2 安装依赖

```bash
pip install tensorflow numpy scipy scikit-image SimpleITK nibabel medpy tqdm matplotlib pandas pyyaml
```

### 5.3 测试 TensorFlow 是否安装成功

```bash
python -c "import tensorflow as tf; print(tf.__version__); print(tf.config.list_physical_devices())"
```

由于本地电脑没有 NVIDIA 显卡，所以看不到 GPU 是正常的。本地只需要确认 TensorFlow 能正常导入、CPU 能运行即可。

---

## 6. AutoDL 环境方案

AutoDL 上建议选择 Linux + NVIDIA GPU 的镜像。这样更接近原论文使用 NVIDIA RTX 4090 24GB 进行训练的条件。[^论文-实验设置]

推荐环境：

```text
Linux
Python 3.10
TensorFlow 2.x GPU
CUDA / cuDNN 由 AutoDL 镜像提供
```

迁移到 AutoDL 后，仍然使用同一套项目代码，只修改配置文件中的参数，例如：

```text
data_root
patch_size
batch_size
epochs
device
```

不建议在代码中写死 Windows 路径或 Linux 路径。

---

## 7. 本地和 AutoDL 的分工

| 环境 | 作用 | 数据规模 | patch size | num_levels | batch size | 目标 |
|---|---|---:|---:|---:|---:|---|
| Windows 本地 | CPU 跑通流程 | 少量样本 | 32³ 或 64³ | 3 或 4 | 1 | 验证代码能运行 |
| AutoDL | GPU 正式训练 | 较多样本 | 尽量接近 128³ | 6 | 1 或更大 | 跑实验结果 |

本地不要追求完整训练结果，因为论文原实验使用的是 RTX 4090 24GB，并且使用 `128 × 128 × 128` 的 3D 输入；而本地没有独立 NVIDIA 显卡，完整训练 3D 医学图像分割模型会非常慢。[^论文-预处理][^论文-实验设置]

---

## 8. 项目结构建议

为了保证本地和 AutoDL 之间迁移方便，建议项目结构保持统一：

```text
paper_reproduce/
│
├── configs/
│   ├── local_cpu.yaml
│   └── autodl_gpu.yaml
│
├── data/
│   └── mini_brats/
│
├── datasets/
│   └── brats_dataset.py
│
├── models/
│   ├── blocks.py
│   ├── mgm.py
│   ├── cmfm.py
│   └── hts_net.py
│
├── losses/
│   └── dice_loss.py
│
├── utils/
│   ├── metrics.py
│   ├── seed.py
│   └── io.py
│
├── train.py
├── test.py
├── infer.py
├── requirements.txt
└── README.md
```

其中：

- `configs/`：存放本地和 AutoDL 的不同配置；
- `datasets/`：数据读取、预处理和可选在线数据增强；
- `models/`：论文模型结构，包括 MGM、MEM、MFM、CMFM；[^论文-网络结构][^论文-MGM][^论文-CMFM]
- `losses/`：Dice loss 等损失函数；[^论文-DiceLoss]
- `utils/`：指标计算、随机种子、文件读取等工具；
- `train.py`：训练入口；
- `test.py`：测试入口，用于在验证集/测试集上计算 DSC、HD95 等指标；[^论文-指标]
- `infer.py`：推理入口，用于保存单病例预测结果或可视化结果。

---

## 9. 配置文件建议

### 9.1 本地 CPU 配置：`configs/local_cpu.yaml`

```yaml
device: cpu
data_root: ./data/mini_brats
patch_size: [32, 32, 32]
num_levels: 4          # 本地小 patch 测试时降低网络深度，避免下采样后特征图过小
batch_size: 1
epochs: 2
base_channels: 4       # 第一层通道数；后续按 2 倍递增为 4、8、16、32
learning_rate: 0.0005  # 对齐原论文初始学习率
num_workers: 0
augmentation: false    # 本地 smoke test 先关闭增强，减少调试干扰
metrics: [dsc, hd95]
```

### 9.2 AutoDL GPU 配置：`configs/autodl_gpu.yaml`

```yaml
device: gpu
data_root: /root/autodl-tmp/BraTS
patch_size: [128, 128, 128]  # 对齐原论文预处理后的输入尺寸
num_levels: 6                # 对齐论文 Table 1 的完整 6 个 Level
batch_size: 1
epochs: 100
base_channels: 8             # 第一层通道数；完整模型应递增为 8、16、32、64、128、256
learning_rate: 0.0005        # 对齐原论文初始学习率
num_workers: 4
augmentation: true           # 正式训练时可开启在线增强
metrics: [dsc, hd95]         # 对齐论文 DSC 和 95% HD 评价指标
```

这样本地和 AutoDL 只需要切换配置文件，不需要改模型代码。其中 AutoDL 配置中的 `patch_size: [128, 128, 128]`、`num_levels: 6`、`base_channels: 8` 和 `learning_rate: 0.0005` 分别对应原论文的数据预处理尺寸、编码器层级数量、编码器 Level 1 的第一层通道数和初始学习率设置。[^论文-预处理][^论文-网络表][^论文-训练参数] 这里的 `base_channels` 必须在代码中被解释为**第一层通道数**，后续各 Level 按 2 倍递增；不能把它误写成其他比例因子，否则会导致通道数与 Table 1 不一致。

### 9.3 关于 `num_levels` 的关键补充

这里特别增加 `num_levels` 参数，是为了避免本地小 patch 测试时出现 **输入尺寸与下采样层数不匹配** 的问题。

原论文 Table 1 中，编码器从 Level 1 到 Level 6 的特征图尺寸依次为：[^论文-网络表]

```text
128³ → 64³ → 32³ → 16³ → 8³ → 4³
```

这说明完整模型默认对应 `128 × 128 × 128` 输入，并最终得到 `4 × 4 × 4` 的深层特征。若本地直接用 `32³` 或 `64³` 的 patch，但仍强行保留完整 6 个 Level，特征图会过度下采样：

```text
32³ + 6 个 Level：特征图会被压得过小，容易在 build 或 forward 阶段出现维度错误
64³ + 6 个 Level：最深层特征可能接近 1³，部分卷积、归一化或融合操作不稳定
```

因此，本项目不改变整体代码组织结构，只在模型初始化时增加一个 `num_levels` 配置项：

```text
本地测试：num_levels = 3 或 4
AutoDL 正式训练：num_levels = 6
```

这样做的好处是：

1. 本地仍然可以使用小 patch 快速跑通；
2. AutoDL 上仍然可以恢复为论文完整 6 个 Level；
3. 模型代码只需要根据 `num_levels` 循环构建对应层级，不需要维护两套网络结构；
4. 复现报告中可以说明这是受本地计算资源限制而做的轻量化验证设置，不影响后续完整模型迁移。

不建议通过强行 `padding='same'` 或让特征图尺寸降到极小来“硬跑”，因为这容易引入隐蔽的 shape 问题，也不利于后续迁移到 AutoDL。

---

## 10. 代码编写注意事项

### 10.1 统一使用 tf.keras

代码中建议统一写：

```python
import tensorflow as tf
from tensorflow import keras
```

不建议写：

```python
import keras
```

也不要引入：

```python
import torch
```

### 10.2 路径不要写死

不要写：

```python
data_path = "D:\\dataset\\BraTS"
```

也不要写：

```python
data_path = "/root/autodl-tmp/BraTS"
```

建议使用配置文件和 `pathlib`：

```python
from pathlib import Path

data_root = Path(cfg["data_root"])
```

这样 Windows 和 Linux 都能适配。

### 10.3 本地先跑小 patch，但必须同步降低网络深度

论文预处理后的输入尺寸为：[^论文-预处理]

```text
128 × 128 × 128
```

论文 Table 1 对应的完整网络是 6 个 Level，输出尺寸最终到 `4 × 4 × 4`。[^论文-网络表] 因此，本地如果使用 `32 × 32 × 32` 或 `64 × 64 × 64` 进行 smoke test，不应继续使用完整 6 个 Level，而应在配置文件中同步降低网络深度：

```yaml
# local_cpu.yaml
patch_size: [32, 32, 32]
num_levels: 4
```

或者：

```yaml
# local_cpu.yaml
patch_size: [64, 64, 64]
num_levels: 4
```

等流程跑通后，再在 AutoDL 上恢复到更接近论文的尺寸和深度：

```yaml
# autodl_gpu.yaml
patch_size: [128, 128, 128]
num_levels: 6
```

### 10.4 其他实现细节核对

| 项目 | 实现建议 | 原论文依据 |
|---|---|---|
| 通道数设计 | `base_channels=8` 时，完整 6 层通道数为 8、16、32、64、128、256；本地可用 `base_channels=4` 降低计算量 | Table 1 给出 Level 1 到 Level 6 的通道数 |
| 归一化 | 原论文使用 Instance Normalization，不应替换为 Batch Normalization | Table 1 中卷积块均标注 IN |
| InstanceNormalization 实现 | `tf.keras` 版本不同，未必都内置 `layers.InstanceNormalization`；建议在 `models/blocks.py` 中统一封装 `InstanceNormalization`，必要时自定义实现，避免本地和 AutoDL 行为不一致 | Table 1 要求 IN |
| Dice Loss | `losses/dice_loss.py` 中实现标准 Dice loss | 原论文 Eq. (1) |
| Early Stopping | 后续在 `train.py` 中加入 EarlyStopping，`patience=50` | 原论文第 4.1 节 |
| 学习率调整 | 可加入 ReduceLROnPlateau，每 10 个 epoch 验证 loss 无提升时学习率减半 | 原论文第 4.1 节 |
| 数据预处理 | N4ITK 偏置场校正和强度归一化可以用 `SimpleITK` 等工具实现；本地 smoke test 阶段可先用已裁剪/少量样本跑通流程 | 原论文第 4.1 节 |


### 10.5 `base_channels` 的含义必须固定为“第一层通道数”

`base_channels` 不建议写成含义模糊的“通道基数”。在本项目中，它应明确表示 **Level 1 的输出通道数**。

当 `base_channels=8` 且 `num_levels=6` 时，完整模型的编码器通道应为：

```text
8 → 16 → 32 → 64 → 128 → 256
```

这与论文 Table 1 中 Level 1 到 Level 6 的通道数一致。[^论文-网络表]

本地 CPU 测试时，`base_channels=4` 只是为了降低计算量，对应轻量通道为：

```text
4 → 8 → 16 → 32
```

这属于本地 smoke test 的轻量化设置，不应被写入最终“完整复现模型”的配置中。

### 10.6 下采样层的位置要与论文结构保持一致

`num_levels` 的设计需要配合正确的下采样位置。论文 Table 1 中每个 Level 的主体卷积是 `Conv 3×3×3`、`DConv 3×3×3` 等特征提取操作；论文第 3.2 节说明，编码器路径中的下采样由一个单独的 `stride=2` 卷积块完成。[^论文-网络结构][^论文-网络表]

因此，代码实现时不要在同一个 Level 内部意外做多次下采样。以本地 `patch_size=[32,32,32]`、`num_levels=4` 为例，合理的尺寸变化应为：

```text
32³ → 16³ → 8³ → 4³
```

而不是在每个 Level 内部又额外下采样，导致尺寸过早变成 `1³` 或更小。

### 10.7 Instance Normalization 建议统一封装

原论文 Table 1 中卷积块明确使用 Instance Normalization（IN），不是 Batch Normalization。[^论文-网络表] 但在不同 TensorFlow / Keras 版本中，`InstanceNormalization` 的位置可能不同：有的环境可通过扩展包获得，有的需要自定义实现。

建议在 `models/blocks.py` 中统一写一个封装函数，例如：

```python
# models/blocks.py

def instance_norm(x, name=None):
    """统一封装 Instance Normalization，避免本地和 AutoDL 环境不一致。"""
    # 优先使用可用的 InstanceNormalization；若环境不支持，再替换为自定义实现。
    pass
```

这样模型其他部分只调用 `instance_norm(x)`，不在各模块中分散处理版本兼容问题。

### 10.8 CMFM 的输入通道数要单独检查

CMFM 是本项目中最容易出现 shape 错误的模块之一。论文第 3.4 节说明，在最低网络层，输入特征由四个 MRI 模态组成，因此通道维度是 `4C`；在更高解码层，还会拼接一个上采样特征，因此输入变为 `5C`。[^论文-CMFM]

实现时要注意：

```text
最低层 CMFM 输入：4 个模态特征 → 4C
高层 CMFM 输入：4 个模态特征 + 上采样特征 → 5C
CMFM 输出：拼接多个跨模态融合结果，通道数会发生变化
```

所以 `cmfm.py` 中不要把输入通道数写死，应根据当前 Level 的 `C` 和是否存在 `f_up` 动态构建卷积层。尤其是在 `num_levels` 可变后，本地轻量模型和 AutoDL 完整模型会经过不同数量的 Level，更需要保证 CMFM 对 shape 的处理是自适应的。

### 10.9 模态命名统一使用 `T1c`

原论文统一使用 `T1c` 表示增强 T1 加权图像，而不是 `T1C`、`t1ce`、`T1CE` 等混合写法。[^论文-数据集][^论文-模态配对] 为了避免数据读取、日志记录和模型模块命名混乱，本项目文档和代码变量建议统一使用：

```text
Flair
T2
T1
T1c
```

实际 BraTS 文件名中可能出现 `t1ce` 等命名，建议只在 `datasets/brats_dataset.py` 中做一次映射，例如：

```python
MODALITY_MAP = {
    "flair": "Flair",
    "t2": "T2",
    "t1": "T1",
    "t1ce": "T1c",
}
```

模型内部和配置文件中统一使用 `T1c`。

### 10.10 `test.py` 与评价指标要提前规划

原论文评价指标为 Dice Similarity Coefficient（DSC）和 95% Hausdorff Distance（HD）。[^论文-指标] 因此 `test.py` 不能只输出 loss，还应至少完成以下任务：

```text
1. 加载训练好的 checkpoint；
2. 遍历验证集或测试集；
3. 对每个病例输出 WT、TC、ET 三类区域的 DSC 和 HD95；
4. 统计所有病例的平均值；
5. 保存 csv 或 json 格式的评估结果，便于和论文 Table 5–7 对比。
```

HD95 的实现建议优先使用 `SimpleITK` 或成熟医学图像评估函数，避免自己手写边界距离时出现体素间距、空标签、连通域处理等细节偏差。

建议在 `utils/metrics.py` 中预留：

```python
def dice_score(pred, gt, label):
    pass


def hd95_score(pred, gt, spacing=None, label=None):
    pass
```

并在 `test.py` 中统一调用。

### 10.11 数据增强作为正式训练阶段的可选项

原论文第 4.1 节明确写了裁剪、resize、N4ITK 偏置场校正和强度归一化，但没有详细展开在线数据增强策略。[^论文-预处理] 因此，数据增强可以作为本复现工程中的**可选训练增强项**，不要写成“论文明确使用”。

AutoDL 正式训练阶段可以考虑加入轻量 3D 增强，例如：

```text
随机左右翻转
随机前后翻转
轻微随机旋转
随机强度扰动
随机裁剪 patch
```

本地 smoke test 阶段建议先关闭增强，保证数据读取、shape、loss 和模型结构调试更直接。等主流程稳定后，再在 AutoDL 配置中开启 `augmentation: true`。

---

## 11. 推荐复现步骤

### 第一步：本地跑通最小流程

目标：确认环境、数据读取、模型前向传播、loss 计算正常。

```bash
python train.py --config configs/local_cpu.yaml
```

本地只需要跑 1 到 2 个 epoch，不追求效果。此阶段重点确认 `patch_size` 与 `num_levels` 匹配，避免模型因特征图下采样过度而报错。

### 第二步：实现 baseline 3D U-Net

先实现普通 3D U-Net，确认基本分割流程正确。

### 第三步：加入 Deep Supervision

对应论文中的网络结构与消融实验设置。原论文在解码路径中使用 deep supervision，并在消融实验中比较 Baseline、Baseline+DS、Baseline+DS+MGM、Baseline+DS+MGM+CMFM。[^论文-网络结构][^论文-消融]

### 第四步：加入 MGM

MGM 包括：[^论文-MGM]

```text
MEM：Modality Enhancement Module
MFM：Modality Fusion Module
```

教师模态和学生模态关系为：[^论文-模态配对]

```text
Flair → T2
T1c → T1
```

### 第五步：加入 CMFM

CMFM 用于跨模态自适应融合，进一步整合四个模态的互补信息。原论文将 CMFM 放在解码路径中，用于动态融合不同模态特征。[^论文-CMFM]

### 第六步：迁移到 AutoDL

在 AutoDL 上执行：

```bash
conda create -n brats_tf python=3.10 -y
conda activate brats_tf
pip install -r requirements.txt
python train.py --config configs/autodl_gpu.yaml
```

### 第七步：运行测试脚本并生成指标表

训练完成后，使用 `test.py` 统一生成评估结果：

```bash
python test.py --config configs/autodl_gpu.yaml --checkpoint checkpoints/best_model.h5
```

测试脚本建议输出：

```text
WT / TC / ET 的 DSC
WT / TC / ET 的 HD95
Mean DSC
Mean HD95
per-case 结果文件 results.csv
```

这一步是后续与论文 Table 5、Table 6、Table 7 进行结果对比的基础。[^论文-指标]

---

## 12. 最终推荐方案总结

最终采用的技术路线为：

```text
框架：TensorFlow 2.x + tf.keras（对应原论文 Keras 实现）
Python：3.10
本地系统：Windows 原生
本地任务：CPU 跑通小数据、小 patch
正式训练：AutoDL Linux GPU（尽量接近原论文 GPU 训练条件）
迁移方式：同一套代码，只切换 config
评估方式：test.py 统一输出 DSC 和 HD95
```

不使用 PyTorch，不使用 WSL。

---

## 13. 为什么使用 Windows 原生，而不用 WSL

本项目本地阶段选择 **Windows 原生环境**，不使用 WSL，主要有以下原因：

### 13.1 本地没有 NVIDIA 显卡，不需要 WSL 来跑 GPU

WSL2 对深度学习环境最大的价值，通常是让 Windows 用户更方便地使用 Linux 生态和 NVIDIA GPU 加速。

但当前本地设备没有 NVIDIA 独立显卡，因此本地阶段不会使用 CUDA GPU。既然本地只做 CPU 小规模验证，就没有必要为了 GPU 支持去配置 WSL。

### 13.2 本地任务只是跑通流程，不是正式训练

本地 Windows 阶段的目标是：

```text
跑通数据读取
跑通模型 forward
跑通 loss 计算
跑通一两个 epoch 的小规模训练
```

这些任务在 Windows 原生环境下完全可以完成，不需要 Linux 环境。

### 13.3 避免增加额外学习和配置成本

使用 WSL 需要额外理解：

```text
Linux 文件系统
Windows 与 WSL 的路径映射
WSL 中 conda 的使用
WSL 与 VS Code 的连接
数据集在 /mnt/c 和 Linux 主目录之间的性能差异
```

当前复现重点是论文模型和实验流程，而不是环境折腾。使用 Windows 原生环境可以减少不必要的配置成本。

### 13.4 正式训练会放到 AutoDL 的 Linux GPU 环境

后续真正需要 GPU 训练时，会迁移到 AutoDL。AutoDL 本身就是 Linux + NVIDIA GPU 环境，更接近论文使用 NVIDIA RTX 4090 24GB 的原始训练条件。[^论文-实验设置]

因此没有必要在本地再维护一套 WSL Linux 环境。本地只要保证项目结构、配置文件和代码逻辑能迁移即可。

### 13.5 Windows 原生与 AutoDL 可以通过配置文件衔接

只要代码中不写死路径、不写死设备，就可以做到：

```text
Windows 本地：使用 configs/local_cpu.yaml
AutoDL GPU：使用 configs/autodl_gpu.yaml
```

这样本地和云端只切换配置，不改变代码结构。

所以最终选择是：

```text
本地 Windows 原生 CPU 跑通
AutoDL Linux GPU 正式训练
不使用 WSL
```

---

## 14. 原论文依据标注汇总

[^论文-数据集]: 原论文第 4.1 节 *Data description and implementation details*：实验使用 BraTS 2018、2019、2020 数据集，分别包含 285、335、369 个训练病例；每个病例包含 Flair、T2、T1、T1c 四个 MRI 模态及专家标注。

[^论文-预处理]: 原论文第 4.1 节：所有图像经过裁剪并 resize 到 `128 × 128 × 128`，随后进行 N4ITK 偏置场校正和强度归一化。

[^论文-实验设置]: 原论文第 4.1 节：分割网络使用 Keras 实现，在 NVIDIA GeForce RTX 4090 GPU（24GB）上训练，并采用 8:2 的训练/测试划分。

[^论文-训练参数]: 原论文第 4.1 节：初始学习率设为 `0.0005`，验证损失不提升时每 10 个 epoch 将学习率减半，验证损失连续 50 个 epoch 无提升时 early stopping，优化器为 Adam。

[^论文-网络结构]: 原论文第 3.2 节：网络采用四个独立编码器和一个解码器，并在解码路径中结合 deep supervision；编码器包含卷积块、Instance Normalization、LeakyReLU、膨胀卷积和残差连接。

[^论文-网络表]: 原论文 Table 1：编码器 Level 1 到 Level 6 的输出尺寸依次为 `128³`、`64³`、`32³`、`16³`、`8³`、`4³`，通道数依次为 8、16、32、64、128、256；卷积块中标注使用 Instance Normalization（IN）和 LeakyReLU。

[^论文-MGM]: 原论文第 3.3 节：MGM（Modality Guidance Module）由 MEM（Modality Enhancement Module）和 MFM（Modality Fusion Module）组成，其中 MEM 用于增强教师模态特征，MFM 用于用增强后的教师特征指导学生模态特征学习。

[^论文-模态配对]: 原论文第 3.1 节和第 5.3 节：基于 MRI 模态特征，论文采用 `Flair → T2`、`T1c → T1` 的教师—学生配对，并通过不同模态组合实验验证该组合优于 `Flair → T1`、`T1c → T2`。

[^论文-CMFM]: 原论文第 3.4 节：CMFM（Cross-Modal Fusion Module）位于解码路径中，通过跨模态相关性计算、Softmax 权重和特征拼接实现不同模态之间的自适应融合。

[^论文-DiceLoss]: 原论文第 3.5 节：训练损失函数采用标准 Dice loss。

[^论文-指标]: 原论文第 4.2 节：评价指标采用 Dice Similarity Coefficient（DSC）和 95% Hausdorff Distance（HD）。

[^论文-消融]: 原论文第 5.1 节及 Table 2–4：消融实验依次比较 Baseline、Baseline+DS、Baseline+DS+MGM、Baseline+DS+MGM+CMFM，用于验证 DS、MGM 和 CMFM 对性能的贡献。

---

## 15. 参考文献

Zhou, T., Ruan, S., Duan, J., Hu, H., Meng, Y., Huang, L., Yang, D., Jiang, B., Luo, T., Ji, Z., & Lei, B. (2026). *A hierarchical teacher-student learning framework with adaptive cross-modal fusion for brain tumor segmentation*. Expert Systems With Applications, 311, 131371. https://doi.org/10.1016/j.eswa.2026.131371
