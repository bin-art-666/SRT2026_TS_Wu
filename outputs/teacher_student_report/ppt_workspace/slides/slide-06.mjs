import { base, card, C } from "./common.mjs";

export async function slide06(presentation, ctx) {
  const slide = presentation.slides.add();
  base(slide, ctx, "DATA", "数据读取与预处理：从文件到 tf.data.Dataset（数据管道）", "Pipeline（流程）");
  card(slide, ctx, 65, 140, 270, 360, "1. Discover（发现病例）", "扫描 data_root（数据根目录）\n支持 volume_x_slice_y.h5\n支持 BraTS 病例文件夹", C.blue);
  card(slide, ctx, 365, 140, 270, 360, "2. Load（读取数据）", "读取 image（图像）\n读取 mask/label（标签）\n生成 one-hot label（独热标签）", C.cyan);
  card(slide, ctx, 665, 140, 270, 360, "3. Preprocess（预处理）", "resize（缩放）\ncrop_or_pad（裁剪/填充）\nnormalize_nonzero（非零归一化）", C.green);
  card(slide, ctx, 965, 140, 250, 360, "4. Dataset（数据集）", "shuffle（打乱）\nbatch（批量）\nprefetch（预取）\naugmentation（数据增强）", C.red);
  ctx.addText(slide, { x: 100, y: 565, w: 1040, h: 44, text: "本地测试读到了 1 个 real case（真实病例），说明数据路径和读取逻辑已经验证通过。", fontSize: 24, bold: true, color: C.ink, align: "center" });
  return slide;
}
