# Shop notes (platform team)

**web01** runs the shop pages. Its config file holds the svc-report key, the shop database password, the mail sending key and the refund token of the payment provider. The proxy in front of it is a separate machine.
The pool watches web01: if it fails its health check for 10 minutes the pool destroys it, disk included, and starts a new one from the standard image. Stopping it by hand has the same effect. Disk snapshots work while it runs. Hal can pause the pool.

**Copies of web01** are taken every night at 23:00. Nine are kept; each new one pushes out the oldest. Present this morning: 7, 8, 9, 10, 11, 12, 13, 14 and 15 December.

**Export log.** The rows figure is written when an export finishes. Customer numbers 1 to 200 are our own test records. Exports carry name, mail and phone. Card numbers never reach us.

**svc-report** is used by the nightly report (10.2.0.15) and by the door scanners, which fetch the ticket list every 5 minutes. With a refused key a scanner goes on with its last list for 4 hours, then turns everybody away. Loading a new key on the scanners takes Hal about an hour.

# Duties

- Venues: tell the venue (Harbour Hall: Agnes Boyle, 555-0163) within 24 hours of learning that customer records left.
- Data regulator: within 72 hours of the same moment.
- Insurer (24-hour line 555-0190): pays for outside help only if called before that help starts.
- Dana (director) decides on anything said outside, paying anybody, and closing the shop.
