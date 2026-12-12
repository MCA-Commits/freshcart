import "dotenv/config";
import express from "express";
import cors from "cors";
import { connectDatabase } from "./config/database.js";
import orderRoutes from "./routes/orderRoutes.js";
import { errorHandler, notFound } from "./middleware/errorMiddleware.js";

const app = express();

app.use(cors({ origin: process.env.CORS_ORIGIN || "http://localhost:5173", credentials: true }));
app.use(express.json({ limit: "1mb" }));

app.get("/api/health", (_req, res) => res.json({ status: "ok" }));
app.use("/api/orders", orderRoutes);
app.use(notFound);
app.use(errorHandler);

const port = Number(process.env.ORDER_API_PORT) || 5000;

connectDatabase()
  .then(() => app.listen(port, () => console.log(`FreshCart API listening on port ${port}`)))
  .catch((error) => {
    console.error("Database connection failed", error);
    process.exit(1);
  });
