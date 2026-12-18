# The explainer doc

## Purpose

DIAGRAM is the main artifact; DOC is its reading companion. DOC explains in words what DIAGRAM shows, step by step and source by source, for the user and the client. Each tab embeds the matching parts of the diagram with the text beside each part, so one diagram save updates the doc.

The instructions below are for UP Docs (`t3-drawio` and `t3-table` blocks). In local mode (SKILL.md), keep the same tabs as markdown files, use rendered PNGs where a `t3-drawio` block would go, and plain markdown tables for Decisions and Questions for client.

## Instructions

- Build the diagram first, then the doc. Never write a DOC section for a part that is not drawn yet.
- Call `format_guide {topic: "diagram_doc"}`, `format_guide {topic: "drawio"}` and `format_guide {topic: "table"}` once per session before writing those blocks.
- Create DOC with its full skeleton at stage 1 (every tab, one-line placeholder each), then fill tabs as stages finish with `edit_tab` (replace the placeholder). Use `write_tab` only for a full rewrite.
- Open each tab with the page's overview part, then one heading per section: a `t3-drawio` block showing only that part (found by its panel title), then the text that explains it. The text carries what the diagram leaves out: reasons, trade-offs, examples in sentences.

  ````
  ```t3-drawio
  <diagram id>
  page: Ontology
  part: Layer 2 · who pays, what was agreed, what it costs
  Layer 2 adds who pays and what was agreed per product
  ```
  ````

- A section drawn without a panel (the Database field tables) is embedded as its whole page, with a caption naming the section to look at. If a panel is renamed, update its block's `part:` line.

- Write for a reader who has not seen the code: define every term where it first appears, no bare ids, short paragraphs. Use real examples from the project.
- Re-read a tab (`read_doc` with its tabId) before editing it if the user or the client may have changed it.

## Template

Tabs, in order (sub-tabs via `parentTabId`):

| Tab | Holds | Filled at |
|---|---|---|
| Overview | What the business is; the layer-1 sentence; how to read the colours; link to DIAGRAM; a "Stage:" line naming the current stage | stage 1, stage line every stage |
| Data sources (sub-tab per source: own database, each external system) | What it holds; which tables and fields come from it; direction and timing of sync; what changes in v3 | stage 1 from stage 0, extended at 3 and 4 |
| Ontology (sub-tabs Layer 1, Layer 2, v3) | Each component and verb explained; why each sub-entity or v3 addition exists, naming the principle; embed of the Ontology page | stages 1, 2a, 2b |
| Explanations | One section per question: the panel embedded as its part, then the issue, the example and the rule in prose | on demand |
| Database | The overview parts first; per table: purpose and notable fields; what moves where from today to v3; why v3 is better and the trade-offs; embeds of Database fields and Database map | stage 3 |
| Workflows (sub-tab per workflow) | The overview part on the parent tab; per sub-tab the lane embedded as its part, then trigger, steps, reads and writes, status changes in prose | stage 4 |
| Decisions | `t3-table`: date, decision, why, stage | whenever one is made |
| Questions for client | `t3-table`: question, for whom, status (open / answered), answer | whenever one comes up |
