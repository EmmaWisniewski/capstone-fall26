"""The extended file (DESIGN §7.13, decided 2026-12-09): every main and capital row, plus the
wording-only changes to bond items, with the program's own columns."""

from ma_approps import export, schemas

SETTINGS = {"scope": {"approved_from": "2021-01-01", "approved_to": "2025-12-31"}}
LAWS = [{"law_key": "2024-150", "acts_year": "2024", "chapter": "150", "law_name": "A bond act"}]


def fa(record_id, action="CAP", section_type="capital", event_date="2024-08-06", **kw):
    row = {
        "record_id": record_id, "law_key": "2024-150", "target_law_key": "2024-150",
        "section": "2", "line_item": "4000-8200", "event_date": event_date,
        "calendar_year": event_date[:4], "fiscal_year": "2025", "fy_rule": "enactment_fy",
        "available_through": "", "section_type": section_type, "funding_action": action,
        "amount_kind": "bond_authorization", "amount": "50000000", "amount_source": "law_text",
        "amount_printed": "50000000", "veto_status": "none", "counts_toward_total": "false",
        "fund_primary": "General Fund", "federal_share": "", "flags": "",
        "agency_header_raw": "Executive Office of Health and Human Services.",
        "item_text": "For a project", "source_url": "https://example.test",
        "source_para_start": "12",
    }
    row.update(kw)
    return row


def build(main=(), capital=(), actions=(), splits=()):
    return export.extended_rows(
        list(main), list(capital), list(actions), list(splits), [], LAWS, SETTINGS
    )


def test_every_main_and_capital_row_with_the_programs_own_columns():
    main_row = {"Record ID": "a", "Appropriation/change ($)": "100"}
    capital_row = {"Record ID": "b", "Bond name": "Health Bonds"}
    actions = [fa("a", action="ORIG", section_type="approp_main", amount_kind="appropriation"),
               fa("b", target_law_key="1993-52")]
    etf = "Education and Transportation Fund"
    splits = [{"record_id": "a", "fund_name": "General Fund", "share": "0.8049"},
              {"record_id": "a", "fund_name": etf, "share": "0.1941"}]
    rows = build([main_row], [capital_row], actions, splits)
    assert [r["In file"] for r in rows] == ["Main", "Capital"]
    assert all(list(r) == list(schemas.EXTENDED_EXPORT_COLUMNS) for r in rows)
    a, b = rows
    assert (a["Appropriation/change ($)"], a["Bond name"]) == ("100", "")  # blank for main rows
    assert a["Funds and shares"] == f"General Fund 80.49%; {etf} 19.41%"
    assert (b["Bond name"], b["Law amended"], a["Law amended"]) == ("Health Bonds", "1993-52", "")
    assert b["Amount printed in the law ($)"] == "50,000,000"


def test_a_delta_is_shown_as_a_change():
    (row,) = build([{"Record ID": "a"}], actions=[fa("a", action="INC", amount_kind="delta")])
    assert row["Amount kind"] == "change"


def test_wording_only_changes_to_bond_items_are_here_only_inside_the_window():
    actions = [
        fa("c", action="PURP", amount="", amount_kind="none"),
        fa("d", action="PURP", amount="", amount_kind="none", event_date="2026-02-01"),
    ]
    (row,) = build(actions=actions)
    assert (row["Record ID"], row["In file"], row["Funding action"]) == (
        "c", "Extended only", "Alteration of purpose"
    )


def test_text_too_long_for_an_excel_cell_is_cut_with_a_note():
    text = "x" * 40_000
    (row,) = build([{"Record ID": "a"}], actions=[fa("a", item_text=text)])
    assert len(row["Full item text"]) < 32_767
    assert row["Full item text"].endswith(export.TEXT_CUT)
