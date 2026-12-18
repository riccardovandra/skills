# Stages 1-2: Ontology layers and Explanations

## Purpose

Draws the business in three stacked layers on the Ontology page (layer 1, layer 2, v3) and, on request, explanation panels on the Explanations page.

## Instructions

- Draw each layer under the previous one on the Ontology page; never redraw an approved layer unless the user asks.
- Use only the components the user approved for that layer.
- Repeat the earlier layer's boxes in the new layer (with new ids) so each layer reads on its own.
- Layer 1 is the page's overview: at most about 7 shapes, the main parts and how they connect. Layers 2 and v3 add detail below it, never above.
- Draw each layer and each Explanations panel inside a `panel()` (lane id = the prefix, e.g. `l2`), its title the part name DOC embeds.
- Colour: light blue (`today`) for components carried from the layer above, amber (`added`) for what this layer adds, mid blue (`track`) for the change log, grey (`lookup`) for lookups. No other meanings on this page.
- Labels are names, not sentences (see Visual rules in [style.md](../references/style.md)). A component box holds its name and at most a status line; why it exists goes in the DOC Layer tab.
- Label every arrow with a plain verb and its count ("signs 1 or more", "for", "can sign"). Dashed = sometimes, solid = always.
- Put statuses inside the box as a line: "status: draft → approved → sent → paid".

## Workflow

**Layer 1 (prefix `l1_`)**

1. Page header (once, prefix `page_`): `page_title` "Ontology · a picture of the business, in layers", `page_sub` with the approved sentence, and a `key()` chip row (prefix `page`) with the colours used.
2. Panel `l1` "Layer 1 · the N components". Main chain left to right on one row (box 200 x 70, 280 px column pitch); side components (signers, payers, invoices) above or below their partner. Use the vocabulary shape when a component is one (a person signing, a table of rows), in this page's colours: pass `kind="today"` or `kind="added"`.
3. Edges with verbs; note line `l1_note` "Solid line = always · dashed line = sometimes."

**Layer 2 (prefix `l2_`)**

1. Propose each sub-entity with its reason in one line ("Contract line: what was agreed per product, so prices can change over time"). Typical candidates: who pays, what was agreed per item, what things cost, line items under a header.
2. After approval: `y = page.bottom() + 80`, panel `l2` titled with what the layer answers ("Layer 2 · who pays, what was agreed, what it costs"), then the boxes and edges inside it. The reasons from step 1 go in the DOC Layer 2 tab, not on the boxes.

**v3 (prefix `v3_`)**

1. Propose the four groups one at a time, each grounded in [principles.md](../references/principles.md):
   - Statuses: which parallel tables collapse into a status, and each status path.
   - Change log: one Changes table with record, field, old → new, effective date, who, status scheduled → applied / cancelled. On the page: one mid-blue (`track`) `cylinder()` "Changes" with dashed arrows from the records it logs; the field list goes in the DOC v3 tab.
   - Contacts, addresses and groups: separate tables, no fixed count; groups where several records share one outcome (invoice groups).
   - Lookups: one grey box listing the small reference tables.
2. After approval: panel `v3` "v3 · the complete picture", then a grid of up to 7 columns (280 px pitch) and 4 rows (150 px pitch). Route long edges through the gaps with points. Lookups as one grey `group()` holding a small box per lookup table.

**Explanations (prefix `x<N>_`, Explanations page)**

1. Number panels in order of asking. Panel `x<N>` titled "Explanation N · <the question, under 10 words>". No sub-line paragraph: the idea in sentences goes in the DOC Explanations section.
2. Three parts, each a picture, not a paragraph:
   - **Draw the issue.** What goes wrong today, as shapes: the parallel tables as two cylinders side by side, the copied column as the same chip in two places, the missing piece as a `missing` (dashed red) shape. Real names from the project, a few words each.
   - **Draw the example.** The same case done the right way: boxes and arrows, a `decision()` tree, or database rows with `grid()` (light blue = default or inherited, amber = own value, grey = empty).
   - **The rule bar.** One `rule()` at the bottom: "Rule: <one line>". The only sentence in the panel.
3. Place it at `page.bottom() + 120`. If inserting above an existing panel, `shift_below` the later panels first.

## Report

Per [SKILL.md](../SKILL.md) Report: what the layer added, both links, the next question.
