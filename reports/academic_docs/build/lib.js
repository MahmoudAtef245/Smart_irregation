// Shared helpers for the two academic DOCX documents (docx-js 9.x).
// Inline markup in text: **bold**, *italic*, `code`, _{subscript}, ^{superscript}.
"use strict";
const fs = require("fs");
const path = require("path");
const d = require("docx");
const {
  Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, WidthType, BorderStyle, ShadingType,
  AlignmentType, HeadingLevel, LevelFormat, TabStopType, PageBreak, Header, Footer, PageNumber,
  TableOfContents, VerticalAlign, TableLayoutType,
  Math: OMath, MathRun, MathFraction, MathSubScript, MathSuperScript, MathSubSuperScript, MathSum,
  MathRoundBrackets, MathRadical,
} = d;

const ROOT = path.resolve(__dirname, "..", "..", "..");
const FONT = "Times New Roman";
const TEXT_W = 9026;                       // A4 width 11906 − 2 × 1440 margins (DXA)
const EV = JSON.parse(fs.readFileSync(path.join(__dirname, "evidence.json"), "utf8"));

// ------------------------------------------------------------------ inline markup
function runs(text, base = {}) {
  const out = [];
  const re = /(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`|_\{[^}]+\}|\^\{[^}]+\})/g;
  let last = 0, m;
  while ((m = re.exec(text)) !== null) {
    if (m.index > last) out.push(new TextRun({ text: text.slice(last, m.index), ...base }));
    const t = m[0];
    if (t.startsWith("**")) out.push(new TextRun({ text: t.slice(2, -2), ...base, bold: true }));
    else if (t.startsWith("`")) out.push(new TextRun({ text: t.slice(1, -1), ...base, font: "Consolas", size: (base.size || 22) - 2 }));
    else if (t.startsWith("_{")) out.push(new TextRun({ text: t.slice(2, -1), ...base, subScript: true }));
    else if (t.startsWith("^{")) out.push(new TextRun({ text: t.slice(2, -1), ...base, superScript: true }));
    else out.push(new TextRun({ text: t.slice(1, -1), ...base, italics: true }));
    last = m.index + t.length;
  }
  if (last < text.length) out.push(new TextRun({ text: text.slice(last), ...base }));
  return out;
}

const P = (text, o = {}) => new Paragraph({
  children: runs(text, o.run || {}), alignment: o.align || AlignmentType.JUSTIFIED,
  spacing: { after: o.after ?? 120, before: o.before ?? 0, line: 276 }, keepNext: o.keepNext,
  indent: o.indent,
});
const H1 = (t, o = {}) => new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: !!o.newPage, children: [new TextRun(t)] });
const H2 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(t)] });
const H3 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_3, children: [new TextRun(t)] });
const pageBreak = () => new Paragraph({ children: [new PageBreak()] });
const bullets = (items, level = 0) => items.map((t) => new Paragraph({
  numbering: { reference: "bullets", level }, children: runs(t), alignment: AlignmentType.JUSTIFIED,
  spacing: { after: 60, line: 264 },
}));
const numbered = (ref, items) => items.map((t) => new Paragraph({
  numbering: { reference: ref, level: 0 }, children: runs(t), alignment: AlignmentType.JUSTIFIED,
  spacing: { after: 60, line: 264 },
}));

// ------------------------------------------------------------------ tables
const thin = { style: BorderStyle.SINGLE, size: 4, color: "808080" };
const none = { style: BorderStyle.NONE, size: 0, color: "FFFFFF" };
function cell(text, w, o = {}) {
  return new TableCell({
    width: { size: w, type: WidthType.DXA },
    borders: { top: thin, bottom: thin, left: thin, right: thin },
    shading: o.head ? { fill: "DCE6F2", type: ShadingType.CLEAR, color: "auto" }
      : (o.fill ? { fill: o.fill, type: ShadingType.CLEAR, color: "auto" } : undefined),
    margins: { top: 50, bottom: 50, left: 80, right: 80 },
    verticalAlign: VerticalAlign.CENTER,
    columnSpan: o.span,
    children: String(text).split("\n").map((line) => new Paragraph({
      children: runs(line, { size: o.size || 18, bold: o.head || o.bold }),
      alignment: o.align || AlignmentType.LEFT, spacing: { after: 0, line: 240 },
    })),
  });
}
// spec: {widths:[...] (sum = TEXT_W or less), head:[...], rows:[[...]], align:[...], fills:[[...]]}
function table(spec) {
  const total = spec.widths.reduce((a, b) => a + b, 0);
  const al = (i) => (spec.align && spec.align[i] === "r") ? AlignmentType.RIGHT
    : (spec.align && spec.align[i] === "c") ? AlignmentType.CENTER : AlignmentType.LEFT;
  const rows = [];
  if (spec.head) rows.push(new TableRow({ tableHeader: true, children: spec.head.map((h, i) => cell(h, spec.widths[i], { head: true, align: al(i) })) }));
  spec.rows.forEach((r, ri) => {
    if (r.span) {                            // a full-width sub-heading row
      rows.push(new TableRow({ children: [cell(r.span, total, { span: spec.widths.length, bold: true, fill: "F2F2F2" })] }));
      return;
    }
    rows.push(new TableRow({ children: r.map((c, i) => cell(c, spec.widths[i], { align: al(i), fill: spec.fills && spec.fills[ri] && spec.fills[ri][i] })) }));
  });
  return new Table({ width: { size: total, type: WidthType.DXA }, columnWidths: spec.widths, rows, layout: TableLayoutType.FIXED });
}

// ------------------------------------------------------------------ captions and figures
function caption(kind, n, text) {
  return new Paragraph({
    children: [new TextRun({ text: `${kind} ${n}. `, bold: true, size: 20 }), ...runs(text, { size: 20 })],
    alignment: AlignmentType.JUSTIFIED, spacing: { before: 60, after: 200, line: 252 },
    keepNext: kind === "Table",
  });
}
function pngSize(file) {
  const b = fs.readFileSync(file);
  return { w: b.readUInt32BE(16), h: b.readUInt32BE(20) };
}
function imageRun(file, widthIn) {
  const abs = path.isAbsolute(file) ? file : path.join(ROOT, file);
  const { w, h } = pngSize(abs);
  const wpx = Math.round(widthIn * 96);
  return new ImageRun({ type: "png", data: fs.readFileSync(abs), transformation: { width: wpx, height: Math.round(wpx * h / w) } });
}
function figure(file, widthIn, n, text, label) {
  const out = [];
  if (label) out.push(new Paragraph({ children: runs(label, { size: 18, italics: true }), alignment: AlignmentType.LEFT, spacing: { after: 40 }, keepNext: true }));
  out.push(new Paragraph({ children: [imageRun(file, widthIn)], alignment: AlignmentType.CENTER, spacing: { before: 120, after: 40 }, keepNext: true }));
  out.push(caption("Figure", n, text));
  return out;
}
// several images stacked, each with an italic sub-label, under one caption
function figureStack(items, n, text) {
  const out = [];
  items.forEach((it) => {
    out.push(new Paragraph({ children: runs(it.label, { size: 18, italics: true }), alignment: AlignmentType.LEFT, spacing: { before: 120, after: 40 }, keepNext: true }));
    out.push(new Paragraph({ children: [imageRun(it.file, it.width)], alignment: AlignmentType.CENTER, spacing: { after: 40 }, keepNext: true }));
  });
  out.push(caption("Figure", n, text));
  return out;
}
// two images in a borderless 2-column table with their own sub-labels, then one caption
function figurePair(a, b, n, text) {
  const half = Math.floor(TEXT_W / 2);
  const c = (img) => new TableCell({
    width: { size: half, type: WidthType.DXA }, borders: { top: none, bottom: none, left: none, right: none },
    margins: { top: 40, bottom: 40, left: 60, right: 60 },
    children: [new Paragraph({ children: [imageRun(img.file, img.width || 3.05)], alignment: AlignmentType.CENTER }),
      new Paragraph({ children: runs(img.label, { size: 18, italics: true }), alignment: AlignmentType.CENTER, spacing: { after: 40 } })],
  });
  return [new Table({ width: { size: half * 2, type: WidthType.DXA }, columnWidths: [half, half], rows: [new TableRow({ cantSplit: true, children: [c(a), c(b)] })] }),
    caption("Figure", n, text)];
}

// ------------------------------------------------------------------ equations
const mr = (t) => new MathRun(t);
const frac = (n, dd) => new MathFraction({ numerator: n, denominator: dd });
const sub = (b, s) => new MathSubScript({ children: b, subScript: s });
const sup = (b, s) => new MathSuperScript({ children: b, superScript: s });
const subsup = (b, s, p) => new MathSubSuperScript({ children: b, subScript: s, superScript: p });
const sum = (body, lo, hi) => new MathSum(hi && hi.length ? { children: body, subScript: lo, superScript: hi } : { children: body, subScript: lo });
const br = (c) => new MathRoundBrackets({ children: c });
const sqrt = (c) => new MathRadical({ children: c });
function eq(children, n) {
  return new Paragraph({
    tabStops: [{ type: TabStopType.CENTER, position: Math.round(TEXT_W / 2) }, { type: TabStopType.RIGHT, position: TEXT_W }],
    spacing: { before: 120, after: 120 },
    children: [new TextRun("\t"), new OMath({ children }), new TextRun(`\t(${n})`)],
  });
}

// ------------------------------------------------------------------ document shell
function titlePage(title, subtitle, lines) {
  const out = [new Paragraph({ spacing: { before: 2400 }, children: [] }),
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 300 }, children: [new TextRun({ text: title, bold: true, size: 36, font: FONT })] })];
  if (subtitle) out.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 600 }, children: [new TextRun({ text: subtitle, italics: true, size: 26, font: FONT })] }));
  lines.forEach((l) => out.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 100 }, children: runs(l, { size: 22 }) })));
  out.push(pageBreak());
  return out;
}
function tocPage(range = "1-3") {
  return [new Paragraph({ children: [new TextRun({ text: "Contents", bold: true, size: 28, font: FONT })], spacing: { after: 200 } }),
    new TableOfContents("Contents", { hyperlink: true, headingStyleRange: range })];
}
function makeDoc(shortTitle, children) {
  return new d.Document({
    creator: "FarmGuard-IS ML component (AquaGuard Egypt)", title: shortTitle,
    features: { updateFields: true },
    styles: {
      default: { document: { run: { font: FONT, size: 22 } } },
      paragraphStyles: [
        { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
          run: { font: FONT, size: 30, bold: true, color: "1F3864" }, paragraph: { spacing: { before: 360, after: 160 }, keepNext: true, keepLines: true, outlineLevel: 0 } },
        { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
          run: { font: FONT, size: 25, bold: true, color: "1F3864" }, paragraph: { spacing: { before: 240, after: 120 }, keepNext: true, keepLines: true, outlineLevel: 1 } },
        { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true,
          run: { font: FONT, size: 22, bold: true, italics: true, color: "1F3864" }, paragraph: { spacing: { before: 180, after: 80 }, keepNext: true, keepLines: true, outlineLevel: 2 } },
      ],
    },
    numbering: { config: [
      { reference: "bullets", levels: [
        { level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 270 } } } },
        { level: 1, format: LevelFormat.BULLET, text: "–", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 1000, hanging: 270 } } } }] },
      ...["n1", "n2", "n3", "n4", "n5", "n6"].map((r) => ({ reference: r, levels: [
        { level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 330 } } } }] })),
    ] },
    sections: [{
      properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1440, bottom: 1440, left: 1440, right: 1440, header: 708, footer: 708 } } },
      headers: { default: new Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [new TextRun({ text: shortTitle, italics: true, size: 16, color: "666666" })] })] }) },
      footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [
        new TextRun({ text: "Page ", size: 18 }), new TextRun({ children: [PageNumber.CURRENT], size: 18 }),
        new TextRun({ text: " of ", size: 18 }), new TextRun({ children: [PageNumber.TOTAL_PAGES], size: 18 })] })] }) },
      children,
    }],
  });
}
async function save(doc, file) {
  const buf = await d.Packer.toBuffer(doc);
  fs.writeFileSync(file, buf);
  console.log("wrote", file, buf.length, "bytes");
}

// number formatting
const f3 = (x) => Number(x).toFixed(3);
const f2 = (x) => Number(x).toFixed(2);
const f1 = (x) => Number(x).toFixed(1);
const sgn = (x, k = 3) => (x >= 0 ? "+" : "−") + Math.abs(x).toFixed(k);

module.exports = { d, EV, ROOT, TEXT_W, runs, P, H1, H2, H3, pageBreak, bullets, numbered, table, caption,
  figure, figureStack, figurePair, eq, mr, frac, sub, sup, subsup, sum, br, sqrt, titlePage, tocPage, makeDoc, save,
  f3, f2, f1, sgn, AlignmentType };
