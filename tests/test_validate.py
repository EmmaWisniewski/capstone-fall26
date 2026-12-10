import shutil

from ma_approps import cli, schemas, validate
from ma_approps.context import Context


def test_validate_passes_on_repo(root, tmp_path):
    ctx = Context(root=root, reports_dir=tmp_path / "reports")
    assert validate.run(ctx) == 0
    assert (tmp_path / "reports" / "validation" / "schema_problems.csv").exists()


def test_validate_catches_law_list_role_outside_window(practice_root, tmp_path):
    shutil.copytree(practice_root, tmp_path, dirs_exist_ok=True)
    path = tmp_path / "config" / "law_list.csv"
    old, new = "2026-55,2026,55,2026-04-06", "2026-55,2026,55,2025-04-06"
    text = path.read_text("utf-8").replace(old, new)
    path.write_text(text, "utf-8")
    ctx = Context(root=tmp_path)
    problems = [p for _, p in validate.check_schemas(ctx)]
    assert any(p.column == "role" and "reference_only" in p.message for p in problems)


def test_excluded_laws_inside_window_are_listed():
    # A law left out only because it came after the window stays excluded when the window grows
    # (the laws stage never offers a listed law again), so validate lists it for a person.
    rows = [
        {"law_key": "2025-9", "approved_date": "2025-07-04", "role": "in_scope"},
        {"law_key": "2022-24", "approved_date": "2022-02-16", "role": "excluded"},
        {"law_key": "2026-137", "approved_date": "2026-07-09", "role": "excluded"},
        {"law_key": "2020-101", "approved_date": "2020-06-26", "role": "excluded"},
        {"law_key": "2026-55", "approved_date": "", "role": "excluded"},  # the schema check's job
    ]
    scope = {"approved_from": "2021-01-01", "approved_to": "2025-12-31"}
    assert validate.excluded_in_window(rows, scope) == ["2022-24"]
    wider = {**scope, "approved_to": "2026-12-31"}
    assert validate.excluded_in_window(rows, wider) == ["2022-24", "2026-137"]


def test_validate_catches_bad_funding_actions_record_id(root, tmp_path):
    shutil.copytree(root / "config", tmp_path / "config")
    (tmp_path / "data" / "interim").mkdir(parents=True)
    header = schemas.columns("funding_actions")
    row = dict.fromkeys(header, "")
    row.update(
        record_id="EX-001", law_key="2023-28", section="2", line_item="0930-0100",
        target_law_key="2023-28", event_date="2023-08-09", calendar_year="2023",
        fiscal_year="2024", fy_rule="stated", section_type="approp_main",
        funding_action="ORIG", amount_kind="appropriation", amount="6077671", amount_source="cthru",
        counts_toward_total="true",
    )
    with open(tmp_path / "data" / "interim" / "funding_actions.csv", "w", encoding="utf-8") as f:
        f.write(",".join(header) + "\n" + ",".join(row[c] for c in header) + "\n")
    problems = [p for _, p in validate.check_schemas(Context(root=tmp_path))]
    assert [p.column for p in problems] == ["record_id"]


def test_empty_pipeline_runs(root, tmp_path):
    # M0: every stage runs or is skipped and validate passes. `laws` is left out because it
    # downloads; tests/test_laws.py covers it with a fake connection. An empty raw_dir keeps laws
    # cached in data/raw/ on this computer out of the test.
    ctx = Context(
        root=root,
        raw_dir=tmp_path / "raw",
        reports_dir=tmp_path / "reports",
        interim_dir=tmp_path / "interim",
        output_dir=tmp_path / "output",  # never the real data/output spreadsheets
        offline=True,
    )
    assert cli.run_stages(ctx, [s for s in cli.STAGE_NAMES if s != "laws"]) == 0
