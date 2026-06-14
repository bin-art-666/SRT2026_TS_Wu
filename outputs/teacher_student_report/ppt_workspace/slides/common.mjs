export const C = {
  ink: "#102033",
  muted: "#5B6778",
  blue: "#2563EB",
  cyan: "#0E7490",
  green: "#15803D",
  red: "#B91C1C",
  bg: "#F8FAFC",
  pale: "#EAF2FF",
  line: "#D8E0EA",
  dark: "#0B2545",
};

export function base(slide, ctx, kicker, title, subtitle = "") {
  ctx.addShape(slide, { x: 0, y: 0, w: ctx.W, h: ctx.H, fill: C.bg });
  ctx.addShape(slide, { x: 0, y: 0, w: ctx.W, h: 86, fill: C.dark });
  ctx.addText(slide, {
    x: 54, y: 22, w: 180, h: 24,
    text: kicker,
    fontSize: 14,
    bold: true,
    color: "#8DD3FF",
    typeface: ctx.fonts.body,
    valign: "mid",
  });
  ctx.addText(slide, {
    x: 54, y: 46, w: 980, h: 34,
    text: title,
    fontSize: 28,
    bold: true,
    color: "#FFFFFF",
    typeface: ctx.fonts.title,
    valign: "mid",
  });
  if (subtitle) {
    ctx.addText(slide, {
      x: 930, y: 28, w: 290, h: 34,
      text: subtitle,
      fontSize: 13,
      color: "#C7D2FE",
      align: "right",
      valign: "mid",
    });
  }
  ctx.addText(slide, {
    x: 1135, y: 670, w: 90, h: 18,
    text: String(ctx.slideNumber).padStart(2, "0"),
    fontSize: 12,
    color: C.muted,
    align: "right",
  });
}

export function bullet(slide, ctx, x, y, text, color = C.ink, size = 21) {
  ctx.addShape(slide, { x, y: y + 8, w: 8, h: 8, geometry: "ellipse", fill: C.blue });
  ctx.addText(slide, {
    x: x + 20, y, w: 520, h: 42,
    text,
    fontSize: size,
    color,
    valign: "top",
  });
}

export function card(slide, ctx, x, y, w, h, title, body, accent = C.blue) {
  ctx.addShape(slide, { x, y, w, h, fill: "#FFFFFF", line: ctx.line(C.line, 1) });
  ctx.addShape(slide, { x, y, w: 7, h, fill: accent });
  ctx.addText(slide, { x: x + 22, y: y + 18, w: w - 38, h: 28, text: title, fontSize: 19, bold: true, color: C.ink });
  ctx.addText(slide, { x: x + 22, y: y + 52, w: w - 38, h: h - 62, text: body, fontSize: 15, color: C.muted });
}

export function label(slide, ctx, x, y, text, fill = C.pale, color = C.blue) {
  ctx.addShape(slide, { x, y, w: 190, h: 34, fill, line: ctx.line(fill, 0) });
  ctx.addText(slide, { x, y: y + 6, w: 190, h: 22, text, fontSize: 15, bold: true, color, align: "center", valign: "mid" });
}
