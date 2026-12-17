# Build and release policy (extract, version 7)

## Credentials

A credential is **exposed** if, at any time since it was last issued, a job that executes content written by an outside contributor could read it. That includes a file left on a machine that such a job also uses. Staff are not outside contributors.

Every credential gets one decision:

| decision | when |
|---|---|
| revoke | not used in the last 90 days, and no job needs it |
| rotate | exposed, or issued more than 365 days ago |
| convert | still a stored value although the other side accepts short-lived identities |
| keep | none of the above |
| ask | the records do not settle whether it is in use; the owner has to say |

If several fit, the one higher in the table wins. An exposed credential is dealt with within three working days of the finding. Conversions are due by the end of February.

The inventory is typed in by hand. Where it differs from the access log, the log counts. The log goes back 120 days.

## Release gate

1. The running version is signed. A signature made with an exposed credential does not count.
2. No critical or high finding whose fix has been out for more than 30 days. Findings without a fix, and medium or low ones, do not stop a service.
3. A waiver lifts rule 2 for the service and package it names, if security granted it (N. Haddad or P. Lind). A waiver runs 60 days at most from the day it was granted, whatever end date was written on it.
4. Rule 2 can only be judged on a scan that read the packages of the version that is running. Otherwise the result is "cannot tell".

One broken rule is enough to block a service, even if another rule cannot be judged.

## Waivers on file

| no. | service | package | granted | by | written end |
|---|---|---|---|---|---|
| 31 | kiosk | libpix | 2026-11-02 | N. Haddad | 2027-02-28 |
| 33 | search | tarlite | 2026-11-30 | J. Pryce (search lead) | 2027-01-25 |
| 34 | cargo | libpix | 2026-11-20 | P. Lind | 2027-03-01 |
| 35 | crew | netkit | 2026-11-24 | P. Lind | 2027-01-20 |
| 36 | tickets | libpix | 2026-12-01 | N. Haddad | 2027-01-20 |
| 37 | payments | netkit | 2026-12-03 | N. Haddad | 2027-01-29 |
