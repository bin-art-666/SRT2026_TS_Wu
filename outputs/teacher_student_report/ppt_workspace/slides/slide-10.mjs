import { base, card, C } from "./common.mjs";

export async function slide10(presentation, ctx) {
  const slide = presentation.slides.add();
  base(slide, ctx, "METRICS", "测试指标：当前数值低，但符合本地低精度测试预期", "DSC（Dice） / HD95（边界距离）");
  card(slide, ctx, 80, 140, 330, 150, "WT（整体肿瘤）", "WT_DSC（Dice 相似系数）= 0.2428\nWT_HD95（95% 边界距离）= 14.8997", C.blue);
  card(slide, ctx, 475, 140, 330, 150, "TC（肿瘤核心）", "TC_DSC（Dice 相似系数）= 0.0599\nTC_HD95（95% 边界距离）= 17.9165", C.green);
  card(slide, ctx, 870, 140, 330, 150, "ET（增强肿瘤）", "ET_DSC（Dice 相似系数）= 0.0965\nET_HD95（95% 边界距离）= 16.1555", C.red);
  ctx.addShape(slide, { x: 135, y: 390, w: 1010, h: 110, fill: "#FFFFFF", line: ctx.line(C.line, 1) });
  ctx.addText(slide, { x: 170, y: 418, w: 940, h: 44, text: "解读：DSC（Dice 相似系数）越高越好，HD95（95% 豪斯多夫距离）越低越好。本地只用于验证流程，不用于宣称最终精度。", fontSize: 24, bold: true, color: C.ink, align: "center" });
  return slide;
}
