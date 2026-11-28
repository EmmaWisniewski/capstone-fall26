# Massachusetts appropriations dataset (CY2021–2025)

A line-item dataset of every Massachusetts state appropriation in laws approved
2021-01-01 → 2025-12-31.

## Quick links
- [`docs/OVERVIEW.md`](docs/OVERVIEW.md): what the project is, how the program works, and what's left before 11 Dec
- [`docs/WORKFLOW.md`](docs/WORKFLOW.md): working with Claude Code and git (branches, commits, pull requests)
- [`docs/DESIGN.md`](docs/DESIGN.md): the full design and source of truth
- [`docs/RUNBOOK.md`](docs/RUNBOOK.md): re-running the program each year (for the State Auditor's office analyst), including setup on Windows and Mac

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

The `laws` stage identifies itself with `contact_email` in `config/settings.toml`, already set to the group's chosen address (DESIGN §20, Q18). No API key is needed.
