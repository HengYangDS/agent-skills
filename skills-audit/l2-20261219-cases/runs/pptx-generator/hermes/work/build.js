const pptxgen = require("pptxgenjs");

const theme = {
  primary: "22223b",
  secondary: "4a4e69",
  accent: "9a8c98",
  light: "c9ada7",
  bg: "f2e9e4",
};

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9";
pres.author = "Hermes";
pres.title = "Q4 Review";

function badge(slide, n) {
  slide.addShape(pres.shapes.OVAL, {
    x: 9.3, y: 5.1, w: 0.4, h: 0.4,
    fill: { color: theme.accent },
  });
  slide.addText(String(n), {
    x: 9.3, y: 5.1, w: 0.4, h: 0.4,
    fontSize: 12, fontFace: "Arial", color: "FFFFFF", bold: true,
    align: "center", valign: "middle",
  });
}

// 1. Title slide
const s1 = pres.addSlide();
s1.background = { color: theme.primary };
s1.addText("Q4 Review", {
  x: 0.6, y: 2.1, w: 8.8, h: 1.1,
  fontSize: 48, fontFace: "Arial", color: theme.bg, bold: true, align: "center",
});
s1.addShape(pres.shapes.RECTANGLE, {
  x: 4.4, y: 3.35, w: 1.2, h: 0.06,
  fill: { color: theme.accent }, line: { color: theme.accent },
});
s1.addText("Quarterly business review", {
  x: 0.6, y: 3.6, w: 8.8, h: 0.5,
  fontSize: 20, fontFace: "Arial", color: theme.light, align: "center",
});

// 2. Three bullets about the quarter
const s2 = pres.addSlide();
s2.background = { color: theme.bg };
s2.addText("Quarter Highlights", {
  x: 0.6, y: 0.45, w: 8.8, h: 0.7,
  fontSize: 32, fontFace: "Arial", color: theme.primary, bold: true,
});
s2.addShape(pres.shapes.RECTANGLE, {
  x: 0.6, y: 1.15, w: 1.0, h: 0.05,
  fill: { color: theme.accent }, line: { color: theme.accent },
});
s2.addText(
  [
    { text: "Revenue grew 18% quarter over quarter, led by enterprise renewals", options: { bullet: true } },
    { text: "Shipped the new onboarding flow and cut setup time to under a day", options: { bullet: true } },
    { text: "Expanded the team with two hires and closed the quarter on budget", options: { bullet: true } },
  ],
  {
    x: 0.8, y: 1.55, w: 8.4, h: 3.0,
    fontSize: 22, fontFace: "Arial", color: theme.secondary,
    valign: "top", paraSpaceAfter: 18, lineSpacingMultiple: 1.2,
  }
);
badge(s2, 2);

// 3. Closing slide
const s3 = pres.addSlide();
s3.background = { color: theme.primary };
s3.addText("Thank You", {
  x: 0.6, y: 2.0, w: 8.8, h: 1.0,
  fontSize: 48, fontFace: "Arial", color: theme.bg, bold: true, align: "center",
});
s3.addText("Questions and next steps", {
  x: 0.6, y: 3.1, w: 8.8, h: 0.5,
  fontSize: 20, fontFace: "Arial", color: theme.light, align: "center",
});
badge(s3, 3);

pres.writeFile({ fileName: "./review.pptx" }).then((f) => console.log("wrote", f));
