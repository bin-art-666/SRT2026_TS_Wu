export async function slide05(presentation, ctx) {
  const slide = presentation.slides.add();
  ctx.addShape(slide, { x: 0, y: 0, w: 1280, h: 720, fill: '#0B1220', line: ctx.line() });
  ctx.addText(slide, { name: 'kicker-05-label', text: "FUSION MODULES", x: 60, y: 38, w: 360, h: 28, fontSize: 15, bold: true, color: '#38BDF8', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "MGM 与 CMFM 是本项目区别于普通 3D U-Net 的核心模块", x: 60, y: 78, w: 930, h: 96, fontSize: 38, bold: true, color: '#F8FAFC', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "• MGM：Flair/T1c 作为 teacher，T2/T1 作为 student。", x: 75, y: 190, w: 720, h: 44, fontSize: 21, color: '#CBD5E1', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "• CMFM：上下文特征生成 softmax 权重实现 adaptive fusion。", x: 75, y: 240, w: 720, h: 44, fontSize: 21, color: '#CBD5E1', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "• InstanceNorm 支持 batch_size=1 的 3D 医学图像训练。", x: 75, y: 290, w: 720, h: 44, fontSize: 21, color: '#CBD5E1', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  await ctx.addImage(slide, { path: "D:\\srt2026\\teacher_student\\outputs\\project_report_20260614\\work\\assets\\architecture.png", x: 805, y: 185, w: 410, h: 300, fit: 'contain', alt: 'project visual' });
  ctx.addText(slide, { text: 'HTS-Net BraTS Project | 2026-06-14', x: 60, y: 675, w: 500, h: 18, fontSize: 10, color: '#CBD5E1', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  return slide;
}