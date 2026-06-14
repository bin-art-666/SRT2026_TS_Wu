import { base, card, C } from "./common.mjs";

export async function slide13(presentation, ctx) {
  const slide = presentation.slides.add();
  base(slide, ctx, "NEXT", "正式训练建议：本地是流程测试，GPU 才是性能实验", "Next Steps（后续工作）");
  card(slide, ctx, 80, 140, 340, 340, "Local CPU（本地 CPU）", "patch_size（图像块大小）= 32³\nepochs（训练轮数）= 2\nbase_channels（基础通道数）= 4\naugmentation（数据增强）= false\n用途：快速确认流程", C.blue);
  card(slide, ctx, 470, 140, 340, 340, "AutoDL GPU（服务器 GPU）", "patch_size（图像块大小）= 128³\nepochs（训练轮数）= 100\nbase_channels（基础通道数）= 8\naugmentation（数据增强）= true\n用途：正式训练评估", C.green);
  card(slide, ctx, 860, 140, 340, 340, "Report Conclusion（报告结论）", "项目构建正确，流程已跑通；当前低精度结果不代表最终模型能力；后续应在完整数据和 GPU 环境下进行正式训练。", C.red);
  ctx.addText(slide, { x: 132, y: 570, w: 1010, h: 42, text: "推荐命令：python train.py --config configs/autodl_gpu.yaml", fontSize: 25, bold: true, color: C.ink, align: "center" });
  return slide;
}
