import { base, bullet, C } from "./common.mjs";

export async function slide02(presentation, ctx) {
  const slide = presentation.slides.add();
  base(slide, ctx, "BACKGROUND", "基础知识：医学图像分割在做什么", "English（中文注释）");
  bullet(slide, ctx, 76, 138, "Medical Image Segmentation（医学图像分割）：给每个像素/体素预测类别。");
  bullet(slide, ctx, 76, 202, "Voxel（体素）：三维医学图像中的最小空间单位。");
  bullet(slide, ctx, 76, 266, "MRI（磁共振成像）：本项目使用的脑部影像来源。");
  bullet(slide, ctx, 76, 330, "BraTS（脑肿瘤分割挑战）：脑肿瘤分割常用公开任务。");
  ctx.addShape(slide, { x: 710, y: 146, w: 420, h: 310, fill: "#FFFFFF", line: ctx.line(C.line, 1) });
  ctx.addText(slide, { x: 750, y: 174, w: 340, h: 40, text: "输出区域", fontSize: 26, bold: true, color: C.ink, align: "center" });
  ctx.addText(slide, { x: 770, y: 238, w: 300, h: 46, text: "WT（整体肿瘤区域）", fontSize: 23, color: C.blue, align: "center" });
  ctx.addText(slide, { x: 770, y: 306, w: 300, h: 46, text: "TC（肿瘤核心区域）", fontSize: 23, color: C.green, align: "center" });
  ctx.addText(slide, { x: 770, y: 374, w: 300, h: 46, text: "ET（增强肿瘤区域）", fontSize: 23, color: C.red, align: "center" });
  return slide;
}
