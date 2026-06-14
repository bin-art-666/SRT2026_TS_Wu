import { C } from "./common.mjs";

export async function slide01(presentation, ctx) {
  const slide = presentation.slides.add();
  ctx.addShape(slide, { x: 0, y: 0, w: ctx.W, h: ctx.H, fill: "#071A2F" });
  ctx.addShape(slide, { x: 0, y: 0, w: 420, h: ctx.H, fill: "#0B2545" });
  ctx.addText(slide, { x: 70, y: 88, w: 900, h: 70, text: "HTS-Net BraTS 脑肿瘤分割项目汇报", fontSize: 43, bold: true, color: "#FFFFFF", typeface: ctx.fonts.title });
  ctx.addText(slide, { x: 72, y: 174, w: 760, h: 44, text: "Project Report（项目报告） | Training（训练） | Testing（测试） | Visualization（可视化）", fontSize: 22, color: "#BFD7FF" });
  ctx.addShape(slide, { x: 72, y: 262, w: 1020, h: 1.5, fill: "#5DA9E9" });
  ctx.addText(slide, { x: 74, y: 300, w: 680, h: 120, text: "基于 TensorFlow（深度学习框架）/ Keras（高级神经网络 API）的 3D CNN（三维卷积神经网络）多模态医学图像分割项目。", fontSize: 27, color: "#FFFFFF" });
  ctx.addText(slide, { x: 74, y: 562, w: 520, h: 34, text: "本地流程验证版 | 2026-06-13", fontSize: 18, color: "#8DD3FF" });
  ctx.addShape(slide, { x: 840, y: 318, w: 300, h: 180, fill: "#113B63", line: ctx.line("#4AA3DF", 2) });
  ctx.addText(slide, { x: 875, y: 352, w: 230, h: 36, text: "Conclusion（结论）", fontSize: 23, bold: true, color: "#FFFFFF", align: "center" });
  ctx.addText(slide, { x: 874, y: 402, w: 232, h: 68, text: "工程流程已跑通；正式精度需 GPU（图形处理器）服务器完整训练。", fontSize: 19, color: "#DCEBFF", align: "center" });
  return slide;
}
