require("dotenv").config();
const express = require("express");
const cors = require("cors");
const routes = require("./routes");

const app = express();
const port = process.env.PORT || 3000;

app.enable("json spaces");
app.enable("strict routing");

app.use(cors());
app.use(express.json());

app.use("/api", routes);

app.use((req, res) => {
  res.status(404).json({ error: "Sahifa topilmadi" });
});

app.use((err, req, res, next) => {
  console.error(`Server xatosi: ${err.message}`);
  res.status(500).json({ error: "Ichki server xatosi" });
});

app.listen(port, () => {
  console.log(`Server ishga tushdi: http://localhost:${port}`);
});
