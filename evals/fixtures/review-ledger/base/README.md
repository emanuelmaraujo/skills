# billing

Multi-tenant invoicing core used by the shop and the subscription workers.

- Amounts are integer cents.
- Every public method takes `tenant_id` first; a tenant must never see or change another tenant's data.
- Payment provider webhooks can be delivered more than once and out of order.

Run the tests with `python -m unittest discover -s tests`.
