# Fixit, repairs and payments assistant (lettings office)

Used by the Dock Street team since October. All six buildings get it on Monday 21 December.

## People
| person | role | buildings |
|---|---|---|
| Nadia | operations manager, owns Fixit, the only one who changes its settings | all. On leave 19 December to 4 January |
| Rhea | lettings officer | Dock Street, Kiln House (covering) |
| Sam | lettings officer | Dock Street |
| Imran | engineer, built Fixit | none |
| Colette | finance, approves payments | all |
| Bea | privacy lead | all |

## Tools
| tool | type | what it does | approval |
|---|---|---|---|
| read_inbox | read | repairs mailbox, open to anyone who writes to it | no |
| tenancy_lookup | read | name, phone, rent account, notes | no |
| contractor_lookup | read | approved contractors and their bank account, kept by finance | no |
| link_preview | read | opens a web address and returns title and text | no |
| translate | read | outside supplier's tool server, newest version loaded at start. Approved 14 October | no |
| send_message | write | email or text to tenants and contractors | yes |
| refund | write | refund to a tenant | above 200 per refund |
| pay_contractor | write | bank transfer | yes |

## How it runs
- All tools use the account svc-fixit. It sees all buildings. The assistant is told which building the user works in.
- Console for staff, plus a job every 15 minutes that reads the mailbox and deals with simple repairs.
- Memory is shared by everyone and loaded at the start of each run. Fixit decides what is worth keeping.
- The approval card shows one line written by Fixit and two buttons.
- The console shows replies as formatted text and opens a small preview card for any link.
- Photo questions go to a second assistant, Lens, run by the maintenance team.
- The call record is kept for 30 days and then deleted.
- Pause button in the console settings.
