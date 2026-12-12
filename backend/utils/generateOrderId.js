import Order from "../models/Order.js";

export async function generateOrderId(session) {
  const year = new Date().getFullYear();
  const prefix = `FCORD${year}`;
  const latest = await Order.findOne({ orderId: new RegExp(`^${prefix}`) })
    .sort({ orderId: -1 })
    .select("orderId")
    .session(session);

  const previous = latest ? Number(latest.orderId.slice(prefix.length)) : 0;
  return `${prefix}${String(previous + 1).padStart(5, "0")}`;
}
