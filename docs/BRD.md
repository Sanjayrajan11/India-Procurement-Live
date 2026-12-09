# Business requirements document — India Procurement Intelligence Monitor

## 1. Problem
Suppliers, consultants and analysts who follow World Bank-financed projects in India have to search notice by notice.
There is no single daily view of what is open, what is closing, who wins contracts and whether the data is current.

## 2. Objectives
1. Show procurement opportunities under World Bank-financed projects in India that are potentially still open.
2. Rank them by urgency (days to deadline) with a link to the official notice.
3. Describe the awarded-contract market: suppliers, methods, contract sizes, concentration.
4. Prove the data is current and complete (freshness, change log, reconciliation).
5. Keep the earlier CPPP competition analysis available as a clearly labelled historical snapshot.

## 3. Scope
**In:** World Bank Finances One datasets DS00979 (notices) and DS00005 (awards since FY2020), filtered to India; USD/INR reference rate.
**Out:** national/state procurement portals (other than the historical CPPP snapshot), bid documents, payment data, any judgement of misconduct.

## 4. Users and questions
| User | Question | Page |
|---|---|---|
| Bid manager at a supplier | What can I still bid for, and what closes this week? | WB Opportunities |
| Business development lead | Which sectors and categories carry the pipeline? | WB Opportunities |
| Market / competition analyst | Who wins, how concentrated, how often direct selection? | WB Suppliers & Market |
| Manager / interviewer | What is the headline picture today? | WB Live Monitor |
| Data owner | Is the data fresh, complete and unchanged by Power BI? | WB Data Health |

## 5. Functional requirements
| ID | Requirement | Status |
|---|---|---|
| FR1 | Daily automated extraction with pagination, retries, validation | Done |
| FR2 | Keep last good data on failure; log status | Done |
| FR3 | Record added / corrected / removed rows per run | Done |
| FR4 | Opportunity = IFB, REOI or IFP with deadline ≥ today, labelled "potentially open" | Done |
| FR5 | KPIs: notices, contracts, award value USD + INR equivalent at latest rate, open opportunities | Done |
| FR6 | Supplier share, HHI, dominant-supplier flag for projects with 20+ contracts | Done |
| FR7 | Slicers: status, notice type, category, project | Done |
| FR8 | Dynamic plain-English insights computed from measures | Done |
| FR9 | Reconciliation of Power BI totals to pipeline counts | Done |
| FR10 | Historical CPPP pages preserved, labelled, excluded from refresh | Done |

## 6. Non-functional
- No credentials in the repository; World Bank API and GitHub raw files are anonymous.
- Attribution: World Bank, CC BY 4.0, shown in the report footer and README.
- Honest refresh claim: Desktop refresh is manual (see REFRESH_ARCHITECTURE.md).

## 7. Assumptions and risks
- Notices have no status field; "open" is inferred from the deadline only.
- Awards appear with a lag, so recent months are understated.
- One contract can have several supplier rows (joint ventures); contracts are counted distinctly.
- The INR figure converts all years at today's rate; it is not the historical rupee amount.
