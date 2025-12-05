// server.js
const express = require("express");
const http = require("http");
const { Server } = require("socket.io");
const bodyParser = require("body-parser");

const app = express();
const server = http.createServer(app);
const io = new Server(server, { cors: { origin: "*" } });

app.use(bodyParser.json());

let orders = {}; // In-memory store for demo

// Create order
app.post("/api/create-order", (req, res) => {
  const { orderId, total, phone } = req.body;
  orders[orderId] = { total, phone, status: "Pending" };
  res.json({ success: true });
});

// M-Pesa callback
app.post("/mpesa/callback", (req, res) => {
  const { orderId, resultCode } = req.body; // your callback payload
  if (resultCode === "0") {
    orders[orderId].status = "PAID";
  } else {
    orders[orderId].status = "FAILED";
  }

  // Push update to frontend via socket
  io.to(orderId).emit("paymentStatus", orders[orderId].status);

  res.status(200).json({ ResultCode: 0, ResultDesc: "Accepted" });
});

// Socket connection
io.on("connection", (socket) => {
  console.log("Client connected:", socket.id);

  // Join room per order
  socket.on("joinOrderRoom", (orderId) => {
    socket.join(orderId);
  });
});

server.listen(5000, () => console.log("Server running on 5000"));