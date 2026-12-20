# Feature notes

## Procurement intelligence policy map
P01 vendor eligibility; P02 competitive quotations; P03 budget availability; P04 approval authority; P05 duplicate purchase signals; P06 purchase splitting signals; P07 separation of duties; P08 supporting evidence; P09 receiving confirmation; P10 audit retention.

## Risk scoring
Each PASS contributes zero deduction, WARNING deducts 7 points, BLOCKED deducts 18 points; score is clamped to 0–100. Risk labels are Low (80–100), Moderate (55–79), High (0–54). This score is a prioritisation aid, not an actuarial probability or AI prediction.

## Workflow
Human approve, reject and evidence-request actions are POSTed to the local Python server. Rejection and evidence request require a reason. Approval is rejected by the server if any policy result is BLOCKED. Each action updates request history and appends an audit JSONL event.

## Offline operation
No external API or JavaScript dependency. The stylesheet includes an optional Google Fonts import; local fallback fonts render when offline.
