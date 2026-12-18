# Diagram style

## Visual rules

The diagram explains with pictures. A reader should get the point from shapes, positions, arrows, grouping and colour before reading any label.

- **Overview first.** Every page opens with the broad picture at eye level: the main parts of the thing being built and how they connect, at most about 7 shapes. Detail panels come below it, only when the stage needs them or the user asks to go deeper.
- **Text budget.** A label names a thing; it does not explain it. Target about 8 words, hard cap 12 (lint flags more). Text cells (title, headings, sub-lines, notes), the one-line rule bar and workflow field chips are exempt; never use a text cell for a paragraph.
- **Prose goes in the doc.** Reasons, trade-offs, examples in sentences and "why" answers live in DOC beside the embedded part, never in a diagram box.
- **Show, don't tell.** Before writing a label, ask which shape, arrow or grouping could say it. Three rows of a table say "many" better than the word "many".
- **Key at the top.** Each page that uses shapes or colours starts with a `key()` chip row naming only the ones on that page. It takes shape names, `group`, `rule` and colour kinds.
- **One section, one part.** Draw each section inside a `panel()` whose title is short and unique on its page. DOC embeds the section by that title (`part:`). Exception: the Database field tables (`db_`, `v3db_`) and the map detail (`map_`) sit loose on their page and are embedded as the whole page.

## Shape vocabulary

| Shape | Helper | Means |
|---|---|---|
| cylinder | `cylinder()` | database table, or a set of rows |
| page with folded corner | `doc()` | context file (read whole by an agent) |
| hexagon | `agent()` | an AI agent |
| stick figure | `person()` | the user or another human |
| ellipse | `goal()` | a goal or outcome |
| rhombus | `decision()` | a decision; label the arrows out "yes" / "no" |
| funnel (flipped trapezoid) | `query()` | a query or filter |
| container with small bars | `group(bars=3)` | many of these (put the count in the title: "Feedback ×40") |
| dashed, muted red | `kind="missing"` | missing today (any shape) |
| rounded box | `box()` | anything else: a component, a step |
| brand-blue bar | `rule()` | the one-line rule of an Explanations panel |

## Colours

The default palette (light). Brand blue is `#2E62D1`. To use your own brand, change the values here and in the palette block at the top of HELPER together. `kind` is the name to pass to every helper (`box()`, `table()`, the shape helpers). Text is ink `#14131B` unless the table says white; every pair is 4.5:1 or better.

| Colour | Fill / stroke | `kind` | Means |
|---|---|---|---|
| light blue (tint) | #DBE5F7 / #3A5FB5 | `today` | exists today (Ontology: carried from the layer above) |
| amber | #F9ECD6 / #8A5A0B | `added` | added or changed (Ontology: added in this layer) |
| green | #D9F0E5 / #217F52 | `new` | new |
| mid blue | #7BA3E8 / #3A5FB5 | `track` | change tracking |
| charcoal, white text | #2D3038 / #2D3038 | `external` | external system |
| muted red | #F6DEDB / #A63D3D | `issue` | the issue today |
| muted red, dashed | #F6DEDB / #A63D3D | `missing` | missing today |
| muted red, italic | #F6DEDB / #A63D3D | `remove` | a field or table to remove (Database fields) |
| grey | #E4E7ED / #5F6470 | `lookup` | lookups, neutral notes, Gone in v3 |
| white | #FFFFFF / #5F6470 | `plain` | example values, workflow steps |
| brand blue, white text | #2E62D1 / #3A5FB5 | `brand` | goals, the rule bar |

Amber and green are tints over white. **Semantic exception:** the palette has no error colour, so muted red (`issue`, `missing`, `remove`) is derived for those meanings only. Keep it rare: a page with more red than blue is telling, not showing.

On the Ontology page only light blue, amber, mid blue and grey are used, and amber means "added in this layer", never "new to the system". Arrows are charcoal `#2D3038`; panel borders grey `#CDD2DB`; sub-lines and notes `#5F6470`.

## Pages and id prefixes

| Page | Sections (prefix) |
|---|---|
| Ontology | `page_` (title, sub-line, key), `l1_` (the overview), `l2_`, `v3_` |
| Explanations | `x1_`, `x2_`, ... (`x2f_`, `x4d_` for an added part of one panel) |
| Database fields | `page_`, `ov_` (overview), `db_` (today), `v3db_` (target), `rel_` (how the tables link) |
| Database map | `page_`, `ov_` (overview), `map_` |
| Workflows | `page_`, `wfl_` (key), `ov_` (overview), `wf1`, `wf2`, ... |

Every cell id starts with its section prefix. Edge ids: `<prefix>e<N>`. Table rows: `<table id>_r<i>`; never an edge end.

## Layout

- Top-down: page header and key, then the overview, then detail sections stacked below. A new section starts at `page.bottom(<previous prefix>) + 80` (Ontology), `+ 60` (workflow lanes) or `+ 120` (other pages).
- To insert a section above others, `shift_below(y, dy)` first, then draw.
- Left margin x=40. Content width about 1400-1700 px; Database pages can be wider.
- Box 200-220 x 70-86; column pitch 280; row pitch 150 on the Ontology page.
- Title 24 px, section heading 18 px bold, sub-line 13 px grey, notes 11-12 px grey.
- Leave 60 px or more between boxes for arrow labels; route long arrows through the gaps with points.
- Arrows connect shapes, never table rows. Two arrows never share a line; an arrow never runs along the side of a shape it does not connect. Give each long arrow its own lane, 30 px from the next.
- An arrow to or from a container (`panel()`, `group()`) is pinned to the container's side, e.g. `exit=(0.5, 1), entry=(0.5, 0)`. Lint flags a break of this rule or the one above.
