---
name: orchestrator
description: Runs a multi-PR build from one coordinating thread that scopes the goal, splits it into slices, delegates each slice to a worker thread in its own git worktree, verifies the result hands-on and reports in plain language. Use when the user says "/orchestrator" or asks to orchestrate a feature that needs several PRs across worker threads.
argument-hint: "<goal>"
---

# Orchestrator

Resolve linked files relative to the directory this SKILL.md is in, and give workers absolute paths to them in their briefs.

## Requirements

Built for T3 Code (https://github.com/riccardovandra/t3code). It uses T3 Code's thread tools: `t3_thread_launch` (with a worktree strategy), `t3_thread_send`, `t3_thread_read`, `t3_thread_list`, `delegate_task`, `link_pull_request`, `request_secret`, and the Docs and Browser panels. It also needs `git` and the GitHub CLI (`gh`), signed in.

In plain Claude Code, without T3 Code: run each slice as a subagent in its own git worktree (the Agent tool with worktree isolation, or `git worktree add` plus a separate Claude Code session per slice), have workers write their "ready", "done" and "blocked" reports to a file under `.plans/` instead of `t3_thread_send`, and check those files and `gh pr view` instead of `t3_thread_read`. Open PLAN as a file. Everything else in this skill (scoping, slicing, the mandate, verification, the fix loop, the reports) works the same.

## Purpose

Turn one goal into shipped, verified work while this thread stays the single point of control. After the user approves the plan and the mandate, the run continues on its own and stops only at the human gates the mandate lists. This thread scopes and decides, writes the plan, launches one worker thread per slice, relays contracts between them, verifies the combined result in a real client, routes bugs to a fix thread, and reports in plain language. It writes little product code itself.

## Variables

- $ARGUMENTS: the goal, as typed after `/orchestrator`
- ORCH_ID: this thread's id; every brief tells workers to report back to it
- PLAN: `.plans/<goal>-plan.md` in the main checkout, gitignored and never committed, opened in the Docs panel when available. If `.plans/` is not gitignored, use `~/.t3/plans/<repo>/<goal>-plan.md` instead. It holds an `Environment` section (step 1) and a `Mandate` table (step 3).
- HANDOFF: `<PLAN dir>/<goal>-<slice>-handoff.md`, a contract file this thread writes from a foundation slice's "S<n> done" report, for the next wave to read
- MEMORY: `<goal>-project.md` in the harness auto-memory directory for this project, indexed in its MEMORY.md; record its path in PLAN

## Instructions

- Investigate before planning. Read the project's AGENTS.md/CLAUDE.md and check what the codebase already does for the goal; most "build X" requests are half built.
- Recommend, then ask. Each question round is a short numbered list, each item with your recommendation. Ask only what changes the plan; make non-blocking assumptions configurable and state them.
- Re-plan when user input changes the model (for example "other people will edit" means the master copy moves). Say in one line what changed and why.
- Never touch the user's checkout: no edits, stashes, commits or branch switches in the root checkout. The only writes allowed there are PLAN and HANDOFF under the gitignored `.plans/`. All code, tests and deploys run in worktrees from the base branch.
- Treat `/orchestrator` as the user's request for separate slice threads. Use `t3_thread_launch` with a worktree strategy for every slice that ends in a PR. Use `delegate_task` only for short child work with no PR (an investigation, a review round).
- Act inside the mandate in PLAN without asking: merges, deploys, launches and config values it covers. Ask only for steps outside it. These always stay with the user unless the mandate names them: spend above the cap or a new paid service, deleting remote or production data, sending email or messages, new dependencies, scope changes.
- Check before asking. Before asking whether something is done or true, check it yourself on every environment in PLAN's `Environment` section (local config, the production host over its recorded SSH alias, `gh`). Ask only what you cannot check, and say what you tried.
- A human gate never holds the run. While one waits, keep launching, verifying, merging and deploying everything that does not depend on it. Link gate material (drafts, PR links) in PLAN as soon as it exists, and ask for the decisions in the batched message from step 5.
- Write every question in the message text, each with a recommendation and a short reply to give. An AskUserQuestion prompt may repeat it but never replaces it.
- Ask before adding any dependency. Workers must stop and report "blocked" instead of adding one.
- Never put a secret in chat, a brief, a commit or a log. Find existing local stores first and read variable names only; load values inside the command that needs them. Use `request_secret` only for tools that accept a `secretRef`.
- Never trust a hand-off alone. Confirm merges with `gh pr view` and thread state with `t3_thread_read`; a worker can merge and then die before reporting.
- Before every launch, check for duplicates: `t3_thread_list` with `titleContains: <slice title>`, plus `git branch -a` and `git worktree list`. Reuse an existing worktree with `workspaceStrategy: {type:"existing_worktree", worktreePath:<absolute path from git worktree list>, branch:<branch>}` instead of relaunching.
- Keep PLAN and MEMORY current after every merge, so a restarted session can resume.
- Ask permission before browser, computer-use or simulator verification, unless the mandate grants it.

## Context Map

- [templates/briefs.md](templates/briefs.md): slice brief, fix-thread brief, relay message, mandate request, decisions needed, and report templates. Read before writing any brief or report.
- [modules/hands-on-qa.md](modules/hands-on-qa.md): deploy, live smoke test, browser QA on an isolated dev server, bug triage, cleanup. Read at the first deploy (step 5 or step 8).
- PLAN (read+write): environment, mandate, decisions made, slice table, status, still open. Workers read it; only this thread writes it.
- MEMORY (read+write): ORCH_ID, slice thread ids, merged PRs and lessons.

## Workflow

1. **Scope.** Restate the goal in one line. Investigate the code and existing features. Run the pre-flight environment check, read-only, from the deploy docs and real commands: where production runs and how it restarts, the SSH alias that works (test it with a harmless command), which database each environment uses and where the user's real data lives, credentials by variable name and store, where long-running jobs must run and how their results reach the database the app reads, which commit production runs, and config values that differ between environments. Write it to PLAN's `Environment` section. Treat any conflict ("the job runs here, the data lives there") as a scope decision now. Reply with the smallest scope that delivers the outcome, caveats, and what the user can try today without code. Ask the decisions that block planning.
2. **Plan.** Write the rest of PLAN (Environment is already there from step 1) and open it for the user (Docs panel when available): goal, decisions made, architecture in a few bullets, the slice table, still open. Slice rules:
   - One slice is one thread, one worktree, one branch, one PR.
   - Slices are vertical (a user-visible capability end to end), not layers.
   - A foundation slice runs alone first and must leave named seams (exact files) for the next wave.
   - Parallel slices in one wave own disjoint seams. Note each slice's dependency.
   - Defer anything that waits on an external condition (for example "sharing waits for a team").
   Table columns: `Wave | Slice | Depends on | Runs (alone/parallel)`.
3. **Collect the mandate.** With the plan, before wave 1, send the mandate request from [templates/briefs.md](templates/briefs.md) once and record the answers in PLAN's `Mandate` table: PR target repo; merge (which slices workers merge after review and your verification, which wait for the user); deploy (environment, and after each merge, each wave or at the end); schedule (start any slice once its dependencies merge, inside the concurrency cap); config (apply plan-approved values on every environment named); spend cap; browser verification; human gates, each with what the user receives and what unblocks it. Nothing outside the gate list and the steps Instructions keep with the user stops the run.
4. **Launch.** Launch every slice whose dependencies have merged, up to the concurrency cap; waves set the planned order, not a barrier. Fetch the base branch. Run the duplicate check. Launch each slice with `t3_thread_launch`, `workspaceStrategy: {type:"worktree", baseRef:<base>, branch:"feat/<goal>-<slice>", startFromOrigin:true}`, and a brief from [templates/briefs.md](templates/briefs.md). Launch every newly unblocked slice in one response. Save the new thread ids to MEMORY. Report the launch with a link per thread and one line on what each delivers.
5. **Verify and relay.** On "S<n> ready for verification", check the slice on the worker's dev server with its fixture ids (in a browser if the mandate grants it, otherwise through the PR, tests and API), then send `t3_thread_send` "merge", or send the bugs back to the same thread. Slices the mandate keeps for the user go into the batched gate message instead. On each "S<n> done":
   - Verify the merge (`gh pr view <n> --json state,mergeCommit`).
   - If the next wave needs the contract, write HANDOFF from the report so every new thread reads the same file.
   - If a running sibling is affected (new functions, changed error shapes, migration numbers, shared helpers), send it a relay message with `t3_thread_send` (`mode:"auto"`, stable `clientRequestId`).
   - Deploy if the mandate says so for this point, following [modules/hands-on-qa.md](modules/hands-on-qa.md) steps 1-3, and apply plan-approved config on each environment.
   - Update PLAN status and MEMORY. Report to the user (merge report template).
   - Go to step 4 for every slice that is now unblocked.
   - Collect human gates as they come up. Send them in one "decisions needed" message per wave, sooner only when every remaining slice is blocked.
6. **Recover.** When the user says something failed, or a worker goes quiet: list the threads, read the failed thread's activity, find the root cause (for example a branch that already exists after a restart), relaunch with the `existing_worktree` strategy where work exists, save the lesson to MEMORY, and report "no work lost" only after checking.
7. **Integrate.** After the last slice merges, run the focused tests and typecheck for the touched packages in a fresh worktree from `origin/<base>` (or a `delegate_task` with `isolation:"worktree"`) to prove the slices hold together. Send the build-complete report: what the user has, what is needed from them (only items outside the mandate, for example credentials only the user holds), known gaps split into not built, limitations, and waiting.
8. **Deploy and verify.** Within the mandate, follow [modules/hands-on-qa.md](modules/hands-on-qa.md): deploy, commit deploy config through a PR so the repo matches production, smoke test live, then hands-on QA of the standalone product and of the integration on an isolated dev server with copied data.
9. **Fix loop.** Send confirmed bugs to one fix thread with the fix brief: ranked bugs, repro, what is already ruled out, likely suspects, a required test through the real path, surfaces to check. The fix thread does not deploy. After it merges, redeploy and re-test only what failed or was untested.
10. **Close.** Clean up everything the QA created: revoke test tokens, delete test records through the app's own delete tools, move local test files to the trash (`trash` or your OS equivalent, never `rm`), stop dev servers by recorded PID, note duplicate threads. Update PLAN status and MEMORY. Send the final report.

## Report

Use the report templates in [templates/briefs.md](templates/briefs.md). Every report:

- Leads with the outcome in one sentence, with links (live URL, PRs, threads).
- Describes features in user terms ("you select text and comment"), not implementation.
- Separates what works (verified, and how) from bugs found (with the fix thread link) from not tested yet (and why, and what is needed to test it).
- Ends with what is needed from the user as a numbered list, or the next step this thread takes.
- Never claims a browser check, deploy or merge that did not happen.
