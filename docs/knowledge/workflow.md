# Team and agent workflow

Source: `Applying the Team Workflow to the Digital Twin Capstone.pdf` (Claude, 20 Dec 2026) and `AGENTS.md`.

## Repos

One code repo with one module per layer, plus `openspec/`, `docs/knowledge/` and `AGENTS.md`. A separate docs repo is optional and not needed yet.

## Specs

One OpenSpec capability per durable behaviour (see `AGENTS.md` Capability map): `dataset-pipeline`, `detection`, `digital-twin`, `attack-generation`, `response-scoring`, `decision-application`, `dashboard-api`, `evaluation`, `safety-and-isolation`.

Turn each MUST item in `feature-catalogue.md` into a requirement with a testable scenario (e.g. "twin action cannot affect production" → isolation test).

## Decisions

Settle each item in `open-decisions.md` through a short OpenSpec change proposal before writing code.

## Task board

Milestones M1–M6 act as phases. Roughly 30–40 GitHub issues, one per feature group, each with Milestone, Priority (MUST / SHOULD / COULD), Owner, Estimate, and Iteration (week from `workplan.md`).

## Hard rules in AGENTS.md

Twin never touches production; scoring stays deterministic and explainable (no RL); sync is at flow level; provisional response must be reversible; each task lists the files the agent may edit; attack tools and response rules stay inside the emulation.

## Per-task loop and gate

Read specs → plan → architect + OpenSpec (`/openspec-propose`, `design.md`) → `openspec validate` → develop (only files listed in `tasks.md`) → test → PR. **PR gate:** `pytest` AND `openspec validate --all`. After verification, archive the change to merge delta specs into `openspec/specs/`.

## Starter script

Checks OS, Mininet, Open vSwitch, Python 3.9+ and CICIDS2017 download; clones the repo and runs tests.

## Knowledge base

`docs/knowledge/` holds condensed Markdown versions of the reference doc, SRS, SDD and workplan so agents read short notes instead of PDFs.

## Skipped tooling

Azure CLI and Azure MCP (no cloud dependency), deadbolt, browser MCP, Linear, Postgres MCP, skills submodule setup. OpenSpec skills install to `~/.agents/skills/` via `openspec init --tools opencode` on each machine.

## Project-specific issues

- Mininet needs Linux; Windows host requires WSL2 or an Ubuntu VM. WSL2 may fall short for Open vSwitch, so a VM is safer. Settle in M1.
- Mininet tests need `sudo`; GitHub Actions can run unit tests only, so Mininet/integration results must be run locally and pasted into the PR.
- Keep CICIDS2017 out of git; use a download script and `.gitignore`.

## Setup order before 4 Jan

1. Create repo, board and issues.
2. Run `openspec init --tools opencode` and draft capability specs.
3. Write `AGENTS.md` and the starter script.
4. Have each teammate run the starter and confirm the loop on one tiny task.

First real task: the thin vertical slice — one DoS attack, detection, then block-IP response.
