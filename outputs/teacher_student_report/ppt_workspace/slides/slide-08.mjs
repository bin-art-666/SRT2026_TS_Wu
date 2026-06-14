import { base, C } from "./common.mjs";

export async function slide08(presentation, ctx) {
  const slide = presentation.slides.add();
  base(slide, ctx, "RESULT", "Training Loss（训练损失）两轮下降，说明链路正常", "Smoke Test（流程测试）");
  await ctx.addImage(slide, { x: 76, y: 132, w: 760, h: 455, path: "D:/srt2026/teacher_student/src/result/train/20260613_200037/images/training_loss.png", fit: "contain", alt: "Training loss chart" });
  ctx.addShape(slide, { x: 875, y: 152, w: 285, h: 350, fill: "#FFFFFF", line: ctx.line(C.line, 1) });
  ctx.addText(slide, { x: 900, y: 184, w: 235, h: 38, text: "观察结果", fontSize: 26, bold: true, color: C.ink, align: "center" });
  ctx.addText(slide, { x: 900, y: 246, w: 235, h: 190, text: "train loss（训练损失）\n0.8279 -> 0.7831\n\nval loss（验证损失）\n0.7831 -> 0.7551\n\n说明：模型开始学习，但两轮不足以代表最终精度。", fontSize: 20, color: C.muted, align: "center" });
  return slide;
}
