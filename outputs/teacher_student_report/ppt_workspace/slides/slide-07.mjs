import { base, card, C } from "./common.mjs";

export async function slide07(presentation, ctx) {
  const slide = presentation.slides.add();
  base(slide, ctx, "RUN", "训练与测试：本地流程已经完整跑通", "Commands（运行命令）");
  card(slide, ctx, 70, 132, 540, 190, "Training（训练）", "cd D:\\srt2026\\teacher_student\\src\npython train.py --config configs\\local_cpu.yaml\n输入 dataset fraction（数据比例）= 0.1", C.blue);
  card(slide, ctx, 670, 132, 540, 190, "Testing（测试）", "python test.py --config configs\\local_cpu.yaml --run_dir result\\train\\20260613_200037\n输入 test dataset fraction（测试比例）= 0.3", C.green);
  card(slide, ctx, 70, 386, 540, 150, "Train Output（训练输出）", "best_model.keras（最佳模型）\nlast_model.keras（最后模型）\ntraining_log.csv（训练日志）\ntraining_loss.png（损失曲线）", C.cyan);
  card(slide, ctx, 670, 386, 540, 150, "Test Output（测试输出）", "results.csv（指标表）\ntest_info.json（测试信息）\nimages/*.png（预测可视化图片）", C.red);
  return slide;
}
