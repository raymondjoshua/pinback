# Decisions as Dev Mode annotations (use_figma)

Load the `figma-use` skill before calling `use_figma` when the client offers it. Run one call per batch of decisions. Never overwrite existing annotations: append.

```js
// decisions: [{ nodeId: "12:34", text: "**Decision:** CTA 48 px high · approved by Anna (ACME) · 9 Dec · [thread](https://…)" }]
const decisions = /* filled in by the agent */ [];

// One category for PinBack, created once per file.
let categories = await figma.annotations.getAnnotationCategoriesAsync();
let cat = categories.find(c => c.label === "PinBack decisions");
if (!cat) {
  cat = await figma.annotations.addAnnotationCategoryAsync({ label: "PinBack decisions", color: "green" });
}

const done = [], skipped = [];
for (const d of decisions) {
  const node = await figma.getNodeByIdAsync(d.nodeId);
  if (!node || !("annotations" in node)) { skipped.push({ id: d.nodeId, why: "missing or not annotatable" }); continue; }
  const existing = node.annotations || [];
  if (existing.some(a => (a.labelMarkdown || a.label || "") === d.text)) { skipped.push({ id: d.nodeId, why: "already there" }); continue; }
  node.annotations = [...existing, { labelMarkdown: d.text, categoryId: cat.id }];
  done.push(node.id);
}
return { done, skipped };
```

If the annotation-category API is unavailable in the session, drop `categoryId` and prefix the text with "PinBack · ". If a node type can't hold annotations (e.g. a page), annotate its first frame child instead and say so.
