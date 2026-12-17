import { Router } from "express";
import { db } from "./db.js";
import { requireLogin } from "./auth.js";

export const api = Router();
api.use(requireLogin);

api.get("/orders/:id", async (req, res) => {
  res.json(await db.orders.findById(req.params.id));
});
api.get("/orders", async (req, res) => {
  res.json(await db.orders.find({ customerId: req.user.customerId }));
});
api.get("/invoices/:id/pdf", async (req, res) => {
  const invoice = await db.invoices.findById(req.params.id);
  res.sendFile(invoice.path);
});
api.patch("/addresses/:id", async (req, res) => {
  res.json(await db.addresses.update(req.params.id, req.body));
});
