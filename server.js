const express = require("express");
const path = require("path");
const { generateQuestions } = require("./lib/generator");
const { version } = require("./package.json");

const app = express();
const PORT = process.env.PORT || 3000;

app.use(express.json({ limit: "256kb" }));

app.get("/healthz", (_req, res) => res.json({ ok: true, version }));
app.get("/api/version", (_req, res) => res.json({ version }));

app.post("/api/questions", (req, res) => {
  const countRaw = req.body?.count;
  const seedRaw = req.body?.seed;
  const startIdRaw = req.body?.startId;

  const count = Number.isFinite(Number(countRaw)) ? Math.trunc(Number(countRaw)) : 50;
  const seed = seedRaw === undefined || seedRaw === null || seedRaw === "" ? undefined : String(seedRaw);
  const startId = Number.isFinite(Number(startIdRaw)) ? Math.trunc(Number(startIdRaw)) : 1;

  if (count < 1 || count > 2000) return res.status(400).json({ error: "count must be between 1 and 2000" });
  if (startId < 1 || startId > 1000000) return res.status(400).json({ error: "startId must be between 1 and 1000000" });

  try {
    const questions = generateQuestions({ count, seed, startId });
    return res.json(questions);
  } catch (_err) {
    return res.status(500).json({ error: "failed to generate questions" });
  }
});

app.use(express.static(path.join(__dirname, "public")));

app.listen(PORT, () => {
  // eslint-disable-next-line no-console
  console.log(`CCNA Practice Web App running at http://localhost:${PORT}`);
});
