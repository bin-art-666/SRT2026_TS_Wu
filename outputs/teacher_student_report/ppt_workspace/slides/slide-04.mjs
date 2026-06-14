import { base, card, C } from "./common.mjs";

export async function slide04(presentation, ctx) {
  const slide = presentation.slides.add();
  base(slide, ctx, "ARCHITECTURE", "项目代码结构：配置、数据、模型、训练、测试分离", "Engineering（工程结构）");
  card(slide, ctx, 60, 130, 350, 150, "configs（配置）", "local_cpu.yaml（本地 CPU 配置）\nautodl_gpu.yaml（服务器 GPU 配置）", C.blue);
  card(slide, ctx, 465, 130, 350, 150, "datasets（数据集）", "brats_dataset.py（数据读取）\nH5/NIfTI/NumPy 文件支持", C.cyan);
  card(slide, ctx, 870, 130, 350, 150, "models（模型）", "hts_net.py（模型主体）\nblocks/mgm/cmfm（核心模块）", C.green);
  card(slide, ctx, 60, 345, 350, 150, "train.py（训练入口）", "ModelCheckpoint（模型保存）\nCSVLogger（日志记录）\nTraining preview（训练预览图）", C.red);
  card(slide, ctx, 465, 345, 350, 150, "test.py（测试入口）", "加载 best_model.keras（最佳模型）\n输出 results.csv（结果表）\n生成 prediction images（预测图）", C.blue);
  card(slide, ctx, 870, 345, 350, 150, "utils（工具）", "config/io/metrics/visualization\n配置、保存、指标、图片", C.cyan);
  return slide;
}
