# Stage 3: Database fields and Database map

## Purpose

Turns the approved v3 ontology into tables and fields, next to the database as it is today, shows how the v3 tables link, and maps every old table to its new home.

## Instructions

- Read today's fields from the code (models and migrations), never from memory. Note the date read in the subtitle.
- Confirm the v3 table list with the user before writing any fields.
- One row per field in `table()`. Write each link field with its target in bold: `account_id <b>→ accounts</b>`. Never draw an arrow from a table row (`<table>_r<i>`): rows are 20 px tall, so the arrows run along table edges and on top of each other. Lint flags it. The links are drawn once, in "How the tables link".
- Group long tables with `section` rows (e.g. "Status and approval", "Billing defaults").
- Open each page with its overview (prefix `ov_`) before any field table: the reader sees the shape of the database first, the fields second.
- Field rows are names only. Purposes, reasons and trade-offs go in the DOC Database tab.

## Workflow

**Database fields page**

1. Page header (prefix `page_`): `page_title` "Database fields" and a `key()` with the origins used.
2. Overview, panel `ov` "v3 at a glance": the v3 tables as `cylinder()` shapes (`new` for new, `today` for kept) with arrows for the main links, at most about 7 shapes. With more tables, group them by area in `group()` containers (one per area, the tables inside) and draw the links between areas.
3. Today section, prefix `db_`, at `page.bottom() + 120`: heading `db_head` "Today · every table and field, read from the code on <date>", a `legend()` of the origins used, then one `table()` per table, kind `today`, rows by origin:
   - `plain`: unchanged
   - `added`: renamed (say "(was old_name)")
   - `remove`: to remove
   - `external`: copied from or owned by an external system
   Lay tables in columns (360 px wide, 400 px pitch), related tables side by side.
4. Bottom section, prefix `v3db_`, at `page.bottom() + 120`: heading `v3db_head` "v3 · every table and field after the restructure", sub-line, legend, then one `table()` per v3 table (kind `new` for new tables, `today` for kept ones), rows by origin:
   - `today`: exists today
   - `added`: renamed or moved
   - `new`: new
5. "Gone in v3" `group()` `v3db_gone` (kind `lookup`) under the v3 tables: one small grey box per table that disappears, labelled "old table → where its data went".
6. "How the tables link", prefix `rel_`, at `page.bottom("v3db") + 120`: sub-line `rel_sub` (a `text()` cell, 13 px grey) "Arrow = link field, from holder to target. Dashed = can be empty.", then `panel()` `rel` "How the tables link" under it. Every v3 link field is drawn here once; the overview shows only the main links.
   - One `cylinder()` per v3 table, `rel_<table>`, `parent="rel"`, about 190 x 70, 11 px bold name, same `kind` as its v3 table. Pitch 300 px so labels fit between shapes.
   - Lay the shapes out in ontology order: the main chain on one row, left to right as the ontology reads; lookups and shared tables (formats, channels, pillars) on a row above; child tables (highlights, join tables) on a row below, under the table they belong to.
   - One edge per link field, `rel_e<N>`, `parent="rel"`, from the holding table to its target, labelled with the field name only ("concept_id"). `dashed=True` when the field can be empty. A table linking to itself says so in its label ("made_from: itself") instead of a loop.
   - Neighbours connect straight. Every longer arrow gets its own lane: set `exit` and `entry` on the shape sides facing the lane, and `points` at a lane y 30 px apart from the next one (above the top row or below the bottom row), so no two arrows share a line and none runs along a shape it does not connect. Size the panel so the outer lanes stay inside it.

**Database map page (prefix `map_`)**

1. Page header (prefix `page_`): `page_title` "Database map · today → v3" and a `key()`: light blue = today, green = v3 target.
2. Overview, panel `ov`: one `cylinder()` "Today · N tables" and one "v3 · M tables" joined by one arrow, plus at most five chips for the biggest moves ("3 tables → 1 status").
3. Detail, prefix `map_`, below the overview:
   - Left column x=40: one box per today table or column group (`map_t<i>`, 360 x 32+). Right column x=760: one box per v3 table (`map_g_<name>`, 320 wide, tall enough to sit beside all its sources).
   - One edge per source to its target, labelled with what happens: "stays", "renamed", "status: draft", "become contacts", "merged", "replaced", "kept read-only".
4. An "Outside the ontology, unchanged" grey `group()` at the bottom, one small box per table the restructure does not touch.
5. "Why v3 is better" and the **Trade-offs** (migration work, renamed tables touching integrations, things to retest) go in the DOC Database tab, beside the embedded map, not on the page.

## Report

Per [SKILL.md](../SKILL.md) Report, plus the count of tables today vs v3.
