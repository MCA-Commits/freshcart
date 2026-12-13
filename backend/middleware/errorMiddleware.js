export function notFound(req, res) {
  res.status(404).json({ message: `Route not found: ${req.originalUrl}` });
}

export function errorHandler(error, _req, res, _next) {
  const status = error.statusCode || (error.name === "ValidationError" ? 400 : 500);
  res.status(status).json({
    message: status === 500 ? "Internal server error" : error.message
  });
}
