# Hands-on QA

## Purpose

Prove the merged work in a real client after deploy, find what tests missed, and leave no test residue behind. Runs only within the mandate, or with the user's permission, for deploy, browser, simulator or computer use.

## Instructions

- Read the project's testing guide first (AGENTS.md, CLAUDE.md, or a testing skill if the project has one).
- Keep every token and code inside the command or page that uses it. Mint dedicated test tokens, name them so they are recognizable, and revoke them at the end.
- Never run a dev server against the user's live data. Copy data into your own worktree and start the server there.
- Record every PID you start and every test object you create, as you create it. Cleanup uses that list.
- Withdraw a false alarm explicitly in the next update instead of dropping it silently.
- Stop at diagnosis. Fixes go to a fix thread, not into this thread's hands-on session.

## Workflow

1. **Credentials.** Start from PLAN's `Environment` section. Look in the stores the user named and the project's own `.env`; ask before searching other projects, shell rc files or CLI configs. Print variable names only (`grep -oE '^[A-Z0-9_]+=' <file>`). Load values without executing the file, inside the command that needs them: `VAR1="$(sed -n 's/^VAR1=//p' <file>)" <cmd>`. Verify access with a read-only call (`whoami`, a list endpoint) whose output does not include the secret. Pipe secrets into CLIs over stdin. If only the user has it and the consuming tool accepts a `secretRef`, use `request_secret`; otherwise ask the user to place it in a local store.
2. **Identity check.** Re-read anything that grants access (allowlisted emails, domains, account ids). Treat a likely typo that would grant access to a third party as a blocker: use the safe reading and tell the user.
3. **Deploy.** From a fresh worktree on the base branch: build, run remote migrations, deploy, set secrets. Commit any deploy-generated config (database ids, README steps) through a PR so the repo matches production. Smoke test the live endpoint: status codes, security headers, one real end-to-end action (for example a sign-in email, confirmed through the provider's API).
4. **Part A, the standalone product.** Open the live URL in the Browser panel. If the panel is not visible, screenshots fail but `preview_evaluate` and typed locators still work; continue at DOM level and note that screenshots need the user to keep the panel visible. Walk every slice as the user would. Act as the agent through the real API or MCP endpoint from inside the page, so the token never leaves it. After each action, check the open editor updated live, then reload to check persistence.
5. **Part B, the integration.** In your own worktree: seed data (the project's dev-database seed or migrate command), start the dev server in the background, record its PID, read real ports from the runner log, take the pairing URL from the log without posting it. Connect the feature with a test token. Run one real agent turn on a provider that differs from your own, and check every promised effect (auto-open, timeline card, toast).
6. **Diagnose.** When an effect is missing, narrow it down layer by layer: does the data exist at the source, what was stored (open the dev database read-only, `sqlite3 -readonly "file:<db>?mode=ro"`), does the real function return the right answer on that stored data, does the client have its config. Write down what is ruled out with evidence; that list goes into the fix brief.
7. **Hand off.** Rank confirmed bugs, launch the fix thread with the fix brief, send the final QA report.
8. **Re-test.** After the fix merges: redeploy, re-run only what failed and what was blocked (for example steps that need the panel visible or a simulator build).
9. **Clean up.** Revoke test tokens, delete test projects and documents, stop each dev server by its recorded PID (confirm the PID's cwd is your worktree first), and list anything left on purpose. Never kill by name or pattern.
