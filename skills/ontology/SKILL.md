---
name: ontology
description: Takes a business and its codebase from "what is it" to a finished target data structure, drawn as a multi-page Draw.io diagram with a plain-language explainer doc, one approved stage at a time. Use when the user says "/ontology", "map the data structure for X", or wants to design or restructure a data model.
argument-hint: "[repo path] [stage]"
---

# Ontology

## Purpose

Takes a business and its codebase from first understanding to a target data structure with the user, interactively. Produces two linked documents per project: a Draw.io diagram, the main artifact, with the pages Ontology, Explanations, Database fields, Database map and Workflows; and an explainer doc, its reading companion, that embeds each part of the diagram with the plain-language explanation beside it.

## Requirements

- Python 3 (standard library only) for HELPER.
- Built for UP Docs (https://github.com/riccardovandra/up-docs): the diagram lives in UP Docs as a Draw.io diagram and the explainer as an UP Docs doc, through its MCP tools (`list_projects`, `list_drawio`, `read_drawio`, `prepare_drawio_upload`, `list_docs`, `create_doc`, `read_doc`, `edit_tab`, `write_tab`, `create_tab`, `format_guide`). In T3 Code, `docs_cloud_project` gives the project key.
- Optional: the draw.io desktop app, to render a section to PNG and look at it before each upload.
- Without UP Docs: follow [Local mode](#local-mode). The process, stages and rules stay the same; only where the two documents live changes.

## Variables

- $ARGUMENTS: optional repo path (default: the current project) and optional stage to resume at
- HELPER: `${CLAUDE_SKILL_DIR}/scripts/drawio.py`, the Draw.io builder and linter (standard library only). If `${CLAUDE_SKILL_DIR}` is not set, use the directory this SKILL.md is in.
- WORK: `<scratchpad>/ontology/<project-slug>/`, versioned `.drawio` files (`v01.drawio`, ...) and one generator script per change (`s1_layer1.py`, ...). Use a temporary folder if your harness has no scratchpad.
- DIAGRAM: the project's Draw.io diagram, "<Project> - Data Structure"
- DOC: the project's explainer doc, "<Project> - Data Structure explained"

## Instructions

- Run one stage at a time: present the proposal, wait for the user's approval, then draw. Never draw an unapproved stage.
- Ask one question at a time, multiple choice when it helps, recommendation first.
- Use stage 0 findings to sharpen proposals and questions. Never present them as a wall of text.
- Follow the defaults in [principles.md](references/principles.md) when proposing structure; name the principle when it decides something.
- Draw visual first, per the Visual rules in [style.md](references/style.md): shapes, positions, arrows, grouping and colour carry the meaning; labels are a few words (about 8, cap 12); reasons and explanations go in the DOC, never in a box.
- Draw top-down: every page opens with an overview of at most about 7 shapes (the main parts and how they connect). Add detail panels below it only when the stage needs them or the user asks to go deeper.
- Build the DIAGRAM part first, then write its DOC section around the embedded part.
- Use only the palette in [style.md](references/style.md). Keep "exists today / new" markings off the Ontology page; colour there means only "added in this layer".
- Add no sub-entities until the user opens the next layer.
- Answer every "why do we need X" with an Explanations panel and its Explanations tab section, not only in chat.
- Edit diagrams only through HELPER and the loop in [drawio-loop.md](references/drawio-loop.md): keep cell ids stable and prefixed per section, lay sections out vertically, lint and render the changed section and look at it before every upload, fix every upload warning.
- Never write to a diagram or doc that is not this project's DIAGRAM or DOC.
- Record each decision in the DOC Decisions tab and each open question for the client in its Questions for client tab when it happens. Keep both out of the diagram.
- After every upload, give the diagram link and the doc link and say in 2-4 lines what changed.
- Write plain language, no jargon, no emoji, in chat, diagram and doc.

## Context Map

- [modules/analyse.md](modules/analyse.md): stage 0, read when starting or re-analysing
- [modules/ontology-layers.md](modules/ontology-layers.md): stages 1-2 and Explanations panels
- [modules/database.md](modules/database.md): stage 3, Database fields and Database map pages
- [modules/workflows.md](modules/workflows.md): stage 4, Workflows page
- [modules/explainer-doc.md](modules/explainer-doc.md): DOC tab structure and what each tab holds, read before creating or filling DOC
- [references/principles.md](references/principles.md): the data-design defaults
- [references/style.md](references/style.md): visual rules, shape vocabulary, colours, id prefixes, layout
- [references/drawio-loop.md](references/drawio-loop.md): read, edit, lint, upload, conflict retry
- HELPER: imported by generator scripts and run as a CLI (`new`, `info`, `lint`, `shift`, `remove`, `excerpt`), never edited per project
- DIAGRAM and DOC (read+write): the deliverables; the DOC Overview tab holds the current stage, so a later session resumes from it

## Workflow

1. **Locate.** Get the repo (argument or current project) and its UP Docs project key (`docs_cloud_project` in T3 Code, or `list_projects`). Look for an existing DIAGRAM (`list_drawio` for the project) and DOC (`list_docs`). If both exist, read the DOC Overview stage line and offer to resume there; otherwise start at stage 0.
2. **Stage 0, analyse.** Follow [analyse.md](modules/analyse.md). Ends with a candidate list of 5-7 components and one plain sentence of verbs, plus the open points as single questions.
3. **Stage 1, layer 1.** Confirm the components and verbs. Then ask once: new DIAGRAM and DOC, or extend existing ones (list them). Create or download per [drawio-loop.md](references/drawio-loop.md) and create the DOC skeleton per [explainer-doc.md](modules/explainer-doc.md). Draw layer 1 per [ontology-layers.md](modules/ontology-layers.md), upload, fill the Overview, Data sources and Layer 1 tabs.
4. **Stage 2a, layer 2.** Propose only the needed sub-entities, each with its reason. Confirm, draw under layer 1, upload, fill the Layer 2 tab.
5. **Stage 2b, v3.** Propose additions group by group: statuses, change log, contacts/addresses/groups, lookups. Confirm each group, draw under layer 2, upload, fill the v3 tab.
6. **Explanations, on demand at any stage.** When the user asks "why do we need X", draw a panel per [ontology-layers.md](modules/ontology-layers.md), upload, add the matching Explanations tab section.
7. **Stage 3, database.** Follow [database.md](modules/database.md): confirm the v3 table list, then draw the current and v3 fields, Gone in v3, How the tables link and the Database map. Upload, fill the Database tab.
8. **Stage 4, workflows.** Follow [workflows.md](modules/workflows.md): propose the workflow list from the code, confirm it, draw one lane per workflow, upload, fill one Workflows sub-tab per workflow.
9. **Wrap up.** Re-read the Decisions and Questions for client tabs with the user, set the Overview stage line to "complete", give both links.

After every stage that uploads: lint clean, picture checked, upload, warnings fixed, Overview stage line updated, both links given.

## Local mode

Use this when UP Docs is not available. Ask the user once where the files should live (default: `docs/data-structure/` in the repo) and call it OUT.

- DIAGRAM is `OUT/<project-slug>-data-structure.drawio`. Every step of [drawio-loop.md](references/drawio-loop.md) still applies, except: "Read" copies the current OUT file into WORK as the next version, and "Upload" copies the linted, checked version back to OUT. There are no upload warnings, so lint and the rendered picture are the only checks. Before copying back, check whether OUT changed since you read it (someone may have edited it in draw.io); if so, start again from the newer file.
- DOC is a folder of markdown files, one per tab from [explainer-doc.md](modules/explainer-doc.md) (`OUT/explained/01-overview.md`, `02-data-sources.md`, ...), sub-tabs as sections. Decisions and Questions for client are plain markdown tables.
- Where the doc embeds a diagram part, render that section to PNG instead (`HELPER excerpt` plus the draw.io CLI, as in drawio-loop step 5), save it as `OUT/explained/img/<page>-<prefix>.png` and link it from the markdown. Re-render the PNGs of every section you change. If the draw.io app is not installed, link the `.drawio` file and name the page and section to look at.
- Give file paths instead of links in every report.

## Report

- Lead with the stage just finished and what was drawn, in one sentence.
- Give the DIAGRAM link and the DOC link (file paths in local mode).
- Say in 2-4 lines what changed on which page and tab.
- Name any decision recorded and any new question for the client.
- On a new diagram in UP Docs, say the picture appears the first time the user opens it.
- End with the next stage's question.
