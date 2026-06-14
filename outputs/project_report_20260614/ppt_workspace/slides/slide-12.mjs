export async function slide12(presentation, ctx) {
  const slide = presentation.slides.add();
  ctx.addShape(slide, { x: 0, y: 0, w: 1280, h: 720, fill: '#0B1220', line: ctx.line() });
  ctx.addText(slide, { name: 'kicker-12-label', text: "NEXT STEPS", x: 60, y: 38, w: 360, h: 28, fontSize: 15, bold: true, color: '#38BDF8', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "下一阶段应固定独立测试集，并针对 ET 小目标稳定性优化", x: 60, y: 78, w: 930, h: 96, fontSize: 38, bold: true, color: '#F8FAFC', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "• 从 285 个带标签病例中固定留出独立测试集。", x: 75, y: 190, w: 720, h: 44, fontSize: 21, color: '#CBD5E1', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "• 增加训练轮数时继续监控 val_loss，保留 best_model。", x: 75, y: 240, w: 720, h: 44, fontSize: 21, color: '#CBD5E1', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "• 尝试类别权重、采样策略或更稳的学习率。", x: 75, y: 290, w: 720, h: 44, fontSize: 21, color: '#CBD5E1', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "• App 第二版可加入模型对比与报告导出。", x: 75, y: 340, w: 720, h: 44, fontSize: 21, color: '#CBD5E1', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: 'HTS-Net BraTS Project | 2026-06-14', x: 60, y: 675, w: 500, h: 18, fontSize: 10, color: '#CBD5E1', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  return slide;
}