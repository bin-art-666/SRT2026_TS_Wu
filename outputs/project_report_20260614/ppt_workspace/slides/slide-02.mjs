export async function slide02(presentation, ctx) {
  const slide = presentation.slides.add();
  ctx.addShape(slide, { x: 0, y: 0, w: 1280, h: 720, fill: '#F8FAFC', line: ctx.line() });
  ctx.addText(slide, { name: 'kicker-02-label', text: "DATA PIPELINE", x: 60, y: 38, w: 360, h: 28, fontSize: 15, bold: true, color: '#2563EB', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "数据读取自动识别带标签训练病例，并过滤无标签 Validation 病例", x: 60, y: 78, w: 930, h: 96, fontSize: 38, bold: true, color: '#0F172A', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "• 递归扫描 data_root，识别 Flair/T2/T1/T1c 与 seg。", x: 75, y: 190, w: 720, h: 44, fontSize: 21, color: '#334155', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "• 支持 NIfTI、NPY/NPZ、HDF5 mini 数据。", x: 75, y: 240, w: 720, h: 44, fontSize: 21, color: '#334155', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "• 标签 4 映射为内部类别 3，并转为 one-hot。", x: 75, y: 290, w: 720, h: 44, fontSize: 21, color: '#334155', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  await ctx.addImage(slide, { path: "D:\\srt2026\\teacher_student\\outputs\\project_report_20260614\\work\\assets\\pipeline.png", x: 805, y: 185, w: 410, h: 300, fit: 'contain', alt: 'project visual' });
  ctx.addText(slide, { text: 'HTS-Net BraTS Project | 2026-06-14', x: 60, y: 675, w: 500, h: 18, fontSize: 10, color: '#334155', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  return slide;
}