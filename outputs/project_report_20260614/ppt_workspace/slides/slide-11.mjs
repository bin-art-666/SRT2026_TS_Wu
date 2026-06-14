export async function slide11(presentation, ctx) {
  const slide = presentation.slides.add();
  ctx.addShape(slide, { x: 0, y: 0, w: 1280, h: 720, fill: '#F8FAFC', line: ctx.line() });
  ctx.addText(slide, { name: 'kicker-11-label', text: "VERSIONING", x: 60, y: 38, w: 360, h: 28, fontSize: 15, bold: true, color: '#2563EB', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "本地 Git 管理代码，忽略数据、模型和生成结果，保持仓库轻量", x: 60, y: 78, w: 930, h: 96, fontSize: 38, bold: true, color: '#0F172A', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "• 首次提交已保存项目代码和 Streamlit App。", x: 75, y: 190, w: 720, h: 44, fontSize: 21, color: '#334155', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "• .gitignore 排除 src/data、src/result、checkpoints、outputs。", x: 75, y: 240, w: 720, h: 44, fontSize: 21, color: '#334155', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "• 后续可选择是否推送到 GitHub。", x: 75, y: 290, w: 720, h: 44, fontSize: 21, color: '#334155', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: 'HTS-Net BraTS Project | 2026-06-14', x: 60, y: 675, w: 500, h: 18, fontSize: 10, color: '#334155', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  return slide;
}