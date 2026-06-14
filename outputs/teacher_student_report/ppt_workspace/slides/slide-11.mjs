import { base, card, C } from "./common.mjs";

export async function slide11(presentation, ctx) {
  const slide = presentation.slides.add();
  base(slide, ctx, "VERIFY", "代码正确性能验证什么，不能验证什么", "Validation（验证）");
  card(slide, ctx, 90, 132, 500, 405, "已验证", "数据路径能读取 real cases（真实病例）\n模型能 build/compile/fit（构建/编译/训练）\nloss（损失值）下降\n模型能保存和重新加载\n测试脚本能输出 DSC（Dice）/HD95（边界距离）\n训练和测试结果能分开保存\n图片可视化能生成", C.green);
  card(slide, ctx, 690, 132, 500, 405, "仍需正式验证", "完整 BraTS（脑肿瘤分割）数据集精度\nGPU（图形处理器）服务器长时间训练稳定性\n与论文指标严格对比\n不同超参数对结果的影响\n模型泛化能力和过拟合情况", C.red);
  return slide;
}
