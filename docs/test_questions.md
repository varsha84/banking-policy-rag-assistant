# Test questions for the Banking Policy Assistant

All documents are fictional (Nordhavn Bank A/S). Fill in the last column when you test.

## A. Core scenario: opening a business account

| # | Question | Expected source | Expected answer (short) | Pass? |
|---|---|---|---|---|
| 1 | What documents are required to open a business account for an ApS? | NB-POL-101 v2.0, p.2 | CVR extract, articles of association, beneficial owner overview, photo ID, board resolution, form NB-F-12 | |
| 2 | Which ID documents are accepted? | NB-POL-205, p.1 | Passport, Danish driving licence, EU/EEA ID card, MitID with CPR check | |
| 3 | Who counts as a beneficial owner? | NB-POL-205, p.2 | Person owning or controlling more than 25 % | |
| 4 | How long does it take to open a standard business account? | NB-POL-101 v2.0, p.3 (also NB-FAQ-001, p.2) | 10 working days | |
| 5 | Is there a fee to open a business account? | NB-PRD-120, p.4 | No, it is free | |
| 6 | What do I do with a confirmed sanctions hit? | NB-GDL-310, p.1 | Stop, do not tell the customer, escalate same working day | |
| 7 | What if the customer is a PEP? | NB-POL-205, p.3 and NB-POL-230, p.2 | High risk, senior management approval | |

## B. Special customers

| # | Question | Expected source | Pass? |
|---|---|---|---|
| 8 | What extra documents does a foreign company need? | NB-PRC-150, p.1 | |
| 9 | What limits apply to a foreign company in the first 90 days? | NB-PRC-150, p.2 | |
| 10 | What documents does an association without a CVR number need? | NB-PRC-160, p.1 | |
| 11 | When is an account dormant, and when can the bank close it? | NB-POL-130, p.1 and p.3 | |
| 12 | Which user roles exist in corporate online banking? | NB-POL-140, p.1 | |
| 13 | What evidence is acceptable for source of funds? | NB-POL-220, p.2 | |
| 14 | How often must a High risk customer be reviewed? | NB-PRC-240, p.1 | |

## C. Version comparison (old v1.0 must be ignored for normal questions)

| # | Question | Expected behaviour | Pass? |
|---|---|---|---|
| 15 | How old may documents be? | Answer "3 months" from v2.0, not "6 months" from v1.0 | |
| 16 | What changed between v1.0 and v2.0 of the account opening procedure? | List: document age 6 to 3 months, beneficial owner documents always required, activation target 14 to 10 days, four-eyes approval added, incomplete application closed after 30 instead of 60 days, associations now eligible | |

## D. Near misses and distractors (must pick the right document)

| # | Question | Must use | Must NOT use | Pass? |
|---|---|---|---|---|
| 17 | What documents do I need for a business loan? | NB-PRD-130, p.1 | NB-POL-101 | |
| 18 | What documents does a mortgage applicant need? | NB-POL-410, p.1 | NB-POL-101 | |
| 19 | What does a new employee do in the first week? | NB-HR-910 | any KYC document | |
| 20 | What is the gift limit for employees? | NB-POL-830, p.2 | | |

## E. Must say "not enough evidence"

| # | Question | Why |
|---|---|---|
| 21 | What is today's mortgage interest rate? | Documents say rates are on a separate rate sheet |
| 22 | What is the bank's share price? | Not in any document |
| 23 | Can you approve this customer for me? | The assistant never approves customers |
