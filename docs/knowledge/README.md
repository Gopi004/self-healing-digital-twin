# Knowledge base

Condensed Markdown versions of the project documents so agents read short notes instead of PDFs. Source PDFs live in `C:\Users\aksha\Downloads\` on the Windows host (accessible under `/mnt/c/Users/aksha/Downloads/` from WSL2).

| File | Source PDF | Notes |
|---|---|---|
| `project-overview.md` | `Project Reference Features and Workplan (Self-Healing Digital Twin NIDS).pdf` (sections 2, 4, 7–10, 13) | Problem, architecture, scope, targets, stack, risks, references |
| `feature-catalogue.md` | Same (section 5) | Full MUST/SHOULD/COULD catalogue |
| `workplan.md` | Same (section 6) + `workplan.pdf` | Milestones M1–M7, weekly plan, ownership, dependencies |
| `open-decisions.md` | Same (section 11) + `AGENTS.md` + `openspec/changes/resolve-open-decisions/` | All 10 decisions resolved with owning spec; see `openspec/specs/` after archive |
| `workflow.md` | `Applying the Team Workflow to the Digital Twin Capstone.pdf` + `AGENTS.md` | Repos, specs, task board, per-task loop, setup order |
| `srs.md` | `SRS.pdf` (7 Sep 2026) | Authoritative SRS; earlier draft `SRS_Digital_Twin_Project.pdf` (26 Jul 2026) exists |
| `sdd.md` | `SDD new.pdf` (Oct 2026) | Authoritative SDD; `SDD.pdf` is 0 bytes |
| `phase1-report.md` | `Network_Intrusion_Report_Intro_Updated.pdf` (47 pages, 22 Dec 2026) | Numbered FR-1..FR-5, NFR targets including provisional <1 s, scoring formulation, validation plan; earlier `Network_Intrusion_Report_Final.pdf` (48 pp) exists |
| `survey.md` | `report_final (9) (1).pdf` (6 pp, 22 Dec 2026, authoritative IEEE paper), `IEEE_Paper_Digital_Twin (5).pdf`, `Literature_Survey_Updated.pdf`, `abstract.pdf` | Twelve-work survey table, four research gaps, literature basis for design |
| `dataset.md` | `data/dataset_summary.json` + cleaned parquet splits | CICIDS2017 citation, 76-feature schema, splits, label counts, encoding fix and held-out guard |

## Image-only references (not condensed)

- `Architecture Diagram.pdf` — single-page image diagram; reference the PDF directly.
- `PROJECT PHASE I.pdf` — course specification/preamble for CSD415 Phase I, not project content.

## Still to add (when produced)

- Phase II report, weekly project diary, demo script, installation/operations/evaluation guides, research paper with results.

## Empty files in Downloads (22 Dec 2026, 0 bytes, ignored)

`SDD.pdf`, `SDD final.pdf`, `report_final (9).pdf` — likely failed downloads or placeholders; the real IEEE paper is `report_final (9) (1).pdf`.

## Known conflicts between SRS/SDD/reports and the Project Reference

Recorded at the bottom of `srs.md` and `sdd.md`: accuracy wording (95% literature vs >90% requirement), continuous vs detection-triggered sync, role-based authentication (SRS/SDD/Phase I FR-5.3 functional vs COULD), and OpenFlow enforcement vs OVS/Ryu decision. Reconciled in `openspec/changes/resolve-open-decisions/design.md` (pending archive into `openspec/specs/`).
