export async function slide08(presentation, ctx) {
  const slide = presentation.slides.add();
  ctx.addShape(slide, { x: 0, y: 0, w: 1280, h: 720, fill: '#F8FAFC', line: ctx.line() });
  ctx.addText(slide, { name: 'kicker-08-label', text: "RESULTS", x: 60, y: 38, w: 360, h: 28, fontSize: 15, bold: true, color: '#2563EB', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "最近 GPU 模型整体肿瘤表现较好，增强肿瘤仍是主要短板", x: 60, y: 78, w: 930, h: 96, fontSize: 38, bold: true, color: '#0F172A', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "• WT_DSC=0.8098，整体肿瘤主体定位较好。", x: 75, y: 190, w: 720, h: 44, fontSize: 21, color: '#334155', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "• TC_DSC=0.6620，肿瘤核心中等偏好。", x: 75, y: 240, w: 720, h: 44, fontSize: 21, color: '#334155', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "• ET_DSC=0.5331，部分病例增强肿瘤漏检。", x: 75, y: 290, w: 720, h: 44, fontSize: 21, color: '#334155', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addShape(slide, { x: 60, y: 535, w: 260, h: 110, fill: '#E0F2FE', line: { style: 'solid', fill: '#7DD3FC', width: 1 } });
  ctx.addText(slide, { text: "0.8098", x: 78, y: 552, w: 224, h: 42, fontSize: 30, bold: true, color: '#075985', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "WT_DSC", x: 78, y: 596, w: 224, h: 22, fontSize: 15, bold: true, color: '#0F172A', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "higher better", x: 78, y: 620, w: 224, h: 20, fontSize: 12, color: '#475569', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addShape(slide, { x: 345, y: 535, w: 260, h: 110, fill: '#E0F2FE', line: { style: 'solid', fill: '#7DD3FC', width: 1 } });
  ctx.addText(slide, { text: "0.6620", x: 363, y: 552, w: 224, h: 42, fontSize: 30, bold: true, color: '#075985', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "TC_DSC", x: 363, y: 596, w: 224, h: 22, fontSize: 15, bold: true, color: '#0F172A', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "higher better", x: 363, y: 620, w: 224, h: 20, fontSize: 12, color: '#475569', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addShape(slide, { x: 630, y: 535, w: 260, h: 110, fill: '#E0F2FE', line: { style: 'solid', fill: '#7DD3FC', width: 1 } });
  ctx.addText(slide, { text: "0.5331", x: 648, y: 552, w: 224, h: 42, fontSize: 30, bold: true, color: '#075985', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "ET_DSC", x: 648, y: 596, w: 224, h: 22, fontSize: 15, bold: true, color: '#0F172A', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "higher better", x: 648, y: 620, w: 224, h: 20, fontSize: 12, color: '#475569', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  await ctx.addImage(slide, { path: "D:\\srt2026\\teacher_student\\outputs\\project_report_20260614\\work\\assets\\results_chart.png", x: 805, y: 185, w: 410, h: 300, fit: 'contain', alt: 'project visual' });
  ctx.addText(slide, { text: 'HTS-Net BraTS Project | 2026-06-14', x: 60, y: 675, w: 500, h: 18, fontSize: 10, color: '#334155', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  return slide;
}