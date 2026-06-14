import { base, card, C } from "./common.mjs";

export async function slide03(presentation, ctx) {
  const slide = presentation.slides.add();
  base(slide, ctx, "TASK", "项目目标：从四模态 MRI 到体素级肿瘤分割", "BraTS（脑肿瘤分割）");
  card(slide, ctx, 70, 138, 250, 330, "Input（输入）", "Flair（液体衰减反转恢复序列）\nT2（T2 加权成像）\nT1（T1 加权成像）\nT1c（增强 T1 加权成像）", C.blue);
  card(slide, ctx, 382, 138, 250, 330, "Model（模型）", "HTS-Net（层级教师-学生网络）\n3D CNN（三维卷积网络）\nEncoder-Decoder（编码器-解码器）\nMulti-modal Fusion（多模态融合）", C.cyan);
  card(slide, ctx, 694, 138, 250, 330, "Output（输出）", "Segmentation Mask（分割掩膜）\nBackground（背景）\nTumor Classes（肿瘤类别）\nSoftmax Probability（类别概率）", C.green);
  card(slide, ctx, 1006, 138, 200, 330, "Metrics（指标）", "DSC（Dice 相似系数）\nHD95（95% 豪斯多夫距离）\nLoss（损失值）", C.red);
  ctx.addText(slide, { x: 92, y: 545, w: 1060, h: 50, text: "核心思路：利用不同 MRI（磁共振成像）模态的互补信息，让模型学习肿瘤区域的空间结构和边界。", fontSize: 24, bold: true, color: C.ink, align: "center" });
  return slide;
}
