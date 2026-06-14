import { base, C } from "./common.mjs";

export async function slide09(presentation, ctx) {
  const slide = presentation.slides.add();
  base(slide, ctx, "VISUAL", "Prediction Preview（预测预览）：低配置下预测粗糙是正常现象", "Visualization（可视化）");
  await ctx.addImage(slide, { x: 45, y: 132, w: 805, h: 450, path: "D:/srt2026/teacher_student/src/result/train/20260613_200037/images/validation_preview.png", fit: "contain", alt: "Prediction preview" });
  ctx.addText(slide, { x: 880, y: 148, w: 320, h: 360, text: "四栏含义：\n\nimage（原图）\nground truth（真实标签）\nprediction（模型预测）\noverlay（叠加图）\n\n当前 prediction（预测）面积偏大，主要因为 local_cpu.yaml（本地 CPU 配置）只训练 2 个 epoch（训练轮数），patch_size（图像块大小）也很小。", fontSize: 21, color: C.ink });
  return slide;
}
