export async function slide03(presentation, ctx) {
  const slide = presentation.slides.add();
  ctx.addShape(slide, { x: 0, y: 0, w: 1280, h: 720, fill: '#F8FAFC', line: ctx.line() });
  ctx.addText(slide, { name: 'kicker-03-label', text: "PREPROCESSING", x: 60, y: 38, w: 360, h: 28, fontSize: 15, bold: true, color: '#2563EB', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "预处理把异构医学影像统一成可训练的 3D 张量", x: 60, y: 78, w: 930, h: 96, fontSize: 38, bold: true, color: '#0F172A', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "• resize/crop_or_pad 统一空间尺寸。", x: 75, y: 190, w: 720, h: 44, fontSize: 21, color: '#334155', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "• 非零脑区 z-score 标准化，背景保持 0。", x: 75, y: 240, w: 720, h: 44, fontSize: 21, color: '#334155', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "• 训练集可随机翻转，测试集保持确定性。", x: 75, y: 290, w: 720, h: 44, fontSize: 21, color: '#334155', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: 'HTS-Net BraTS Project | 2026-06-14', x: 60, y: 675, w: 500, h: 18, fontSize: 10, color: '#334155', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  return slide;
}