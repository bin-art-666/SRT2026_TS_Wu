import { base, card, C } from "./common.mjs";

export async function slide12(presentation, ctx) {
  const slide = presentation.slides.add();
  base(slide, ctx, "STACK", "关键库：项目依赖如何支撑训练、测试和可视化", "Libraries（库）");
  card(slide, ctx, 60, 130, 355, 145, "TensorFlow / Keras", "TensorFlow（深度学习框架）\nKeras（高级神经网络 API）\n用于模型构建、训练、保存、加载。", C.blue);
  card(slide, ctx, 462, 130, 355, 145, "NumPy / h5py / SciPy", "NumPy（数组计算）\nh5py（HDF5 文件读取）\nSciPy（科学计算/缩放）。", C.cyan);
  card(slide, ctx, 865, 130, 355, 145, "Nibabel / SimpleITK", "Nibabel（NIfTI 医学影像读取）\nSimpleITK（医学图像处理）\n支持 nii/nii.gz 文件。", C.green);
  card(slide, ctx, 60, 345, 355, 145, "MedPy", "MedPy（医学图像评估库）\n辅助计算 HD95（95% 豪斯多夫距离）。", C.red);
  card(slide, ctx, 462, 345, 355, 145, "Matplotlib", "Matplotlib（绘图库）\n生成 training loss（训练损失）曲线和 prediction preview（预测预览）。", C.blue);
  card(slide, ctx, 865, 345, 355, 145, "PyYAML", "PyYAML（YAML 配置读取）\n读取 local_cpu.yaml（本地配置）和 autodl_gpu.yaml（服务器配置）。", C.cyan);
  return slide;
}
