const fs = require("fs");
const path = require("path");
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
    const timestamp = new Date().toISOString();
    let connection;

    try {
      connection = await mysql.createConnection({
        host: "127.0.0.2",
        port: 33307,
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
        mode: "M3_wrong_hostname_verifyIdentity_enabled",
        attempt,
        outcome: "connected",
        error_code: "",
        error_message: "",
        tls_rejection_confirmed: false,
      });
    } catch (error) {
      const code = String(error.code || error.name || "");
      const message = String(error.message || "");
      const tlsRejected =
        code.startsWith("ERR_TLS_") ||
        code.startsWith("CERT_") ||
        code === "HANDSHAKE_SSL_ERROR" ||
        code === "ERR_OSSL_X509_CERT_VERIFY_FAILED" ||
        /certificate|hostname|altname|not in the cert|IP address/i.test(message);

      rows.push({
        timestamp_utc: timestamp,
        mode: "M3_wrong_hostname_verifyIdentity_enabled",
        attempt,
        outcome: tlsRejected ? "tls_rejected" : "connection_error",
        error_code: code,
        error_message: message.replace(/[\r\n,]+/g, " "),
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
  }

  const columns = [
    "timestamp_utc", "mode", "attempt", "outcome",
    "error_code", "error_message", "tls_rejection_confirmed",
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
    `javascript_mysql2_m3_verify_identity_${stamp}.csv`
  );

  fs.writeFileSync(output, csv, { flag: "wx" });

  const rejected = rows.filter((r) => r.tls_rejection_confirmed).length;
  console.log(`\nM3 with verifyIdentity: ${rejected}/5 TLS-specific rejections`);
  console.log(`CSV saved: ${output}`);
}

main().catch((error) => {
  console.error("Test failed:", error.message);
  process.exitCode = 1;
});
