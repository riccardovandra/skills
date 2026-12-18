# Skills

Three Agent Skills from Riccardo Vandra's AI workspace, as shared in his newsletter. Each skill is a folder with a `SKILL.md` and the references, templates and scripts it uses. They work in Claude Code and other agents that read Agent Skills.

## The skills

**ontology** maps a business and its codebase to a target data structure, one approved stage at a time: it reads the code, proposes the 5-7 things the business is about, then draws layers, database fields, a today-to-target map and workflows as a multi-page Draw.io diagram, with a plain-language explainer doc beside it. Use it when you want to design or restructure a data model with someone who does not read code. Requirements: Python 3 (standard library only); built for [UP Docs](https://github.com/riccardovandra/up-docs) through its MCP tools. Without UP Docs it falls back to a local `.drawio` file and markdown files. The draw.io desktop app is optional, for checking rendered pictures before each save.

**orchestrator** runs a build that needs several pull requests from one coordinating thread: it scopes the goal, writes a plan, collects a one-time mandate (what it may merge, deploy and decide without asking), launches one worker thread per slice in its own git worktree, verifies each slice, routes bugs to a fix thread and reports in plain language. Use it for a multi-PR feature you want to hand off and check in on. Requirements: built for [T3 Code](https://github.com/riccardovandra/t3code) and its thread tools, plus `git` and the GitHub CLI. In plain Claude Code, use subagents with worktree isolation in place of T3 Code threads; the skill explains how.

**review-loop** reviews a code change with a model from a different provider (default: OpenAI via the Codex CLI) in a budgeted loop: three rounds by default, a ledger of every finding, and strict scope rules so the fixes stay minimal. Use it before opening a pull request, or on an open one, when you want a second model to catch what yours missed. Requirements: `git`, `gh` for PRs, and one route to a reviewer from another provider (the Codex CLI, or `delegate_task` in T3 Code).

## Install

Copy a skill folder into your project or your home directory:

```bash
# one project
cp -R skills/review-loop <your-project>/.claude/skills/     # or .agents/skills/

# every project
cp -R skills/review-loop ~/.claude/skills/
```

Then ask for it by name ("/review-loop", "/orchestrator", "/ontology") or describe the task.

## Fork this repo

I update these skills often, and your fork keeps your version stable until you pull changes.

## License

MIT. See [LICENSE](LICENSE).
