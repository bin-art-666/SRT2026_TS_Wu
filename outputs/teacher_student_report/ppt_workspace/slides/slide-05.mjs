import { base, label, C } from "./common.mjs";

export async function slide05(presentation, ctx) {
  const slide = presentation.slides.add();
  base(slide, ctx, "MODEL", "模型构建：3D CNN + U-Net 风格，不是 GNN", "No Graph Neural Network（非图神经网络）");
  const xs = [70, 310, 550, 790];
  ["Flair", "T2", "T1", "T1c"].forEach((m, i) => label(slide, ctx, xs[i], 142, `${m}（模态）`, "#EAF2FF", C.blue));
  ctx.addShape(slide, { x: 90, y: 224, w: 890, h: 56, fill: "#FFFFFF", line: ctx.line(C.line, 1) });
  ctx.addText(slide, { x: 110, y: 240, w: 850, h: 24, text: "Encoder（编码器）：Conv3D（三维卷积）+ InstanceNormalization（实例归一化）+ Residual Dilated Block（残差空洞块）", fontSize: 18, color: C.ink, align: "center" });
  ctx.addShape(slide, { x: 170, y: 330, w: 780, h: 56, fill: "#F0FDF4", line: ctx.line("#BBF7D0", 1) });
  ctx.addText(slide, { x: 190, y: 346, w: 740, h: 24, text: "MGM（模态引导模块）：Flair 引导 T2，T1c 引导 T1", fontSize: 20, bold: true, color: C.green, align: "center" });
  ctx.addShape(slide, { x: 250, y: 436, w: 620, h: 56, fill: "#ECFEFF", line: ctx.line("#A5F3FC", 1) });
  ctx.addText(slide, { x: 270, y: 452, w: 580, h: 24, text: "CMFM（跨模态融合模块）：多模态特征加权融合", fontSize: 20, bold: true, color: C.cyan, align: "center" });
  ctx.addShape(slide, { x: 355, y: 544, w: 410, h: 56, fill: "#FFF7ED", line: ctx.line("#FED7AA", 1) });
  ctx.addText(slide, { x: 375, y: 560, w: 370, h: 24, text: "Decoder（解码器）+ Softmax（分类概率）", fontSize: 20, bold: true, color: "#C2410C", align: "center" });
  ctx.addText(slide, { x: 1010, y: 164, w: 185, h: 390, text: "没有使用：\nnode（节点）\nedge（边）\nadjacency matrix（邻接矩阵）\nmessage passing（消息传递）\nGCN/GAT（图网络）", fontSize: 18, color: C.red });
  return slide;
}
