export async function slide10(presentation, ctx) {
  const slide = presentation.slides.add();
  ctx.addShape(slide, { x: 0, y: 0, w: 1280, h: 720, fill: '#0B1220', line: ctx.line() });
  ctx.addText(slide, { name: 'kicker-10-label', text: "ENGINEERING", x: 60, y: 38, w: 360, h: 28, fontSize: 15, bold: true, color: '#38BDF8', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "工程结构把算法代码、配置、结果和可视化入口分层管理", x: 60, y: 78, w: 930, h: 96, fontSize: 38, bold: true, color: '#F8FAFC', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "• src 负责训练、测试、推理和模型核心。", x: 75, y: 190, w: 720, h: 44, fontSize: 21, color: '#CBD5E1', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "• configs 区分 CPU/GPU 训练与测试配置。", x: 75, y: 240, w: 720, h: 44, fontSize: 21, color: '#CBD5E1', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: "• app 独立调用现有脚本，不侵入训练代码。", x: 75, y: 290, w: 720, h: 44, fontSize: 21, color: '#CBD5E1', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  ctx.addText(slide, { text: 'HTS-Net BraTS Project | 2026-06-14', x: 60, y: 675, w: 500, h: 18, fontSize: 10, color: '#CBD5E1', insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  return slide;
}