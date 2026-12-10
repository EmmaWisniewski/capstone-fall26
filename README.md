# Massachusetts appropriations dataset (CY2021–2025)

A line-item dataset of every Massachusetts state appropriation in laws approved
2021-01-01 → 2025-12-31.

## Status (December 2026)

- **Finished and handed over.** A Northeastern University Master of Public Policy capstone group
  built this dataset and program in fall 2026 for the Massachusetts Office of the State Auditor
  (OSA), which now owns the project. The students don't maintain it.
- **The dataset:** the published files (main, capital, summary and extended spreadsheets, plus the reports
  from the run that made them) are on this repository's GitHub **Releases** page. The release notes
  name the version of the program that made them.
- **To re-run it for a new year:** follow [`docs/RUNBOOK.md`](docs/RUNBOOK.md). No programming or
  AI assistant is needed.
- **To understand the columns:** read [`docs/CODEBOOK.md`](docs/CODEBOOK.md), including its known
  limitations.
- **Ideas for future work** are the rows marked "Left for future users" in the task list
  ([`docs/OVERVIEW.md`](docs/OVERVIEW.md) §5).
- **`CLAUDE.md`** holds the instructions the fall 2026 team gave its AI assistant (Claude Code).
  Its rules about the data still apply; its deadlines and team details don't.

## Quick links
- [`docs/OVERVIEW.md`](docs/OVERVIEW.md): what the project is, how the program works, and the task list
- [`docs/WORKFLOW.md`](docs/WORKFLOW.md): working with Claude Code and git (branches, commits, pull requests)
- [`docs/DESIGN.md`](docs/DESIGN.md): the full design and source of truth
- [`docs/RUNBOOK.md`](docs/RUNBOOK.md): re-running the program each year (for the State Auditor's office analyst), including setup on Windows and Mac
- [`docs/CODEBOOK.md`](docs/CODEBOOK.md): what every column of the published files means, the counting rules, and the known limitations

## Quickstart

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
python -m ma_approps validate
```

If `pytest` passes but `python -m ma_approps` says `No module named ma_approps`, macOS has marked
`.venv` hidden and Python 3.13+ skips hidden `.pth` files. Fix it with `chflags -R nohidden .venv`.

On Windows, use `py -3 -m venv .venv` and `.venv\Scripts\activate` in Command Prompt instead of the first two lines (the runbook's step 0 has the full setup).

Run stages with `python -m ma_approps run --stage {laws…validate|all} [--law 2023-28] [--offline]`.

## Where things live

- `config/` — human-curated inputs (`law_list.csv`, `line_item_catalog.csv`, `department_policy_areas.csv`, `funds.csv`, `manual_rows.csv`, `settings.toml`)
- `src/ma_approps/` — one module per stage; `schemas.py` holds every column list and enum
- `tests/samples/` — offline copies of the six sample laws plus the expected example rows
- `review/` — `corrections.csv` (one-row fixes) and `research_log.md` (reasoning); policy-area labels go in `config/line_item_catalog.csv`
- `data/raw/` — download cache (law texts, CTHRU snapshots), never committed

The `laws` stage identifies itself with `contact_email` in `config/settings.toml`: fill in your own address before downloading (runbook step 0). No API key is needed.
