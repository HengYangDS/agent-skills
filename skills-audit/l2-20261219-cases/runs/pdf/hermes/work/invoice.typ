#set page(paper: "a4", margin: 2.5cm)
#set text(size: 11pt)

#heading(level: 1, "Invoice 1042")

*Bill to:* Acme Ltd

#v(1em)

#table(
  columns: (1fr, auto),
  align: (left, right),
  stroke: 0.5pt,
  inset: 8pt,
  [*Description*], [*Amount*],
  [Design], [1200],
  [Hosting], [300],
  [*Total*], [*1500*],
)
