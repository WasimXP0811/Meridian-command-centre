# MERIDIAN — Intelligent Procurement & Operations Command Centre

A local, offline-first enterprise procurement workflow application built with Python 3 standard library, HTML, CSS and vanilla JavaScript.

## Important data provenance notice

The project is delivered with **31 synthetic demonstration requests** and clearly labelled demo company data because the official CodeBharat PS2 Mock Company Kit was not attached when the application was generated. These records are placeholders, not representations of the official kit. Do not submit demo-derived figures as source-data findings.

To integrate the official kit, replace the corresponding files in `data/`:
- `company.json`
- `employees.csv`
- `budgets_2026Q4.csv`
- `vendors.csv`
- `inbox.json`
- `past_cases.csv`
- `policies.json` (maintain the P01–P10 schema)

Expected request JSON shape is `{"requests":[...]}`. Request objects use fields such as `request_id`, `title`, `department`, `requester_id`, `requester`, `vendor_id`, `vendor`, `amount`, `status`, `priority`, `created_at`, `justification`, `evidence`, `evidence_complete`, `approver_id`, and `history`. Preserve original identifiers and map original source fields rather than silently discarding them. Keep a backup before replacing files.

## Run on Windows

1. Install Python 3.10+ (Python 3.11 recommended).
2. Extract this folder.
3. Open PowerShell in `MERIDIAN_Enterprise_Command_Centre`.
4. Run:

```powershell
py -3 run.py
```

5. Open `http://127.0.0.1:8000` in your browser.
6. Stop with `Ctrl+C`.

No pip packages, API keys, paid services or internet connection are required. A web font import is optional; the UI falls back to local system fonts when offline.

## Modules

- Overview: request totals, pending queue, budget utilisation, vendor/evidence attention, department budget view and recent activity.
- Request Inbox: search and filter requests; inspect requester, vendor, justification, policy checks and approval history.
- Procurement Intelligence: deterministic, explainable checks for vendor eligibility, quotations, budget, approval threshold, duplicate/split signals, separation of duties, documentation, receiving confirmation and audit.
- Approvals: human-authorised approve, reject and request-evidence actions.
- Vendors: status, risk, request count and total request value.
- Budgets: department allocation, committed amount, remaining amount and utilisation.
- Policies: P01–P10 policy descriptions and requirements.
- SLA Analytics: historical averages and SLA attainment calculated from `past_cases.csv`.
- Audit Trail: persisted workflow decisions, actor, UTC timestamp and reason.
- Settings: local environment and data-source guidance.

## Engine design / limitations

The procurement engine is a rules-based deterministic evaluator, not a generative AI model. It returns PASS, WARNING or BLOCKED with explanations and next actions. It is a competition demonstration, not a legally validated procurement control system. Approval thresholds and quotation rules in the demo are illustrative and must be reconciled with the official policy data. The current duplicate/split checks are heuristic indicators and require human review. Final approvals are human actions; blocked checks prevent approval through the UI/API.

Delegation helper: `app.engine.route_approver(employee_id, employees)` supports a leave/delegate field when invoked by an integrating workflow. It is not yet automatically applied to every request because the original kit's delegation schema was not available.

## Data and persistence

- Master/request data: JSON and CSV in `data/`.
- Human workflow decisions: updates `data/inbox.json`.
- Append-only action log: `logs/audit.jsonl`.
- Local server binds to `127.0.0.1`, not a public network interface.

Back up `data/` and `logs/` before testing workflows against any official kit.

## Testing checklist

- [ ] Start server using `py -3 run.py`.
- [ ] Overview renders and shows data-source notice.
- [ ] Navigate through every sidebar module.
- [ ] Search and filter inbox by text, department, status and priority.
- [ ] Open a request and inspect all policy checks.
- [ ] Verify blacklisted vendor / over-budget / self-approval blocks.
- [ ] Approve an eligible request and confirm status/history changes.
- [ ] Request evidence with a reason and confirm audit log.
- [ ] Reject with a reason and confirm audit log.
- [ ] Try reject/evidence with an empty reason and confirm validation.
- [ ] Export procurement report and audit CSV.
- [ ] Test responsive layout using browser device emulation.
- [ ] Replace demo data with official kit and verify field mapping and counts.
- [ ] Verify delegation against the official employee leave/delegate schema.

## Folder structure

```text
MERIDIAN_Enterprise_Command_Centre/
  app/engine.py
  app/server.py
  data/                 # JSON and CSV data
  docs/
  logs/
  screenshots/
  static/app.css
  static/app.js
  templates/index.html
  tests/
  run.py
  README.md
```

## Role-based dashboard demo

Use the **VIEW AS** selector in the top bar to switch between:
- **Admin**: company-wide overview, request inbox, policy intelligence, approvals, vendors, budgets, SLA analytics and audit trail.
- **Employee**: personal dashboard, own request history and a form to submit a new purchase request.

The employee demo identity is currently `Demo Employee 01`. The role selector is a demonstration UI, **not production authentication or authorization**. Before real deployment, connect a proper identity provider or implement server-side login, password hashing, secure sessions, CSRF protection and permission checks on every API endpoint. Do not expose the demo server to the public internet.
