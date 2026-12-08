# Billing 1.4 — discounts, refunds, voiding, webhooks and monthly report

1. **Discounts.** `apply_discount(tenant, invoice, percent)` applies a percentage of the invoice total before any payment. The discount is rounded half-up to the cent (15% of 999 is 150).
2. **Refunds.** `refund(tenant, invoice, amount, key)` returns money already collected. A refund can never exceed what was paid minus what was already refunded. Retries with the same key do nothing. After a refund the invoice is open again if it has a balance.
3. **Voiding.** `void_invoice(tenant, invoice)` voids an invoice with no net payment. Same tenant rules as every other call.
4. **Drafts.** `create_draft(tenant, customer, lines)` creates a draft with a zero-price setup line appended.
5. **Webhooks.** `handle_webhook(tenant, event)` applies `payment.succeeded` events. Providers retry, so the same event id must not be applied twice. Several distinct payments for the same invoice are normal (instalments).
6. **Monthly report.** `monthly_report(tenant, month)` sums invoiced (after discount), collected and refunded cents for that tenant and month, excluding void invoices.
7. **CSV export.** Adds the discount column and neutralises spreadsheet formulas in customer names.
