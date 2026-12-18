# Stage 4: Workflows

## Purpose

Shows each workflow running on the v3 data structure: what starts it, its steps, the tables and fields each step reads and writes, and the status changes it causes. This makes clear how every workflow depends on and changes the data.

## Instructions

- Build the workflow list from the code (automations found in stage 0), then confirm it with the user before drawing.
- Draw against the v3 tables and fields. When a workflow works differently today, say so in one line in its lane title or the doc, not as a second drawing, unless the user asks for a today version.
- Use exact `table.field` names from the Database fields page; the reads, writes and status chips are field lists, exempt from the word cap. A field a workflow needs that is not on that page is a finding: raise it and add it to the v3 tables on approval.
- Keep steps to what changes data or calls a system; 3-7 steps per workflow. Step labels are a verb and an object ("send orders"), not a sentence; the step-by-step prose goes in the DOC Workflows sub-tab.

## Workflow

1. **Propose the list.** One line per workflow: name, trigger, what it is for. E.g. "Release orders: n8n cron every morning; sends planned orders to the warehouse." Group by trigger type (scheduled, webhook or event, person in the app). Ask one question to confirm or adjust.
2. **Per workflow, collect** from the code: trigger, steps in order, per step the reads (`table.field`), writes (`table.field`) and status changes (`table.status from → to`), external systems called.
3. **Page header** (prefix `page_`): `page_title` "Workflows · how each process reads and changes the data" and `key()` (prefix `wfl`) with `external` trigger, `today` reads, `new` writes, `added` status.
4. **Overview**, panel `ov` "All workflows": one box per workflow (its name) with its trigger shape before it (charcoal for a system, `person()` for someone in the app), and arrows to the 3-5 core tables as `cylinder()` shapes they write. At most about 7 shapes; with more workflows, group them by trigger type in `group()` containers.
5. **Draw** each as one lane with `page.workflow()`, prefix `wf<N>` (lane id `wf<N>`, children `wf<N>_...`), stacked at `page.bottom() + 60`:
   - trigger kind `external` (charcoal) for n8n, cron, webhooks or another system; `plain` for a person in the app
   - steps white; reads chips light blue; writes chips green; status chips amber
   - lane title "Workflow N · <name>"
6. **Cross-check** at the end: every status path on the Ontology v3 page should be moved by some workflow. List any status no workflow moves and any table no workflow writes; ask the user whether each is manual, missing or not needed. Record answers as decisions.

## Report

Per [SKILL.md](../SKILL.md) Report, plus the cross-check result.
