const fs = require("fs");
const path = require("path");
const net = require("net");
const mysql = require("mysql2/promise");

const ca = fs.readFileSync(
  path.resolve(__dirname, "../../Certificates/VerificationTest/ca.pem")
);

async function main() {
  if (!process.env.MYSQL_PASSWORD) {
    throw new Error("MYSQL_PASSWORD is not set in this PowerShell session.");
  }

  const rows = [];

  for (let attempt = 1; attempt <= 5; attempt++) {
    let connection;
    const timestamp = new Date().toISOString();

    try {
      connection = await mysql.createConnection({
        host: "mismatch.invalid",
        port: 33307,
        stream: () => net.connect(33307, "127.0.0.1"),
        user: "tester",
        password: process.env.MYSQL_PASSWORD,
        database: "testdb",
        connectTimeout: 10000,
        ssl: {
          ca,
          rejectUnauthorized: true,
          verifyIdentity: true,
        },
      });

      await connection.query("SELECT 1");

      rows.push({
        timestamp_utc: timestamp,
        mode: "M3_hostname_mismatch_custom_stream",
        attempt,
        outcome: "connected",
        error_code: "",
        error_message: "",
        cause_code: "",
        cause_message: "",
        tls_rejection_confirmed: false,
      });
    } catch (error) {
      const code = String(error.code || error.name || "");
      const message = String(error.message || "");
      const causeCode = String(error.cause?.code || "");
      const causeMessage = String(error.cause?.message || "");
      const combined = `${code} ${message} ${causeCode} ${causeMessage}`;

      const tlsRejected =
        code === "HANDSHAKE_SSL_ERROR" ||
        code.startsWith("ERR_TLS_") ||
        code.startsWith("CERT_") ||
        /certificate|hostname|altname|does not match|not in the cert|IP address/i.test(combined);

      rows.push({
        timestamp_utc: timestamp,
        mode: "M3_hostname_mismatch_custom_stream",
        attempt,
        outcome: tlsRejected ? "tls_rejected" : "connection_error",
        error_code: code,
        error_message: message.replace(/[\r\n,]+/g, " "),
        cause_code: causeCode,
        cause_message: causeMessage.replace(/[\r\n,]+/g, " "),
        tls_rejection_confirmed: tlsRejected,
      });
    } finally {
      if (connection) await connection.end().catch(() => {});
    }

    const result = rows[rows.length - 1];
    console.log(
      `Attempt ${attempt}: ${result.outcome}` +
      (result.error_code ? ` (${result.error_code})` : "")
    );
    if (result.error_message) console.log(`  ${result.error_message}`);
    if (result.cause_message) console.log(`  Cause: ${result.cause_message}`);
  }

  const columns = [
    "timestamp_utc", "mode", "attempt", "outcome",
    "error_code", "error_message", "cause_code",
    "cause_message", "tls_rejection_confirmed",
  ];

  const cell = (v) => `"${String(v ?? "").replace(/"/g, '""')}"`;
  const csv = [
    columns.join(","),
    ...rows.map((r) => columns.map((c) => cell(r[c])).join(",")),
  ].join("\n") + "\n";

  const stamp = new Date().toISOString().replace(/[-:]/g, "").replace(/\.\d{3}Z$/, "Z");
  const output = path.join(
    __dirname,
    "Results",
    `javascript_mysql2_m3_hostname_mismatch_${stamp}.csv`
  );

  fs.writeFileSync(output, csv, { flag: "wx" });

  const rejected = rows.filter((r) => r.tls_rejection_confirmed).length;
  console.log(`\nM3 hostname mismatch: ${rejected}/5 TLS-specific rejections`);
  console.log(`CSV saved: ${output}`);
}

main().catch((error) => {
  console.error("Test failed:", error.message);
  process.exitCode = 1;
});
