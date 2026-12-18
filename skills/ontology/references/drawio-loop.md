# The Draw.io edit loop

Every change to DIAGRAM goes through these steps. The upload steps use the UP Docs MCP tools; in local mode, see SKILL.md Local mode for what replaces Read and Upload. HELPER is `${CLAUDE_SKILL_DIR}/scripts/drawio.py`; WORK is the project's scratchpad folder.

## New diagram

1. `python3 HELPER new WORK/v01.drawio` creates the five empty pages.
2. Draw stage 1 with a generator script (below) into `v02.drawio`, then lint and look (steps 4 and 5 below).
3. `prepare_drawio_upload {title: "<Project> - Data Structure", projectKey}` (no diagramId), then run its curl with `--data-binary @WORK/v02.drawio`. Save the response; it carries `diagramId` and `version`.

## Change an existing diagram

1. **Read**: `read_drawio {diagramId, downloadLink: true}`; note `version`. Run the curl into `WORK/vNN.drawio` (the next number). The link works once, for 10 minutes.
2. **Check**: `python3 HELPER info WORK/vNN.drawio` shows the pages, the sections and their bottom y.
3. **Edit** with a generator script, one per change, named after the stage (`s2a_layer2.py`):

   ```python
   import sys
   sys.path.insert(0, "<skill dir>/scripts")
   from drawio import Diagram

   d = Diagram.load(sys.argv[1])
   p = d.page("Ontology")
   p.remove("l2")                      # clear everything this script draws, so it can re-run
   y = p.bottom("l1") + 80
   p.panel("l2", "Layer 2 · who pays", 40, y, 1400, 300)   # the part DOC embeds
   p.box("l2_billing", "<b>Billing company</b>", 320, 80, kind="added", parent="l2")
   ...
   d.save(sys.argv[2])
   print("\n".join(d.lint()) or "lint clean")
   ```

   Each script starts by calling `remove()` on every prefix it draws (including `page_` when it writes the page header), so it can run again on a newer download.

   Run: `PYTHONDONTWRITEBYTECODE=1 python3 s2a_layer2.py vNN.drawio vNN+1.drawio`.
4. **Lint** must say clean. Fix overflow by widening or heightening the box (or leave `h=None` to auto-size), and fix overlaps by moving the box. Fix a wordy box (more than 12 words) by cutting the label to a name and drawing the rest as shapes or moving it to the DOC, never by widening the box. Fix route issues (an arrow from a table row, two arrows on one line, an arrow along a box side) with `exit`, `entry` and `points` that give the arrow its own lane, and an unpinned arrow to a container by setting its `exit` and `entry` sides. Fix two sections with the same title by renaming one; DOC embeds parts by title.
5. **Render and look**, required before every upload. Lint only checks the parts of a route it can compute; the picture shows the rest.

   First find the draw.io desktop app: on macOS `/Applications/draw.io.app/Contents/MacOS/draw.io`, on Linux or Windows `drawio` on the PATH. If it is missing, say so to the user, do not install it, upload after a clean lint, and ask the user to look at the changed section in the diagram before the stage is approved.

   ```bash
   DRAWIO=/Applications/draw.io.app/Contents/MacOS/draw.io   # or: DRAWIO=drawio
   python3 HELPER excerpt WORK/vNN+1.drawio "<page>" <prefix>[,<prefix>] WORK/look.drawio
   "$DRAWIO" -x -f png -p 0 --crop -s 1 -o WORK/look.png WORK/look.drawio
   ```

   `excerpt` keeps only the changed sections, so the image is cropped to them. For a whole page use `-p <page index>` on the full file (0 = Ontology, 1 = Explanations, 2 = Database fields, 3 = Database map, 4 = Workflows) and `sips -Z 2000 WORK/look.png` if it is very large. Do not use `sips --cropOffset`; it returns the image uncropped. View the PNG with Read and fix anything a person could not follow: lines on top of each other, lines hugging a box side, labels colliding with lines or other labels, arrows whose start or end is unclear. Check the Visual rules in [style.md](style.md) too: the page opens with its overview, and no box explains what a shape could show. Re-run the generator, lint and look again until the picture reads cleanly.
6. **Upload**: `prepare_drawio_upload {diagramId, baseVersion: <version from step 1>}`, then `curl -sS -X PUT -H 'Content-Type: application/xml' --data-binary @WORK/vNN+1.drawio '<uploadUrl>' > WORK/resp.json`.
7. **Check the response**: read `warnings` in resp.json (absent = none). Each warning names the page and the box ("the text runs outside its box ... needs about 120 x 91 px", "A and B overlap"). Fix them in the script, re-run and upload again (the next version) until there are no warnings.
8. **Conflict**: `prepare_drawio_upload` refuses with `version_conflict` and a `currentVersion` when someone saved in between (often the user moving a box by hand). Go back to step 1, download the current file and re-run the same generator script on it. Before re-running, compare the section's cell positions with your last version; if the user moved cells by hand, keep their positions in the script or ask. Never upload over a newer version.

## Rules

- Keep cell ids stable across versions; comments and hand edits pin to them.
- Pin every arrow that starts or ends at a container (`panel()`, `group()`) to the container's side, e.g. `exit=(0.5, 1), entry=(0.5, 0)` for one stacked above the other. Unpinned, UP Docs routes it to the centre and warns that it runs through the container's children.
- Never compress the XML. Keep every page in the file you upload; a page left out is deleted.
- Never run a generator against another project's diagram.
