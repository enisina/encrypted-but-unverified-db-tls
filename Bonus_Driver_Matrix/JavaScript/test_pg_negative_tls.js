const fs = require("fs");
const path = require("path");
const { Client } = require("pg");

const password = process.env.POSTGRES_PASSWORD;
if (!password) {
  throw new Error("POSTGRES_PASSWORD is not set in this PowerShell session.");
}

const caPath = path.resolve(__dirname, "../../Certificates/VerificationTest/ca.pem");
const resultsDir = path.resolve(__dirname, "../../Results");

if (!fs.existsSync(caPath)) throw new Error(`CA file not found: ${caPath}`);
if (!fs.existsSync(resultsDir)) throw new Error(`Results directory not found: ${resultsDir}`);

const ca = fs.readFileSync(caPath);

const scenarios = [
  {
    id: "M1_untrusted_certificate",
    host: "localhost",
    port: 55433,
    expected: /SELF_SIGNED_CERT|DEPTH_ZERO_SELF_SIGNED_CERT|UNABLE_TO_VERIFY_LEAF_SIGNATURE|CERT_UNTRUSTED|CERT_SIGNATURE_FAILURE|self[- ]signed certificate|unable to verify/i
  },
  {
    id: "M3_wrong_hostname",
    host: "127.0.0.2",
    port: 55432,
    expected: /ERR_TLS_CERT_ALTNAME_INVALID|Hostname\/IP does not match certificate|not in the cert's list|does not match.*certificate|certificate.*does not match/i
  }
];

function errorDetails(error) {
  const parts = [];
  const seen = new Set();
  let current = error;

  while (current && !seen.has(current)) {
    seen.add(current);
    parts.push({
      code: current.code || "",
      message: current.message || String(current)
    });
    current = current.cause;
  }

  return {
    code: parts.map(p => p.code).filter(Boolean).join(" | "),
    message: parts.map(p => p.message).join(" | ")
  };
}

function csv(value) {
  return '"' + String(value ?? "").replace(/"/g, '""') + '"';
}

async function main() {
  const rows = [];

  for (const scenario of scenarios) {
    console.log(`\nTesting ${scenario.id} at ${scenario.host}:${scenario.port}`);

    for (let attempt = 1; attempt <= 5; attempt++) {
      const client = new Client({
        host: scenario.host,
        port: scenario.port,
        database: "testdb",
        user: "tester",
        password,
        connectionTimeoutMillis: 10000,
        ssl: {
          ca,
          rejectUnauthorized: true
        }
      });

      const timestamp = new Date().toISOString();

      try {
        await client.connect();

        rows.push({
          scenario: scenario.id,
          attempt,
          host: scenario.host,
          port: scenario.port,
          outcome: "unexpected_success",
          tls_rejection_confirmed: false,
          error_code: "",
          error_message: "",
          timestamp
        });

        console.log(`  Attempt ${attempt}: UNEXPECTED SUCCESS`);
        await client.end();
      } catch (error) {
        const details = errorDetails(error);
        const combined = `${details.code} ${details.message}`;
        const tlsRejected = scenario.expected.test(combined);

        rows.push({
          scenario: scenario.id,
          attempt,
          host: scenario.host,
          port: scenario.port,
          outcome: tlsRejected ? "tls_rejected" : "non_tls_failure",
          tls_rejection_confirmed: tlsRejected,
          error_code: details.code,
          error_message: details.message,
          timestamp
        });

        console.log(`  Attempt ${attempt}: ${tlsRejected ? "TLS REJECTION CONFIRMED" : "NOT CONFIRMED AS TLS REJECTION"}`);
        console.log(`    Code: ${details.code || "(not provided)"}`);
        console.log(`    Error: ${details.message}`);
      }
    }
  }

  const stamp = new Date().toISOString().replace(/[-:]/g, "").replace(/\.\d{3}Z$/, "Z");
  const outputPath = path.join(resultsDir, `javascript_pg_negative_tls_${stamp}.csv`);

  const header = [
    "scenario", "attempt", "host", "port", "outcome",
    "tls_rejection_confirmed", "error_code", "error_message", "timestamp"
  ];

  const lines = [
    header.map(csv).join(","),
    ...rows.map(row => header.map(key => csv(row[key])).join(","))
  ];

  fs.writeFileSync(outputPath, lines.join("\n") + "\n", { flag: "wx" });

  console.log("\n=== SUMMARY ===");
  for (const scenario of scenarios) {
    const selected = rows.filter(row => row.scenario === scenario.id);
    const confirmed = selected.filter(row => row.tls_rejection_confirmed).length;
    console.log(`${scenario.id}: ${confirmed}/5 TLS-specific rejections`);
  }
  console.log(`CSV saved: ${outputPath}`);
}

main().catch(error => {
  console.error("Test script failed:", error);
  process.exitCode = 1;
});
