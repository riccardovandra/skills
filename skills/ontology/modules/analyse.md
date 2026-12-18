# Stage 0: Analyse the codebase

## Purpose

Builds a working understanding of the business from its code, so the first proposal and every later question are sharp. The output is a proposal, not a report.

## Instructions

- Read before asking. Ask the user only what the code cannot answer.
- Delegate the sweep to one Explore agent when models plus services exceed about 60 files; give it the checklist below and ask for the inventory shape, not file dumps.
- Leave out internal and admin tables (users, auth, bug reports, outbox, job logs, operating costs) unless the business talks about them; list them once under "outside the ontology".
- Treat model docstrings and comments as claims, not facts: they often state an older or hoped-for ontology. Check them against the columns and the services.
- Keep the inventory in your working notes. Show the user only the proposal and the questions.
- Name things the way the business does (from UI labels, docs, client language), not the way tables are named. Note where the two differ: that is often a finding.

## Workflow

1. **Sweep.** Find and read, in this order:
   - Data model: ORM models (`app/models`, `models.py`, `schema.prisma`, `*.entity.ts`, `db/schema.*`), migrations (`alembic/versions`, `migrations/`, `supabase/migrations`, `*.sql`). List every table with its key columns, foreign keys, status or type columns, and columns that look copied between tables. When a migration is half done (old and new columns or tables side by side, review tables feeding a new structure), note both and the direction of travel: the new side shows where the business is heading.
   - External systems: API clients and integrations (`clients/`, `integrations/`, `services/*_client.*`, SDK imports, env var names such as `*_API_KEY`). For each: what it holds, which direction data flows, how often.
   - Services and business logic: what creates, changes or deletes each main table.
   - Automations: n8n workflow JSON or webhook routes, cron and scheduler config (`crontab`, `celery beat`, `APScheduler`, `vercel.json` crons, GitHub Actions schedules), queue consumers.
   - Docs: README, `docs/`, ADRs, any client notes or glossary.
2. **Inventory** (working notes, not shown): tables with purpose; external systems with direction; automations with trigger; smells (parallel tables for one thing such as `draft_*` or `projected_*`, copied columns, fixed-count columns such as `contact_2_email`, ids from a retired system, settings tables keyed by name).
3. **Find the real things.** Group tables into the 5-7 things the business would name: who buys, what they agreed, where or for whom it is delivered, what moves, what is sold, what is charged. Several tables often describe one thing; one table sometimes holds two. Keep layer 1 to what fits in one sentence about the business; supporting things (who pays, line items, costs, contacts) wait for layer 2 unless they are central to how the business works.
4. **Propose.** Show the user:
   - One plain sentence with the verbs, e.g. "An Account signs one or more Contracts for one or more Locations; a Partner can sign the Contract; each Location receives Orders that contain Products; Invoices bill those Products."
   - The components as a short list: name, one-line meaning.
   - Nothing else from the inventory unless it changes the proposal.
5. **Ask the open points** one at a time, multiple choice with a recommendation, e.g. "Is a Partner its own thing, or a kind of Account? (a) its own thing, recommended: it signs for several customers; (b) an Account with a flag."
6. **Keep the external systems list** for the Data sources tab at stage 1.

## Report

The proposal sentence, the component list, then the first open question. Nothing more.
