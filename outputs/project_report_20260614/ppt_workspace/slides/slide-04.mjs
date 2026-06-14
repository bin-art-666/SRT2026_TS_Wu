export async function slide04(presentation, ctx) {
  const slide = presentation.slides.add();
  ctx.addShape(slide, { x: 0, y: 0, w: 1280, h: 720, fill: '#F8FAFC', line: ctx.line() });
  ctx.addText(slide, { name: 'kicker-04-label', text: "MODEL", x: 60, y: 38, w: 360, h: 28, fontSize: 15, bold: true, color: '#2563EB', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "HTS-Net 采用多模态分支、教师引导和自适应跨模态融合", x: 60, y: 78, w: 930, h: 96, fontSize: 38, bold: true, color: '#0F172A', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "• 四模态先独立编码，再通过 MGM 引导模态间互补。", x: 75, y: 190, w: 720, h: 44, fontSize: 21, color: '#334155', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "• CMFM 为不同模态特征计算体素级融合权重。", x: 75, y: 240, w: 720, h: 44, fontSize: 21, color: '#334155', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "• 解码器逐级上采样，并可启用 deep supervision。", x: 75, y: 290, w: 720, h: 44, fontSize: 21, color: '#334155', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  await ctx.addImage(slide, { path: "D:\\srt2026\\teacher_student\\outputs\\project_report_20260614\\work\\assets\\architecture.png", x: 805, y: 185, w: 410, h: 300, fit: 'contain', alt: 'project visual' });
  ctx.addText(slide, { text: 'HTS-Net BraTS Project | 2026-06-14', x: 60, y: 675, w: 500, h: 18, fontSize: 10, color: '#334155', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  return slide;
}