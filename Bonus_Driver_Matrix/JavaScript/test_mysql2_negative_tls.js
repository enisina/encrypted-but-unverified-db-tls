const fs = require("fs");
const path = require("path");
const mysql = require("mysql2/promise");

const caPath = path.resolve(__dirname, "../../Certificates/VerificationTest/ca.pem");
const ca = fs.readFileSync(caPath);

const scenarios = [
  {
    mode: "M1_untrusted_certificate",
    host: "localhost",
    port: 33310,
  },
  {
    mode: "M3_wrong_hostname",
    host: "127.0.0.2",
    port: 33307,
  },
];

function isTlsError(error) {
  const code = String(error.code || "");
  const message = String(error.message || "").toLowerCase();

  return (
    code.startsWith("ERR_TLS_") ||
    code.startsWith("CERT_") ||
    code === "DEPTH_ZERO_SELF_SIGNED_CERT" ||
    code === "SELF_SIGNED_CERT_IN_CHAIN" ||
    code === "UNABLE_TO_VERIFY_LEAF_SIGNATURE" ||
    code === "UNABLE_TO_GET_ISSUER_CERT_LOCALLY" ||
    code === "ERR_OSSL_X509_CERT_VERIFY_FAILED" ||
    message.includes("certificate") ||
    message.includes("hostname") ||
    message.includes("self-signed") ||
    message.includes("unable to verify")
  );
}

async function attempt(scenario, attemptNumber) {
  const startedAt = new Date().toISOString();
  let connection;

  try {
    connection = await mysql.createConnection({
      host: scenario.host,
      port: scenario.port,
      user: "tester",
      password: process.env.MYSQL_PASSWORD,
      database: "testdb",
      connectTimeout: 10000,
      ssl: {
        ca,
        rejectUnauthorized: true,
      },
    });

    await connection.query("SELECT 1");
    return {
      timestamp_utc: startedAt,
      mode: scenario.mode,
      attempt: attemptNumber,
      host: scenario.host,
      port: scenario.port,
      outcome: "connected",
      error_code: "",
      error_message: "",
      tls_rejection_confirmed: false,
    };
  } catch (error) {
    return {
      timestamp_utc: startedAt,
      mode: scenario.mode,
      attempt: attemptNumber,
      host: scenario.host,
      port: scenario.port,
      outcome: isTlsError(error) ? "tls_rejected" : "connection_error",
      error_code: error.code || error.name || "",
      error_message: String(error.message || "").replace(/[\r\n,]+/g, " "),
      tls_rejection_confirmed: isTlsError(error),
    };
  } finally {
    if (connection) {
      await connection.end().catch(() => {});
    }
  }
}

async function main() {
  if (!process.env.MYSQL_PASSWORD) {
    throw new Error("MYSQL_PASSWORD is not set in this PowerShell session.");
  }

  if (!fs.existsSync(caPath)) {
    throw new Error(`CA file not found: ${caPath}`);
  }

  const rows = [];

  for (const scenario of scenarios) {
    console.log(`\n${scenario.mode}: ${scenario.host}:${scenario.port}`);

    for (let i = 1; i <= 5; i++) {
      const result = await attempt(scenario, i);
      rows.push(result);
      console.log(
        `Attempt ${i}: ${result.outcome}` +
        (result.error_code ? ` (${result.error_code})` : "")
      );
    }
  }

  const columns = [
    "timestamp_utc", "mode", "attempt", "host", "port",
    "outcome", "error_code", "error_message",
    "tls_rejection_confirmed",
  ];

  const csvCell = (value) =>
    `"${String(value ?? "").replace(/"/g, '""')}"`;

  const csv = [
    columns.join(","),
    ...rows.map((row) => columns.map((key) => csvCell(row[key])).join(",")),
  ].join("\n") + "\n";

  const stamp = new Date().toISOString().replace(/[-:]/g, "").replace(/\.\d{3}Z$/, "Z");
  const outputDir = path.join(__dirname, "Results");
  fs.mkdirSync(outputDir, { recursive: true });
  const outputPath = path.join(outputDir, `javascript_mysql2_negative_tls_${stamp}.csv`);

  fs.writeFileSync(outputPath, csv, { flag: "wx" });

  console.log("\nSummary:");
  for (const scenario of scenarios) {
    const matching = rows.filter((r) => r.mode === scenario.mode);
    const rejected = matching.filter((r) => r.tls_rejection_confirmed).length;
    console.log(`${scenario.mode}: ${rejected}/5 TLS-specific rejections`);
  }

  console.log(`\nCSV saved: ${outputPath}`);
}

main().catch((error) => {
  console.error("Test script failed:", error.message);
  process.exitCode = 1;
});
