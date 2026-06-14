export async function slide01(presentation, ctx) {
  const slide = presentation.slides.add();
  ctx.addShape(slide, { x: 0, y: 0, w: 1280, h: 720, fill: '#0B1220', line: ctx.line() });
  ctx.addText(slide, { name: 'kicker-01-label', text: "PROJECT OVERVIEW", x: 60, y: 38, w: 360, h: 28, fontSize: 15, bold: true, color: '#38BDF8', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "HTS-Net 脑肿瘤分割项目已经形成从训练到可视化入口的完整闭环", x: 60, y: 78, w: 930, h: 96, fontSize: 38, bold: true, color: '#F8FAFC', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "• BraTS 四模态 MRI 输入，输出 WT/TC/ET 相关分割区域。", x: 75, y: 190, w: 720, h: 44, fontSize: 21, color: '#CBD5E1', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "• TensorFlow/Keras 实现 3D HTS-Net 风格网络。", x: 75, y: 240, w: 720, h: 44, fontSize: 21, color: '#CBD5E1', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "• 训练、测试、推理和 Streamlit 入口均已工程化。", x: 75, y: 290, w: 720, h: 44, fontSize: 21, color: '#CBD5E1', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addShape(slide, { x: 60, y: 535, w: 260, h: 110, fill: '#E0F2FE', line: { style: 'solid', fill: '#7DD3FC', width: 1 } });
  ctx.addText(slide, { text: "250", x: 78, y: 552, w: 224, h: 42, fontSize: 30, bold: true, color: '#075985', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "训练病例", x: 78, y: 596, w: 224, h: 22, fontSize: 15, bold: true, color: '#0F172A', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "AutoDL GPU run", x: 78, y: 620, w: 224, h: 20, fontSize: 12, color: '#475569', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addShape(slide, { x: 345, y: 535, w: 260, h: 110, fill: '#E0F2FE', line: { style: 'solid', fill: '#7DD3FC', width: 1 } });
  ctx.addText(slide, { text: "200/50", x: 363, y: 552, w: 224, h: 42, fontSize: 30, bold: true, color: '#075985', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "训练/验证", x: 363, y: 596, w: 224, h: 22, fontSize: 15, bold: true, color: '#0F172A', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "80/20 split", x: 363, y: 620, w: 224, h: 20, fontSize: 12, color: '#475569', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addShape(slide, { x: 630, y: 535, w: 260, h: 110, fill: '#E0F2FE', line: { style: 'solid', fill: '#7DD3FC', width: 1 } });
  ctx.addText(slide, { text: "0.3993", x: 648, y: 552, w: 224, h: 42, fontSize: 30, bold: true, color: '#075985', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "最佳 val_loss", x: 648, y: 596, w: 224, h: 22, fontSize: 15, bold: true, color: '#0F172A', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "epoch 16 左右", x: 648, y: 620, w: 224, h: 20, fontSize: 12, color: '#475569', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  await ctx.addImage(slide, { path: "D:\\srt2026\\teacher_student\\outputs\\project_report_20260614\\work\\assets\\pipeline.png", x: 805, y: 185, w: 410, h: 300, fit: 'contain', alt: 'project visual' });
  ctx.addText(slide, { text: 'HTS-Net BraTS Project | 2026-06-14', x: 60, y: 675, w: 500, h: 18, fontSize: 10, color: '#CBD5E1', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  return slide;
}