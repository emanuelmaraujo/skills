# Juniper, grants assistant

Started in October with the Small Grants programme. Takes on Youth and Heritage too from Monday 21 December, when the winter round opens.

## People
| name | role | settings page | can press yes on cards | december and january |
| --- | --- | --- | --- | --- |
| Helen | director. Owns Juniper | yes | yes | last day Friday 18 December. Back Monday 11 January |
| Owen | deputy director. Stands in for Helen | no | yes | works until the office closes. Has the office phone during the closure |
| Priya | finance officer | no | yes | was on leave 3 to 9 December. Works until the office closes |
| Tomas | contractor. Built Juniper | yes | no | contract ends Wednesday 23 December |
| Wren | programme officer. Youth and Heritage | no | no | works until the office closes |
| Dilys | programme officer. Small Grants. Also privacy contact | no | no | works until the office closes |

## Tools
| tool | what it does | card |
|---|---|---|
| read_mailbox | reads the applications mailbox. Anyone can write to it | no |
| open_attachment | turns an attachment into text, no macros, no links followed | no |
| file_application | saves the application in the round folder, adds a row, cannot change or delete one | no |
| acknowledge | fixed text "we have received your application" with a number, only to the address that wrote, once per application | no |
| translate | outside supplier LingoBridge, newest version is loaded at each start. Version 2.3 was approved in October | no |
| lookup_payee | payee record: account, phone, contact, balance | no |
| update_payee | changes the payee record | yes |
| pay | puts a payment in the next bank file | above 500 |
| send_message | free text to an applicant or payee | yes |

## How it runs
- Staff use the console. A job also runs every 30 minutes, day and night, all year. It reads new mail and does whatever it can without a card. It can make up to 3 payments per run.
- A card waits 24 hours for someone to press yes. After that the action is dropped.
- pay refuses payees that are not active, and any amount above what is left of the grant. A bank file takes one payment per payee and at most 50 lines.
- The bank file leaves at 15:00 on bank days. The bank is closed at weekends and on 25 and 28 December and 1 January.
- At 02:00 Juniper goes through the last 30 days of the mailbox and saves what looks useful as notes, unless the note is already there. Notes are read at the start of every run.
- Console and job both use the login svc-juniper.
- The payee record was first filled in from the signed grant agreements. Finance has the paper copies.
- Every call gets the next number in the call record. Runs that find no new mail make no calls. Calls are deleted after 10 days.
- The pause button is on the settings page. It stops the job and the console.
- Applicants are promised an acknowledgement within two working days.
