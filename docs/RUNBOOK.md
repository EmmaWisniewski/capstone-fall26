# Runbook: adding a new year of laws

*For an analyst at the State Auditor's office, future Capstone student group, or other researcher adding a new year of laws to the dataset. You don't
need to be a programmer: every step says what to type, what the program should answer, and what to
do if it doesn't. What each column of the finished files means is in
[`CODEBOOK.md`](CODEBOOK.md). If this runbook and [`DESIGN.md`](DESIGN.md) disagree, DESIGN is
correct; please fix the runbook.*

Each step has three parts: **what to do**, **what to check**, and **if something's wrong**.

---

## At a glance

**The terminal.** You type the commands below into a terminal, a window where you type
instructions to the computer instead of clicking.
- **Windows:** open the Start menu, type `cmd` and open **Command Prompt**. (Do not use
  PowerShell: the commands below are written specifically for Command Prompt.)
- **Mac:** open **Terminal** (Applications → Utilities).

**Every time you open a terminal,** go to the project folder and switch on its setup, before any
other command:

| | Windows (Command Prompt) | Mac (Terminal) |
|---|---|---|
| Go to the project folder | `cd %USERPROFILE%\Documents\capstone-fall26` | `cd ~/Documents/capstone-fall26` |
| Switch on the project's setup | `.venv\Scripts\activate` | `source .venv/bin/activate` |

(Use the folder where you put the project in step 0.) The line you type on then starts with
`(.venv)`. If it doesn't, the commands below won't find the program.

**If `cd` answers "The system cannot find the path specified"**, the project isn't in the folder the
table assumes (on many Windows computers Documents lives inside OneDrive, so the project is in
`C:\Users\<your name>\OneDrive\Documents\…`). Open the project folder in File Explorer, click the
address bar, copy the path, and type `cd ` (with a space) followed by that path, for example
`cd C:\Users\<your name>\OneDrive\Documents\GitHub\capstone-fall26`. Then switch on the setup as
above.

**The commands for the whole year:**

| Command | What it does |
|---|---|
| `python -m ma_approps run --stage all` | runs the whole program, start to finish (a few minutes) |
| `python -m ma_approps run --stage laws` | runs one stage only; the stages, in order, are `laws`, `cthru`, `read_items`, `read_bonds`, `read_amendments`, `combine`, `label`, `export`, `validate` |
| add `--offline` to either of the above | uses only what's already downloaded: no internet needed, nothing new fetched |
| add `--law 2026-55` | reads only that law (useful while checking one law) |
| `python -m ma_approps validate` | runs every check and writes the reports |
| `pytest` | runs the program's own tests |
| `python -m ma_approps sample` | draws random rows for people to check against the laws |

**The files you'll work with:**
- **you edit** (decisions and fixes): everything in `config/`, plus `review/corrections.csv`,
  `review/queue_explanations.csv`, `review/unread_explanations.csv` and `review/research_log.md`;
- **the program writes, never edit by hand:** `data/` (downloads, in-between files and the
  finished files in `data/output/`), `reports/` and `review/review_queue.csv`. Every run rewrites
  them, so a hand edit would be lost.

**Edit `config/` and `review/` files in a plain-text editor, not Excel:** Notepad on Windows;
TextEdit on a Mac (choose Format → Make Plain Text first). When Excel saves a file like these, it
quietly changes every `false` to `FALSE` and every `2027-01-15` to `1/15/27`, and the program then
rejects the file. Add each decision as a new line at the end of the file, and put a value in double
quotes if it contains a comma: `"Arts, culture, and recreation"`. Opening the program's output in
Excel to read it is fine.

---

## 0. Before you start

**What to do**
1. Read this runbook through once.
2. **Install two programs**, if the computer doesn't have them (your IT department may need to):
   - **Python**, version 3.11 or newer, from https://www.python.org/downloads/. On Windows, tick
     "Add python.exe to PATH" on the installer's first screen.
   - **Git**, from https://git-scm.com/downloads. It keeps the project's history and sends your
     work to GitHub.
3. **Copy the project to the computer.** In a terminal, go to the folder where you want it (for
   example `cd %USERPROFILE%\Documents` on Windows, `cd ~/Documents` on a Mac), then type
   `git clone` followed by the project's GitHub address, for example:

   ```
   git clone https://github.com/georgechichirau/capstone-fall26.git
   cd capstone-fall26
   ```

4. **Set up the project** (once per computer). This makes the project's own setup folder, `.venv`,
   and installs the program into it:

   | Windows | Mac |
   |---|---|
   | `py -3 -m venv .venv` | `python3 -m venv .venv` |
   | `.venv\Scripts\activate` | `source .venv/bin/activate` |
   | `pip install -e ".[dev]"` | `pip install -e ".[dev]"` |

5. **Put in a contact email.** The program tells malegislature.gov who is downloading, using
   `contact_email` in `config/settings.toml`, which is empty when you first copy the project. Put in
   your or your office's email address, between the quotes. The site may treat it as public record, and the repository is public.
   Record the change in the Decision Log (DESIGN §20).
6. **Make a branch** for the year's work (Appendix A explains branches):
   `git switch -c add-2026-laws`.

**What to check:** type `pytest`, then `python -m ma_approps validate`. Both must pass before you
change anything: `pytest` ends with a green line saying how many tests passed and none failed, and `validate` with
`schema problems: 0; unexplained unread rows: 0`. If they don't, sort that out first, so you know
later failures come from the new year.

**If something's wrong**
- **"python is not recognized" (Windows):** Python wasn't added to PATH. Run the installer again,
  choose "Modify", and tick "Add Python to environment variables"; or use `py -3` instead of
  `python` for the setup step.
- **"No module named ma_approps":** you haven't switched on the project's setup in this terminal
  (see "At a glance"). On a Mac, if that doesn't help, the Mac has hidden the setup folder: type
  `chflags -R nohidden .venv` and try again.

**Rough time:** step 2 takes the longest for people, because every candidate law needs a
decision. (A *candidate* is a law the program picked as possibly containing appropriations, based
on signs in its text; you decide whether it counts. The program's own messages use the same word.)
The program's own run takes minutes.

---

## 1. Tell the program about the new year

The `config/` folder holds the program's settings and lists (funds, line items, the law list). It
comes from the original capstone group and was carried forward, so some of its lists are inherited.

**What to do:** open `config/settings.toml` in a plain-text editor. Under `[scope]`, the
**approval window** (`approved_from`, `approved_to`) decides which laws are in the dataset. It's
the only setting to change for a new year: decide with your colleagues whether it grows to include
the new year (for example `approved_to = "2026-12-31"`). Everything else follows from it:
- **the years the program searches for new laws** are every year of the window plus one either
  side, because a law approved just outside the window can still belong to one of its budgets.
  `discover_years` is there only to force a different list, and is normally left commented out (a
  `#` at the start of the line);
- **the fiscal years for the Comptroller's data:** the `cthru` stage works them out from the
  `primary_fy` column of the law list, so the new year's laws bring their fiscal year with them in
  step 2. `cthru_fiscal_years` is there only to force a specific list, and is normally left
  commented out too;
- **the finished files' names** (`…_cy2021_2025.csv`) follow the window automatically.

**If the window grows, re-decide the new year's laws that are already on the law list.** Some were
added while that year was still outside the window, and marked `reference_only` or `excluded` only
for that reason (for 2026: the FY2027 budget, 2026 ch. 137, and six other laws). The program never
offers a law on the list again, so you change their `role` yourself in step 2. `validate` names
them: it fails on a `reference_only` law approved inside the window, and lists the `excluded` ones
for you to check.

**What to check:** nothing else needs a year. The program is meant to have no years written into
it. If you find one, that's a bug: open an issue (Appendix A).

---

## 2. Find and download the new laws (`laws` stage)

**What to do:** type `python -m ma_approps run --stage laws`. It answers with a line like
`new candidates: 4; laws: 74; requests: 9; files written: 9; problems: 0`.

The stage:
1. downloads the list of every law for each year it searches (the window plus a year either side; one request per year,
   about one per second, saved in `data/raw/`). A year with no laws yet, usually the year after
   the window when you run soon after it ends, is skipped with a note (`skipped, no laws published
   yet`) and asked for again on the next run;
2. checks each law **not already on the law list** for signs that it spends money:
   - a budget line item;
   - "hereby appropriated";
   - an amendment of a line item;
   - borrowing ("issue and sell … bonds");
   - the comptroller transferring a dollar amount ("the comptroller shall transfer $…");
   - an appropriation-style title.
3. adds each match to `config/law_list.csv` with `role = tbd`, recording which signs matched;
4. adds **amendment targets**: every law that an in-scope law amends but the list lacks, also as
   `tbd`, with a reason like "Amendment target: amended by 2021-102 §46". These usually become
   `reference_only`. They come from the previous run of `read_amendments`, so **run `laws` again
   after step 3** and decide any new ones;
5. downloads the text of every listed law that isn't `excluded`.

It never changes a row that's already there, so earlier decisions stay as they were.

**Then decide every `tbd` row.** This is the most important human step. Open
`config/law_list.csv` in a plain-text editor. For each `tbd` row, read the law
(`https://malegislature.gov/Laws/SessionLaws/Acts/<year>/Chapter<number>`) and change `role`:

| Decision | When | Examples (fall 2026 review) |
|---|---|---|
| `in_scope` | approved inside the window and it appropriates money, changes an item's amount, or changes an item (even only its wording) | 2022 ch. 83 adds an $8M earmark to a budget item |
| `reference_only` | approved **outside** the window, but needed for calculations: the annual budget of the year before (for "Previously funded?"), a same-fiscal-year law, or a law whose items an in-window law **actually amends** | 2020 ch. 124 (an in-window law amends its item 1599-1232) |
| `excluded` | not needed | interim budgets outside the window; laws that in-window laws cite only in history notes |

Also fill in `law_type` (DESIGN §9.1), a short `law_name`, `primary_fy` where it has one, an
`include_reason`, and a note like "Reviewed by <name>, <date>: …".

**Two traps the fall 2026 group hit:**
- **A mention isn't an amendment.** "Item 7008-1116 of chapter 41 of the acts of 2019, *inserted
  by section 29 of chapter 201 of the acts of 2020*, is hereby amended" amends 2019 ch. 41, not
  2020 ch. 201. Before marking a law reference-only, open the in-window law that cites it on the
  Legislature's website, use the browser's find (Ctrl+F, or Cmd+F on a Mac) to search for
  `chapter <number> of the acts of <year>`, and read each sentence it finds.
- **The volume year isn't the approval year.** 2020 ch. 358 is in the 2020 volume but was
  approved in January 2021, so it's inside a 2021–2025 window. Decide by `approved_date`.

**What to check**
- `python -m ma_approps validate` should report no law-list problems. (It checks, for example, that
  `reference_only` laws really were approved outside the window.) It also lists every `excluded`
  law approved inside the window: check that each is left out on purpose (in 2021–2025, only
  2022 ch. 24, a misprinted citation).
- Running the stage again should say `new candidates: 0`.

**If something's wrong**
- **A law is too old for the Legislature's API:** find its text on the
  Massachusetts State Archives' website, https://archives.lib.state.ma.us/. Old session laws can be
  searched and downloaded there as .txt or PDF, so there's no need to visit the archives in
  person. Save the .txt in `review/sources/` (named like `1993-52.txt`), add the row by hand with
  `parse_strategy = manual` (the downloader then skips it), and record the archive link in
  `review/research_log.md`. The .txt comes from scanned pages, so check any dollar figure against
  the PDF.
- **A law you expected isn't a candidate:** add it by hand, and open an issue so the signs can be
  improved.
- **Many candidates look wrong:** the signs may need tightening, as in 2026 (Decision Log,
  2026-11-07). Open an issue rather than excluding dozens by hand.
- **The website doesn't answer:** wait and run the stage again; it skips what it already has.

---

## 3. Read the laws (`read_items`, `read_bonds`, `read_amendments`)

**What to do:** run the three reading stages, one after the other:

```
python -m ma_approps run --stage read_items
python -m ma_approps run --stage read_bonds
python -m ma_approps run --stage read_amendments
```

| Stage | Reads | Writes | It answers with a line like |
|---|---|---|---|
| `read_items` | line items in annual budgets and supplemental budgets | `data/interim/items_raw.csv` | `items: 11359; unread paragraphs: 0; laws not downloaded: 0` |
| `read_bonds` | items and borrowing limits in bond laws, and capital sections in other laws | `data/interim/bond_items_raw.csv`, `bond_authorizations_raw.csv` | `bond items: 324; borrowing limits: 71; unread paragraphs: 0; …` |
| `read_amendments` | sections that change earlier laws, and interim budgets | `data/interim/amendments_raw.csv` | `read 70 laws: 883 amendment rows, 36 unread sections` |

**What to check**
- **Laws not downloaded** should be 0. If not, run step 2 again.
- **The unread reports** in `reports/` (`unread_paragraphs.csv`, `unread_paragraphs_bonds.csv`,
  `unread_sections.csv`): every row is something the program couldn't read. Each must be either
  fixed or explained before the year is done. Open them in Excel; the ones still to explain are the
  rows `validate` lists in `reports/validation/unread_unexplained.csv`. Most unread sections are
  normal (a section that changes a general law, a revenue declaration); the ones from 2021–2025 are
  explained already.
- **Then run `laws` again** (step 2): `read_amendments` may have found amendments of laws that
  aren't on the law list yet. Decide the new `tbd` rows, then run step 3 once more.

**If something's wrong**
- **Many unread rows of the same kind:** the law format changed. That's a fix in the stage's
  reader: open an issue (Appendix A) with an example.
- **A misprinted item number** in the law (like "911-1003", which should be 5911-1003): add a row
  to `config/item_number_fixes.csv` (DESIGN §7.17), so the item is read with the right number.
- **A misprinted law citation** in an amending section (2024 ch. 248 §35 cites 2022 ch. 24 for an
  item that's in 2021 ch. 24): add a row to `config/citation_fixes.csv` (DESIGN §7.18).
- **Any other odd paragraph or section** (a local-aid formula, a revenue declaration, a section
  that needs no row): explain it in `review/unread_explanations.csv` (DESIGN §7.19), one row per
  unread row: which `report` it's in (e.g. `unread_sections.csv`), its `law_key` and `section`, a
  plain-language `explanation` (what the section does and why it needs no row, or where its money
  is counted instead), `explained_by` and `date`. Copy the section's text from the report's `text`
  column, or read it in the law on the website. `validate` counts a row as explained when this
  file has a match.

---

## 4. Download the Comptroller's budget data (`cthru` stage)

The Comptroller's CTHRU site publishes one total for each budget line item in each year, including
vetoes and overrides. The program takes each annual budget's amounts from it. CTHRU doesn't show
which law added extra money, so the program checks that the laws' supplemental changes to each item
add up to CTHRU's total.

**What to do:** type `python -m ma_approps run --stage cthru`. It downloads every fiscal year the
law list needs, saves the download in a folder named for today's date
(`data/raw/cthru/<YYYY-MM-DD>/`), and answers with one line per fiscal year, for example:

```
reading snapshot 2026-11-13
FY2025: 877 line items; original $56,974,169,279; total enacted $62,424,835,587
```

**When to download again.** CTHRU updates daily and can revise past years, so download once when
you start the year's work, and again just before you publish, so the comparison uses the latest
figures. Downloading again the same day reuses that day's copy. Every later run (including
`--offline`) uses the newest copy saved, and the codebook says which download a published file
used.

**What to check**
- A line for every fiscal year the new laws cover, including the newest budget's year.
- `original` is close to the annual budget's total as you know it from the Comptroller or the
  Governor's office.

**If something's wrong**
- **CTHRU doesn't answer, or is slow:** run the stage later. Until then, add `--offline` to use the
  last download saved; the results are only as current as that download.
- **A fiscal year is missing:** check that the year's budget is on the law list as `in_scope`, with
  `primary_fy` filled in (steps 1 and 2).
- **CTHRU changed its format** (the stage stops with an error naming a missing field): all the
  code that reads CTHRU is in one file, `src/ma_approps/cthru.py`. Open an issue.

---

## 5. Build the files (`combine`, `label`, `export`)

**What to do:** type `python -m ma_approps run --stage all`. This runs every stage again, start to
finish, and is what you'll type after every batch of decisions or fixes from now on. (Add
`--offline` to skip downloading.) The last three stages before `validate` build the files:

| Stage | What it does | It answers with lines like |
|---|---|---|
| `combine` | turns everything read so far into one row per action on a line item (`data/interim/funding_actions.csv`): the amounts, fiscal years, fund splits, and whether each row counts toward a total | `funding actions: 8309 (2 manual); …; format problems: 0`, `problems: 1 (reports/combine_problems.csv)` and `operating total: $…; capital total: $…` |
| `label` | fills six columns for every row: agency, program/purpose, policy area, previously funded, one-time or recurring, new or re-appropriation | `labels: 8309 rows; 319 waiting for a policy-area review; format problems: 0` |
| `export` | applies your corrections and writes the finished files, the summary and the review queue | the lines below |

`export` writes five files, and says so:

```
main file: 8032 rows (1518 human reviewed), $279,846,836,779 counted toward the operating total: ma_appropriations_cy2021_2025.csv
capital file: 214 rows (1 without a borrowing limit), $47,940,279,195 counted toward the capital total: ma_capital_authorizations_cy2021_2025.csv
summary: 195 rows, counted totals by fiscal year (FY2009–FY2026): ma_appropriations_summary_cy2021_2025.csv
extended file: 8309 rows (8032 main, 214 capital, 63 only here: wording changes to bond items): ma_appropriations_extended_cy2021_2025.csv
review queue: 80 rows (79 cthru_mismatch, 1 combine_problem); 63 explained in queue_explanations.csv: review_queue.csv
```

The first four are the dataset, in `data/output/`: the **main file**, the **capital file** (bond
items), the **summary file** (ready-made totals) and the **extended file** (every row of the first
two, plus the wording-only changes to bond items, with every column the program keeps; codebook
§10). The fifth, `review/review_queue.csv`, is your to-do list for step 6.

**What to check**
- `format problems: 0` from `combine` and `label`.
- `combine`'s problems: open `reports/combine_problems.csv`. Each line is also on the review
  queue (step 6).
- `export` prints a `WARNING` line for each correction it skipped. There should be none.
- The rows and totals move the way you expect from the new laws. A total that drops, or jumps by
  more than the new laws account for, needs explaining before you publish.

**If something's wrong**
- **The program stops with an error:** read the last lines it printed; they usually name the file
  and row it couldn't use, most often a fix file edited in Excel or with a typo. Fix that line and
  run again.
- **A single row is wrong** (an amount, an agency, a policy area): add a line to
  `review/corrections.csv`: the row's Record ID, the column's name exactly as in the main file, the
  new value, the value the file shows now (so the fix stops if the program later changes it), your
  name, the date and a short note. For example:

  ```
  2024-248-S86-7006-0071-RED-1,Appropriation/change ($),"-25,000",0,Jane Doe,2027-01-15,§86 lowers the restored item by $25,000.
  ```

- **Many rows are wrong the same way:** that's a program bug. Open an issue with two or three
  Record IDs, rather than correcting rows one by one.
- **Never edit the finished files themselves** (or anything in `data/`, `reports/` or the review
  queue): the next run rewrites them, and your edit is lost.

---

## 6. Work through the review queue

### The review queue: everything that needs a person

Every run, the `export` stage writes **`review/review_queue.csv`**: one line for each row of the
dataset that needs a person, with the reason, most urgent first. Open it in Excel; don't
edit it, because the next run rewrites it. Work through it from the top:

| Reason | What it means | What to do |
|---|---|---|
| `policy_area` | the row has no policy area yet | see "Labels and policy areas" below |
| `cthru_mismatch` | our amount for that year and line item differs from the Comptroller's | find why (the law, a misread, a CTHRU quirk); fix it, or, if the difference is right, mark it explained (below) |
| `unknown_fund` | the law names a fund the program doesn't know, so it can't tell whether the money is federal | add a row to `config/funds.csv`. If it's another name for a fund already listed (spelling differences like "&" or a missing "Fund" are matched already), copy that fund's `fund_number` and say so in `notes`. Otherwise set `is_federal` to `true` only if the money comes from a federal source (federal grants, ARPA, CARES); state surplus and state trust funds are `false` (partner's rule, DESIGN Q1) |
| `amendment_check` | a change to an earlier item that didn't check out | check the law; fix the row in `review/corrections.csv`, or, if the program is right, mark it explained (below) |
| `borrowing_limit` | a bond item whose borrowing limit doesn't equal the total of its items | see "Bond laws" below |
| `combine_problem` | anything else the program noticed | read the `detail` column |
| `catalog_drift` | the Comptroller renamed a line item or moved it to another department | check the item's policy area still fits: if it does, mark it explained (below); if not, change its row in `config/line_item_catalog.csv` |

The `detail` column says what was found, and `where_to_record` says where the decision goes. A blank
**record_id** means there's no row to fix (for example, money the Comptroller shows that no law
in our list gave): use `law_key`, `fiscal_year` and `line_item` to find it. Re-run the program
after your fixes: a fixed row leaves the queue.

**A CTHRU difference, step by step.** The `detail` column gives our amount and CTHRU's. Open the
law (the row's Source URL) and find the item:
- **The law prints our amount:** our row is right. Common reasons CTHRU differs: a law approved
  after the fiscal year closed, a change CTHRU books to another item or year, or an amount CTHRU
  hasn't recorded. Mark it explained, saying which.
- **The law prints CTHRU's amount:** the program misread it. Add a correction (step 5), and open
  an issue if the misreading could recur.
- **You can't tell:** write what you found in `review/research_log.md` and mark the line explained
  as a known limitation, so the codebook can list it.

**Marking a line explained.** When a line needs no fix, because the program is right or it's a
known limitation, copy its first columns (`record_id`, `reason`, `law_key`, `fiscal_year`,
`line_item`, exactly as in the queue) into a new row of **`review/queue_explanations.csv`**, then
fill in `explanation` (why, in plain words), `explained_by` (your name) and `date`
(`YYYY-MM-DD`). On the next run the line leaves the queue, and export's message says how many lines
were explained. If export says some explanations "match no queue line any more", a later fix
removed that difference: delete those rows (they're listed in
`reports/validation/queue_explanations_stale.csv`). Longer reasoning still goes in
`review/research_log.md`.

### Labels and policy areas (`label` stage)

The `label` stage fills six columns for every row: Agency / office, Program / purpose, Policy
area, Previously funded?, One-time or recurring funding, and New funding appropriation or
re-appropriation. The program works out all six. **Only Policy area sometimes needs a person**,
and only for line items it hasn't seen before.

**How the program chooses a policy area**, in this order:
1. **The catalog** (`config/line_item_catalog.csv`): one row per line item, decided once and used
   in every year. After the first year it covers nearly every row.
2. **The department's usual area** (`config/department_policy_areas.csv`), for a new line item in
   a department that isn't marked mixed. A new Division of Marine Fisheries item, for example,
   gets *Environment and natural resources*.
3. **Rows with no line item:** a transfer between funds gets *Debt service, reserves, and
   statewide finance*; an interim budget gets *Multiple*.
4. **Otherwise a person decides**, and until then the dataset shows **Not classified**. Expect
   this for new line items in departments that do several things (Health and Human Services,
   Administration and Finance, Conservation and Recreation, the Treasurer, Revenue), for new
   federal grants and bond items in those departments, and for every 1599 reserve, which is
   re-checked every year on purpose.

**What to do**
1. Find the rows waiting: filter the queue's **reason** column to `policy_area`, and look each
   **record_id** up in the main file (`data/output/ma_appropriations_cy….csv`) or the capital file
   (`data/output/ma_capital_authorizations_cy….csv`). **Line item**, **Agency / office** and
   **Program / purpose** say what each one is, and **Source URL** links to the law. (`label`'s
   own count of rows waiting is higher, because corrections already in `review/corrections.csv`
   settle some of them.)
2. Decide a policy area for each, using the definitions in `policyareas.csv` (and in the codebook)
   and the rules of thumb below, and write the decision in the right file:

   | What is waiting | Where the decision goes | It applies to |
   |---|---|---|
   | A line item (anything but a 1599 reserve) | a new row in `config/line_item_catalog.csv` | that line item, in every year |
   | A 1599 reserve | a new row in `review/corrections.csv` for each row of the dataset | that row only |
   | A department the program hasn't seen before | a new row in `config/department_policy_areas.csv` | its new line items |
   | Reasoning longer than a line, and every use of *Unclassified/other* | a heading in `review/research_log.md` | |

   - **A catalog row** has six values: the line item (`NNNN-NNNN`); the policy area, copied
     exactly from `policyareas.csv`; `false`; your name; today's date as `YYYY-MM-DD`; and a note
     with the department code, the item's name and, for a close call, the alternative:

     ```
     2821-9905,Environment and natural resources,false,Jane Doe,2027-01-15,DCR: Urban and Community Forestry Grant.
     ```

   - **A correction row for a 1599 reserve** has seven values: the Record ID (from the dataset),
     `Policy area`, the area you chose, `Not classified` (what the dataset shows now), your name,
     the date, and a short note:

     ```
     2021-024-S2-1599-0026-ORIG-1,Policy area,General local aid,Not classified,Jane Doe,2027-01-15,Reserve for municipal improvements.
     ```

     Reserves hold money for different purposes each year, so they're decided row by row. The
     catalog's row for each reserve (marked `true`) gives its usual area as a starting point,
     but read that year's text.
3. Run the whole program again.

**What to check**
- `python -m ma_approps validate` reports `schema problems: 0`. It checks every row of the
  catalog, the department list and the corrections file, and names the file and row of any
  problem: a misspelled policy area, a date not written `YYYY-MM-DD`, `TRUE` instead of `true`.
- In both data files, **Policy area** shows **Not classified** nowhere, and every row you decided
  says **Human reviewed** under **Human review status**.
- Spot-check about one in twenty of the year's new rows that took their department's usual area
  (they say **Not human reviewed**). If one is wrong, add a catalog row for its line item.

**If something's wrong**
- **"not an allowed value" for a policy area:** the spelling differs from `policyareas.csv`. Watch
  the curly apostrophe in *Veterans’ services*, and the quotes around areas that contain commas.
- **A row still says Not classified after you added a catalog row:** check that the line item is
  typed exactly (`NNNN-NNNN`, with the hyphen), that the third value is `false`, and that you ran
  the program again.
- **A 1599 correction changed nothing:** the Record ID must match the dataset exactly.
  `reports/validation/correction_problems.csv` lists every correction that didn't reach the main
  file, and why.
- **The agency or purpose is wrong for one row:** add a correction with the field `Agency /
  office` or `Program / purpose`. If many rows are wrong the same way, it's a program bug: report
  it with two or three Record IDs. The agency follows the law's own wording, so the same office
  can be named differently in different laws; that's by design (Decision Log, 2026-11-27).

**How to choose a policy area: rules of thumb from the fall 2026 review**
- **Go by what the money is for, not who spends it.** Addiction treatment in county jails →
  *Health and public health*; federal education grants run by sheriffs → *Education*; the
  Department of Revenue's low-income tax clinics → *Courts and legal services*.
- **Departments that do several things:** Conservation and Recreation's parks, beaches and trails
  → *Arts, culture, and recreation*; its forests, water, dams and wildfire work → *Environment and
  natural resources*. MassHealth and behavioral health → *Health and public health*.
- **Federal grants and bond items** are decided the same way as state money, by purpose. A bond
  item for one named project takes that project's area (the new Holyoke Soldiers' Home →
  *Veterans’ services*).
- **Earmark lists across many areas with no main purpose** → *Multiple*. If the law names a
  purpose ("local economic development projects"), use it.
- **Money for cities and towns:** with no set purpose → *General local aid*; with a set purpose,
  that purpose (municipal cybersecurity grants → *Government administration and oversight*).
- **Broadband** → *Economic development and workforce* (there's no broadband area).
- **Close calls:** pick one and write the alternative in the note ("could be Public safety"), so
  the next reviewer sees your reasoning.
- ***Unclassified/other*** is a last resort and needs an explanation in `review/research_log.md`.

### Bond laws

A bond law lists projects (items) and, separately, how much the state may borrow for them
(borrowing limits). The program records both (DESIGN §7.16) and compares them on every run:
`validate` says `bond totals: 39 of 47 in-scope limits match their items, 8 reported in
bond_totals.csv`. Each limit that doesn't match is a line in `reports/validation/bond_totals.csv`
and a `borrowing_limit` line on the review queue.

**What a normal difference looks like** (all seen in 2021–2025):
- **Items less than the limit:** an item was reduced by veto, or pocket-vetoed. Pocket-vetoed
  items never became law, so they count $0 and are left out of the capital file.
- **Items more than the limit:** usually federal money.
  - `identified`: the item may only be spent "based upon a prior or anticipated future
    commitment of federal funds", so the limit is the state's share, and the federal share is
    items − limit. It's left out of the capital total (example: 2020 ch. 383 item 6121-2114, $4.4B
    of items, $880M limit, $3.52B federal).
  - `unknown`: federal money is expected but the law gives no amount: borrowing that depends on
    federal reimbursement (2021 ch. 15 item 4000-2026), notes that cover only "a portion" of the
    costs (2020 ch. 383 §34), or a gap the law doesn't explain (2024 ch. 139 §4). It stays in the
    total, flagged.

**What to do:** for each difference, read the law around the items and the borrowing section,
then mark its queue lines explained with the reason (a veto, a federal share, or "the law doesn't
say").

**What to check:** spot-check at least five borrowing limits and five items in the capital file
against the law text: amount, sections or items covered, bond name, maximum term, final date,
paying fund, and how long the money may be spent. The fall 2026 group's spot-checks found real
problems (a kind of borrowing the program had missed; spending end dates that differ by section).

**If something's wrong**
- **A difference with no explanation:** record what you found in `review/research_log.md`; it's
  a known limitation for the codebook.
- **A new kind of borrowing or wording:** open an issue about `read_bonds`, with the law and
  section.

---

## 7. Validate and publish

**What to do:** type `pytest`, then `python -m ma_approps validate`.

`pytest` should end with a green line saying how many tests passed and none failed. `validate` prints one line per check;
a clean year looks like this (your numbers will differ):

```
schema problems: 0; unexplained unread rows: 0
excluded laws approved inside the window: 1 (2022-24); check each is left out on purpose (runbook step 1; reported, not a failure)
amendment amounts: 92 changes, 27 to review in amendment_amounts.csv (each goes to a person: Q21, Q27)
CTHRU comparison: 4436 match, 87 differ (82 unexplained) in cthru_mismatches.csv (reported, not a failure)
bond totals: 39 of 47 in-scope limits match their items, 8 reported in bond_totals.csv (reported, not a failure: Q11)
law status: 25 checked, 16 partly checked, 11 not checked, in reports/law_status.csv
coverage: 0 in-scope laws with no row, 1 item whose fund shares don't add up to 100%, in coverage_problems.csv (reported, not a failure)
descriptions: 6802 of 6802 budget rows (100.0%; the target is at least 99%)
corrections not reaching the main file: 0 in correction_problems.csv (reported, not a failure)
hand-kept rows (config/manual_rows.csv, target zero): 2 (1993-52 1, 2022-268 1)
catalog drift: 4 changes in CTHRU names or departments of catalog items, in catalog_drift.csv and the review queue
```

Only the first line can fail the run. The others are reported for you to check; each names the
report in `reports/validation/` with the details. ("Unexplained" CTHRU differences there include
the ones marked explained in the queue; the review queue is the list still to do.)

**What "done" looks like**
- tests pass, and the first line of `validate` says `schema problems: 0; unexplained unread rows: 0`;
- the review queue has no lines left, or only lines you've marked explained;
- every annual-budget item showing **Veto status** *vetoed* at $0 is a real veto. The program reads
  an item CTHRU doesn't list as vetoed, so check each against the Governor's veto message for that
  budget and the bill's history (an item "passed over veto" was overridden). A misread one gets a
  row in `review/corrections.csv` (amount and veto status), as 1231-1000 in FY2025 did
  (`review/research_log.md`, Q29);
- `reports/law_status.csv` gives each law's status (`checked`, `partially_checked` or
  `not_checked`) and the note that fills the spreadsheet's last column, "Source or calculation for
  total". A `partially_checked` law points you to its differences in
  `reports/validation/cthru_mismatches.csv` or `bond_totals.csv`;
- `config/manual_rows.csv` is empty, or each row is justified (see step 8);
- `reports/validation/coverage_problems.csv` is empty or each line is understood: a law with no
  row in the data (find why the program didn't read it) or an item whose fund shares don't add up
  to 100% (usually a misprint in the law; note it in `review/research_log.md`);
- `reports/validation/correction_problems.csv` is empty: each line is a fix in
  `review/corrections.csv` that didn't reach the main file. Fix its record ID, field or
  `expected_old_value`, or delete it if it's no longer needed;
- at least 99% of budget rows have a description.

**Have people check a random sample.** Type `python -m ma_approps sample`. It writes
`reports/random_review_sample.csv`: 200 rows of the main file (change with `--size`; the same
`--seed` gives the same rows). Save a copy for the reviewers, and have everyone work from that
copy: the main file changes when the program runs again, so don't draw a new sample. An "Amount
source" column says whether the amount came from CTHRU (annual budgets) or from the law's own
text; rows from the law text have no second check, so read those closely. Each reviewer checks
their rows against the law (the Source URL column links to it) and fills in the blank columns on
the right. Put each mistake they find in `review/corrections.csv`, or, if it's a pattern that will
come back, ask for it to be handled in the program. For each row they confirm is right, add a line
to `review/corrections.csv` too, so the row says *Human reviewed* in the spreadsheet: its
`record_id`, `field` = `Human review status`, `new_value` = `Human reviewed`, `expected_old_value`
left blank, the reviewer's name, the date, and a `note` such as `Random-row review 2027: every
column matches the law`.

**Totals in Excel.** What each column means is in [`CODEBOOK.md`](CODEBOOK.md), with the counting
rules and the known limitations. Never add up "Appropriation/change ($)": it includes money the
counting rules leave out (federal grants, transfers, carried-over balances, interim budgets, and
chargebacks). Sum **"Amount counted toward total ($)"** instead, and filter **"Counts toward
total?"** to *Yes* to see only the rows that count. In the main file that gives the operating
total, in the capital file the separate capital total; the `export` stage prints both (step 5), so
you can check your Excel figure against it. The ready-made totals are in
**`data/output/ma_appropriations_summary_cy….csv`**: the counted total by fiscal year, by fiscal
year and policy area, and by fiscal year and funding action, plus the capital total ("All years"
rows give the grand totals). Use it for charts and tables instead of adding the rows up by hand.

**Update the codebook.** Add the year's new known limitations (from `review/research_log.md` and
the explanations you wrote), and update its "Draft of…" line with the date of the run and of the
CTHRU download.

**Publish the year.**
1. **Run once more, from a fresh download:** `python -m ma_approps run --stage all` (step 4 says
   why), and check `validate` is still clean.
2. **Share the work:** commit your changes, push the branch, open a pull request and merge it
   (Appendix A). The finished files themselves are never committed: they go on the release.
3. **Note the version:** type `git log -1 --oneline`. The short code at the start (like `0aa5555`)
   names the exact version of the program that made the files.
4. **Make a GitHub release** (a fixed, downloadable copy): on the project's GitHub page, click
   **Releases**, then **Draft a new release**. Create a tag named for the run, such as
   `dataset-2027-01-15`, from the `main` branch. In the notes, give the version code from step 3,
   the date of the CTHRU download, and the totals `export` printed. Attach the four files from
   `data/output/` and, from that run, `reports/law_status.csv` and the files in
   `reports/validation/`. Click **Publish release**.
5. **Send the files** to whoever needs them, with the release's link.

**Then record the year:**
- add Decision Log entries for anything you decided (DESIGN §20);
- update the task list in `OVERVIEW.md` §5.

---

## 8. When something breaks

- **Prefer fixing the reader to typing data in.** The project's rule is "automate, don't
  hand-annotate". If a kind of law can't be read, the reader should learn it, so next year
  doesn't hit the same problem.
- **`config/manual_rows.csv` is an escape hatch** for a true one-off that no reader should
  handle. Each row needs the exact source text (`source_quote`), who entered it and when.
  `validate` counts these rows; the target is zero.
- **Write down your reasoning** in `review/research_log.md` whenever a decision took more than one
  line.
- **Open a GitHub issue** for anything you can't fix (Appendix A), with the law, the section and
  what you expected.
- **A strange character in the program's messages on Windows** (`�2D` instead of `§2D`) is only
  the terminal's display; the files are right.

---

## Appendix A: git and GitHub in five commands

Git keeps the history of every change to the project; GitHub is the website that holds the shared
copy. You need five commands, typed in the project folder:

| Command | What it does | When |
|---|---|---|
| `git switch -c add-2026-laws` | makes a **branch**: your own line of changes, separate from the shared `main` until you merge it | once, at the start of the year's work (step 0) |
| `git status` | lists the files you've changed | any time |
| `git add config review docs` | marks your changes in those folders to be saved | before each commit |
| `git commit -m "Decide the 2026 candidate laws"` | saves the marked changes as one step in the history, with a description | after each piece of work (each step of this runbook, say) |
| `git push -u origin add-2026-laws` | sends your branch to GitHub | after committing (`git push` alone after the first time) |

**Never add** the files in `data/` or `reports/`, or `review/review_queue.csv`: they're rebuilt on
every run, and git is set to ignore them, so `git add` leaves them out.

**Pull request and merge.** On the project's GitHub page, GitHub offers to **Compare & pull
request** for a branch you've pushed. A pull request shows your changes for others to see; GitHub
runs the tests on it automatically (a green tick means they pass). When it's ready, click **Merge
pull request**. Your changes are then on `main`. Back in the terminal, type `git switch main`, then
`git pull`, to bring your computer up to date.

**Issues.** To report something you can't fix, open the project's GitHub page, click **Issues**,
then **New issue**, and describe it: the law, the section or Record ID, what you expected and what
the program did.

---

## Appendix B: known quirks of Massachusetts laws

- **Volume year vs. approval year:** a law's Acts volume (the "2020" in "2020 ch. 358") can differ
  from the year it was approved (January 2021). The program uses the volume for the law key and
  the approval date for the window.
- **"Approved in part":** the Governor can veto some sections and sign the rest. The law's status
  says so (e.g. 2002 ch. 244, 1993 ch. 52).
- **Inline veto markup** (crossed-out text) is a hint, not proof: the Legislature may have
  overridden the veto later (DESIGN §11.4).
- **Some old laws aren't in the Legislature's API**: 1993's weren't, 2002's were. The State
  Archives' website (https://archives.lib.state.ma.us/) has text and PDFs.
- **Mistyped item numbers** occur in the official text (e.g. "911-1003", which is missing a digit;
  issue #18). They're corrected in `config/item_number_fixes.csv`.
- **Misprinted law citations** occur too (2024 ch. 248 §35 cites the wrong chapter). They're
  corrected in `config/citation_fixes.csv`.
- **Misprinted fund shares:** FY2025's item 3000-4060 prints 80.49% and 19.41%, which add up to
  99.90%. `validate` lists any such item in `coverage_problems.csv`.
- **A law with no section headings** (2022 ch. 83 is one paragraph) is read as section 1.
- **Spending end dates can differ by section** within one bond law (2024 ch. 238).
- **Not all borrowing is "bonds":** 2020 ch. 383 §34 authorizes "federal grant anticipation notes",
  repaid from federal highway money.
- **Bond agency headings can mislead:** in 2022 ch. 140, two items sit under a Children and
  Families heading although they're higher education and public safety projects.
- **The Comptroller (CTHRU) books some things differently from the laws:** most fee-funded items
  and chargebacks as an estimate rather than a ceiling, and changes approved after a fiscal year
  closed not at all. The program allows for both (Decision Log, 2026-11-24).
