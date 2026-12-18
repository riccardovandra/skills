# Data-design defaults

Defaults that came out of restructuring a real operations dashboard. Propose them unless the project gives a reason not to; when one decides something, name it.

## 1. One table per real thing; a status instead of parallel tables

A draft, planned or archived version of a thing is the same thing in another state.

- `draft_invoices` becomes `invoices.status` draft → approved → sent → paid.
- `projected_orders` becomes `orders.status` planned → released → sent.
- `backlog` and `onboarding_forms` become `contracts.status` to onboard → draft → active → ended.

## 2. Scheduled changes live in the change log

One `changes` table: one row per changed field, with record, field, old → new, effective date, who, and status scheduled → applied / cancelled. Scheduled rows can be edited or cancelled; applied rows are locked. Exception: values that are priced or counted over time (prices, quantities) are dated rows on their own table (Contract lines with valid from, valid to).

## 3. Defaults and overrides on the same column

The same column sits on the parent (Contract) and the child (Location). An empty child cell follows the parent: effective value = child if set, else parent. No separate overrides table. "Reset to default" empties the child cell. Before a default changes, show who follows and who keeps their own value. Explain it with database rows on the Explanations page (contracts row, locations rows with empty and filled cells, a "what the system uses" grid).

## 4. Keep external systems neutral

Records sent to another system carry neutral fields: `sent_via`, `external_id`, `external_number`, `external_status`, `external_url` (plus `last_synced_at`, `last_error`). Lookups hold each system's id in its own column (`xero_tax_rate_id`, `quickbooks_tax_rate_id`). Switching Xero to QuickBooks is then a cutover date, not a rebuild.

## 5. Lookups in their own small tables

Reference lists get a table each: holidays, ledger accounts, VAT categories, regions. Never hard-code them or keep them in a settings blob.

## 6. Contacts and addresses as separate tables, no fixed count

A contact or address belongs to its owner (Account or Partner, Location) with a role or type, as many as needed. No `contact_2_email` columns and no contact fields copied onto other records.
