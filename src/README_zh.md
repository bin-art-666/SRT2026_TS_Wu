# HTS-Net BraTS 脑肿瘤分割项目说明

本项目是一个基于 TensorFlow（深度学习框架）/ Keras（高级神经网络 API）的医学图像分割项目，用于复现论文方向：

```text
A hierarchical teacher-student learning framework with adaptive cross-modal fusion for brain tumor segmentation
```

项目面向 BraTS（Brain Tumor Segmentation，脑肿瘤分割挑战）任务，输入四种 MRI（磁共振成像）模态：

```text
Flair, T2, T1, T1c
```

输出脑肿瘤分割结果，主要评估指标包括 DSC（Dice 相似系数）和 HD95（95% 豪斯多夫距离）。

## 1. 项目结构

```text
configs/                  配置文件
  local_cpu.yaml           本地 CPU 快速测试配置
  autodl_gpu.yaml          AutoDL/GPU 正式训练配置

data/mini_brats/           本地小数据集
datasets/brats_dataset.py  数据读取和预处理

models/                    模型结构
  blocks.py                基础网络模块
  mgm.py                   MGM 模态引导模块
  cmfm.py                  CMFM 跨模态融合模块
  hts_net.py               HTS-Net 主模型

losses/dice_loss.py        Dice 损失函数
utils/                     工具函数

train.py                   训练入口
test.py                    测试/验证入口
infer.py                   单病例推理入口
requirements.txt           Python 依赖
```

## 2. 环境安装

进入项目的 `src` 目录：

```bat
cd D:\srt2026\teacher_student\src
```

安装依赖：

```bat
pip install -r requirements.txt
```

如果是在服务器 Linux/AutoDL 上：

```bash
cd /root/teacher_student/src
pip install -r requirements.txt
```

## 3. 数据集路径在哪里改

数据路径在配置文件中修改。

本地 CPU 测试配置：

```text
configs/local_cpu.yaml
```

服务器 GPU 训练配置：

```text
configs/autodl_gpu.yaml
```

修改其中的：

```yaml
data_root: 数据集路径
```

例如本地：

```yaml
data_root: D:\srt2026\teacher_student\src\data\mini_brats
```

例如服务器：

```yaml
data_root: /root/autodl-tmp/BraTS
```

## 4. 本地快速训练

在 Windows CMD 中运行：

```bat
cd D:\srt2026\teacher_student\src
python train.py --config configs\local_cpu.yaml
```

如果要使用刚从 BraTS 2018 完整数据集中提取的 20 个完整病例，运行：

```bat
python train.py --config configs\brats2018_20cases_cpu.yaml
```

如果在 AutoDL/GPU 服务器上训练这 20 个病例，运行：

```bash
python train.py --config configs/brats2018_20cases_gpu.yaml
```

这个配置读取：

```text
src\data\brats2018_20cases
```

该目录包含：

```text
10 个 HGG 病例
10 个 LGG 病例
每个病例 5 个 .nii 文件：flair、t1、t1ce、t2、seg
```

程序会提示：

```text
Enter training dataset fraction (0-1), e.g. 0.2 means 20%; press Enter for default:
```

含义：

```text
直接回车：使用配置文件中的默认比例
输入 1：使用全部数据
输入 0.1：只使用 10% 数据，适合快速测试
```

本地 `local_cpu.yaml` 是低配置测试文件，通常设置为：

```yaml
patch_size: [32, 32, 32]
epochs: 2
base_channels: 4
augmentation: false
```

所以本地训练结果精度低是正常的，它主要用于验证代码流程是否跑通。

## 5. 服务器 GPU 训练

在服务器上运行：

```bash
cd /root/teacher_student/src
python train.py --config configs/autodl_gpu.yaml
```

`autodl_gpu.yaml` 是正式训练配置，通常使用更大的输入尺寸和更多训练轮数：

```yaml
patch_size: [128, 128, 128]
epochs: 100
base_channels: 8
augmentation: true
```

如果担心 SSH 断开，可以使用 `tmux`：

```bash
tmux new -s htsnet
cd /root/teacher_student/src
python train.py --config configs/autodl_gpu.yaml
```

退出但不中断训练：

```text
Ctrl+B，然后按 D
```

重新进入：

```bash
tmux attach -t htsnet
```

## 6. 测试已经训练好的模型

训练完成后，会生成一个训练目录，例如：

```text
result/train/brats2018_20cases_cpu_20260613_200037/
```

测试该模型：

```bat
python test.py --config configs\local_cpu.yaml --run_dir result\train\brats2018_20cases_cpu_20260613_200037
```

服务器 Linux 写法：

```bash
python test.py --config configs/autodl_gpu.yaml --run_dir result/train/brats2018_20cases_gpu_20260613_200037
```

也可以直接指定模型文件：

```bat
python test.py --config configs\local_cpu.yaml --checkpoint result\train\brats2018_20cases_cpu_20260613_200037\best_model.keras
```

测试时也会提示：

```text
Enter test dataset fraction (0-1), e.g. 0.2 means 20%; press Enter for default:
```

可以直接回车，也可以输入 `0.3` 表示只使用 30% 数据测试。

## 7. 单病例推理

`infer.py` 用于对单个没有标签的病例进行预测。

病例目录需要包含四个模态文件，文件名中应包含：

```text
flair
t2
t1
t1ce 或 t1c
```

示例目录：

```text
data/mini_brats/Case001/
  Case001_flair.nii.gz
  Case001_t2.nii.gz
  Case001_t1.nii.gz
  Case001_t1ce.nii.gz
```

运行推理：

```bat
python infer.py --config configs\local_cpu.yaml --checkpoint result\train\brats2018_20cases_cpu_20260613_200037\best_model.keras --case_dir data\mini_brats\Case001 --output results\Case001_pred.npy
```

输出文件是：

```text
results/Case001_pred.npy
```

它是 NumPy 格式的预测标签图。

## 8. result 目录保存了什么

当前项目把训练结果和测试结果分开保存：

```text
result/
  train/
    运行名_时间戳/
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
    训练目录名_测试时间/
      results.csv
      test_info.json
      images/
        batch0_item0.png
        ...
```

训练目录中的文件含义：

```text
best_model.keras        验证集 loss 最低的最佳模型
last_model.keras        训练结束时保存的最后模型
training_log.csv        每一轮训练的 loss 和 learning_rate 日志
run_config.yaml         本次训练使用的配置文件副本
run_info.json           本次训练的运行信息、路径、数据量、最终 loss
model_summary.txt       Keras 模型结构摘要
training_loss.png       训练 loss 和验证 loss 曲线图
validation_preview.png  验证样例预测可视化图
```

测试目录中的文件含义：

```text
results.csv             每个样本的 WT/TC/ET DSC 和 HD95 指标
test_info.json          测试时间、模型路径、数据路径、平均指标等信息
images/*.png            测试样例预测图
```

## 9. 怎么判断模型是否跑通

训练成功的标志：

```text
Saved training run to ...\result\train\时间戳
```

并且训练目录中有：

```text
best_model.keras
last_model.keras
training_log.csv
images/training_loss.png
images/validation_preview.png
```

测试成功的标志：

```text
Saved results to ...\results.csv
Saved test info to ...\test_info.json
WT_DSC: ...
WT_HD95: ...
TC_DSC: ...
TC_HD95: ...
ET_DSC: ...
ET_HD95: ...
```

其中：

```text
WT_DSC   整体肿瘤 Dice 相似系数，越高越好
TC_DSC   肿瘤核心 Dice 相似系数，越高越好
ET_DSC   增强肿瘤 Dice 相似系数，越高越好
HD95     95% 豪斯多夫距离，越低越好
```

打开 `images/*.png` 后，可以看到四栏：

```text
image          原始 MRI 图像切片
ground truth   真实标签
prediction     模型预测结果
overlay        预测结果叠加图
```

如果本地只训练 2 轮，预测很粗糙、DSC 很低是正常现象。本地测试主要验证工程流程，不代表最终精度。

## 10. 常见运行日志解释

训练过程中会看到类似：

```text
1/1 - loss: 0.8279 - soft_dice_loss: 0.8279 - val_loss: 0.7831 - val_soft_dice_loss: 0.7831 - learning_rate: 5.0000e-04
```

含义：

```text
1/1                  当前 epoch 只有 1 个 batch，并且已经跑完
loss                 训练集损失值，越低越好
soft_dice_loss       Dice 损失
val_loss             验证集损失值，越低越好
val_soft_dice_loss   验证集 Dice 损失
learning_rate        学习率，5.0000e-04 等于 0.0005
```

如果看到：

```text
No GPU detected, using CPU.
TensorFlow GPU support is not available on native Windows for TensorFlow >= 2.11
```

这是正常的。Windows 原生 TensorFlow 2.11 之后默认不能直接使用 NVIDIA CUDA GPU。本地 CPU 测试不影响流程验证，正式训练建议使用 Linux/AutoDL 或 WSL2 GPU 环境。

## 11. 项目是否使用图神经网络

没有。

本项目不是 GNN（Graph Neural Network，图神经网络），而是：

```text
3D CNN（三维卷积神经网络）
+ U-Net 风格编码器-解码器结构
+ MGM 模态引导模块
+ CMFM 跨模态融合模块
```

代码中没有使用：

```text
node 节点
edge 边
adjacency matrix 邻接矩阵
message passing 消息传递
GCN 图卷积网络
GAT 图注意力网络
```

## 12. 正式训练建议

本地流程跑通后，正式实验建议：

```bash
python train.py --config configs/autodl_gpu.yaml
```

如果只是训练当前提取的 20 个 BraTS2018 完整病例，建议使用：

```bash
python train.py --config configs/brats2018_20cases_gpu.yaml
```

这个配置是根据你当前服务器环境保守设置的：

```text
GPU: RTX 5090D 32GB
CPU: 24 vCPU
内存: 90GB
patch_size: [128, 128, 128]
batch_size: 1
epochs: 80
base_channels: 8
augmentation: true
```

`batch_size` 保持为 1 是因为 3D 医学图像分割显存占用很大；`patch_size`
使用 128³，可以比本地 32³ 保留更多空间信息；`epochs` 设置为 80，适合
20 个病例先做一轮较充分训练。

正式训练时建议关注：

```text
训练 loss 是否下降
验证 loss 是否下降或趋稳
DSC 是否提高
HD95 是否降低
预测图片是否逐渐接近 ground truth
是否出现明显过拟合
```

如果训练很久后验证 loss 上升，可能出现过拟合；如果训练 loss 和验证 loss 都不下降，可能需要检查数据、标签、学习率或模型配置。

## 13. 学习率在哪里修改

当前模型的初始学习率是：

```yaml
learning_rate: 0.0005
```

它在配置文件里修改，例如：

```text
configs/local_cpu.yaml
configs/autodl_gpu.yaml
configs/brats2018_20cases_cpu.yaml
configs/brats2018_20cases_gpu.yaml
```

训练代码在 `train.py` 中读取这个值：

[//]: # (```python)

[//]: # (tf.keras.optimizers.Adam&#40;learning_rate=float&#40;cfg.get&#40;"learning_rate", 0.0005&#41;&#41;&#41;)
```

如果训练曲线震荡很大，可以尝试：

```yaml
learning_rate: 0.0002
```

或者：

```yaml
learning_rate: 0.0001
```

如果训练非常稳定但下降太慢，可以谨慎尝试：

```yaml
learning_rate: 0.001
```

一般建议先保持 `0.0005`，观察 `train loss` 和 `val loss` 后再调整。
