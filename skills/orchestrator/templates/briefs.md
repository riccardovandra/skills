# Briefs and reports

A worker thread knows only its brief and what it can read. Point to files by absolute path; never paste the plan. Keep the shared preamble and footer identical across a wave so workers behave the same.

## Slice brief

```markdown
You are building slice S<n> ("<name>") of <project>, <one line on what the project is for the user>. Read first, from the main checkout (gitignored, read-only for you): `<PLAN absolute path>` and, if it exists, `<HANDOFF absolute path>`. Follow AGENTS.md in your worktree. <Other slices running in parallel and their seams>; stay inside your seam (<exact files>) to avoid conflicts.

## Goal
<The user-visible outcome, with the user's own reference if they gave one (screenshot, product, example).>

## Scope
- <Concrete behavior, one bullet each, naming files, routes, events or schemas where known.>
- <Seams to leave for later slices, by file.>
- <Explicit out-of-scope items.>

## Setup
Your worktree has no `<gitignored env files>` and no installed packages. First copy `<env files>` from `<main checkout absolute path>`, then run `<frozen install command>`. In zsh a variable holding a command with arguments is not split into words: use a shell function, not `S="tool --flag"; $S`. Start anything that must outlive this thread (a crawler, a worker) with `nohup`, write its PID to `<path>.pid`, and put its start and stop commands in your hand-off.

## Verifying
Focused tests for <the logic that can break> via `<test command> <files>`; targeted typecheck for <package> only, no repo-wide checks. Exercise <endpoints/flows> locally against an empty dev database, with test data tagged `s<n>-fixture` so it can be found and deleted. No browsers or computer use. Keep your dev server running until the orchestrator says "merge"; stop any other short-lived process by its PID.

## PR, merge, hand-off
- Imperative commit messages with the attribution trailer. PR on <repo> only: `gh pr create --repo <owner/repo> --base <base>`, title `<conventional title>`. Body: problem, approach, verification, then the model and harness. Call `link_pull_request` with the URL.
- <With orchestrator verification: when the PR is ready, `t3_thread_send` to `<ORCH_ID>` "S<n> ready for verification" with the PR URL, review result, a running dev server URL and its PID, and the fixture ids, then wait for "merge". | Without it: skip this step.>
- Before merging, update from `origin/<base>` (other slices may have merged), resolve conflicts, re-run your tests. <Merge yourself with `gh pr merge --merge` (authorized) | Stop after opening the PR.> Delete your `s<n>-fixture` data and stop your dev server.
- Then `t3_thread_send` to threadId `<ORCH_ID>` a message starting "S<n> done" with: PR URL, merge SHA, new interfaces (routes, events, functions with signatures, schema), exact file paths for seams, how to run it, anything left undone or surprising.
- If blocked on a decision (a new dependency, a design fork), send "S<n> blocked: <question>" and wait. Do not add any package that is not already in the lockfile.
- Then finish.
```

Foundation slices add a "Seams for wave <n+1>" scope item, put an owner comment naming the owning slice in each stub file, and ask for the full contract in the hand-off. Relaunches in an existing worktree add "First run `git fetch origin && git merge origin/<base>`."

## Fix-thread brief

```markdown
Fix <k> bugs that the orchestrator's hands-on pass found in <project>. Context: <PLAN path> (read-only), AGENTS.md, and the merged PRs <range>. Do not deploy; the orchestrator redeploys after your merge.

## Bug 1 (most important): <symptom in one line>
Reproduced on <environment>: <exact steps and observed result>.
Already ruled out:
- <Component>: <evidence that it works, for example "returns the correct event when fed the exact stored item">.
So the break is between <A> and <B>. Likely suspects: <files/functions>. Find the real cause with a test that runs the actual path, fix it, and check <other naming/provider/surface> through the same path. <Surface X> uses the same code; confirm whether it was affected and fix it too.

## Bug 2: <symptom>
<What was meant to exist (slice, PR), where the gap is, the expected behavior and constraints.>

## Verify, PR, hand-off
Focused tests and targeted typecheck. Known pre-existing failures to ignore: <list>. No browsers and no dev servers; the orchestrator re-tests in a real client. PR on <repo>, `link_pull_request`, merge `origin/<base>`, re-run tests. <Merge yourself with `gh pr merge --merge` (authorized) | Stop after opening the PR.> Then `t3_thread_send` to `<ORCH_ID>` a message starting "QA fixes done" with the PR URL, merge SHA, root cause of bug 1, and which surfaces were affected. If blocked, send "QA fixes blocked: ...". Then finish.
```

## Relay message (to a running sibling)

```markdown
Orchestrator update: S<m> (<name>) merged as PR #<n> (<short sha>). Merge origin/<base> before you open or merge your PR. Changes relevant to you:
- <New function or route with signature, and what to do with it.>
- <Changed behavior or error shape, and how to adapt.>
Everything else in your brief stands.
```

## Mandate request (step 3, sent once with the plan)

```markdown
The plan is ready: <PLAN link>. To run it to the end without stopping you, I need this mandate once. Reply "approve all" or change any item.
1. **PRs:** to <owner/repo>, base <base>.
2. **Merge:** workers merge <slices> after review and my verification; <slices> wait for your review. Recommend: <...>.
3. **Deploy:** to <environment, from Environment> <after each merge | after each wave | at the end>. Recommend: <...>.
4. **Schedule:** start any slice as soon as its dependencies merge, up to <cap> at once. Recommend: yes.
5. **Config:** set <plan-approved values> on <environments>. Recommend: yes.
6. **Spend:** at most <amount> on paid calls during the build. Recommend: <...>.
7. **Browser checks:** I verify each slice in a browser on its own dev server. Recommend: yes.
8. **Human gates:** <gate>: you get <what>, it unblocks <slice>.
Always yours, unless named above: spend above the cap or a new paid service, deleting remote or production data, sending email or messages, new dependencies, scope changes. Nothing else stops the run.
```

## Decisions needed (one per wave)

```markdown
Decisions needed (<k>). Everything else keeps running.
1. **<Gate>:** <what to look at, with link>. Recommend: <...>. Reply "<short reply>".
While these wait: <what is running or merging now>.
```

## Wave report

```markdown
<Wave 1: "Wave 1 is running:" | later waves: "<Previous slice> is merged as [PR #n](url), and wave <k> is now running in parallel:">
- [S<n>: <name>](t3-thread://v1/<threadId>): <what the user gets, one line>.
...
<What starts next and on which merge.> <Anything that needs the user, numbered.>
```

## Merge report

```markdown
S<n> (<name>) is merged as [PR #n](url):
- **<Feature>:** <what the user can do>.
Not done / not checked: <gaps, including "not tried in a browser yet">.
Merged so far: <list>. Still running: <list>. <Next wave trigger.>
```

## Final QA report

```markdown
<Outcome in one sentence with the live URL.> <One line: bugs found and that a fix thread is on them.>

**Deploy**
- <Where each credential came from, by location only, and that no value appeared in chat.>
- <Identity or config corrections made and why.>
- The repo matches what's deployed ([PR #n](url), merged).

**What works in a real browser**
- **<Area>:** <what was done and seen>.

**Bugs found** (being fixed in [<fix thread>](t3-thread://v1/<threadId>))
1. **<Most important>:** <symptom and how far it was narrowed down>.

**Not tested yet**
- **<Area>:** <why, and what is needed from the user>.

<Next steps, including the cleanup this thread will do.>
```
