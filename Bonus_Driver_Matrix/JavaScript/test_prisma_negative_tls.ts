import { PrismaPg } from "@prisma/adapter-pg";
import { PrismaClient } from "./generated/prisma/client.ts";
import fs from "node:fs";
import path from "node:path";

const password = process.env.POSTGRES_PASSWORD;
const databaseUrl = process.env.DATABASE_URL;

if (!password) throw new Error("POSTGRES_PASSWORD is not set.");
if (!databaseUrl) throw new Error("DATABASE_URL is not set.");

const caPath = path.resolve(process.cwd(), "../../Certificates/VerificationTest/ca.pem");
const resultsDir = path.resolve(process.cwd(), "../../Results");

if (!fs.existsSync(caPath)) throw new Error(`CA file not found: ${caPath}`);
if (!fs.existsSync(resultsDir)) throw new Error(`Results directory not found: ${resultsDir}`);

const ca = fs.readFileSync(caPath, "utf8");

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

function errorDetails(error: unknown) {
  const parts: string[] = [];
  const seen = new Set<unknown>();
  let current: any = error;

  while (current && !seen.has(current)) {
    seen.add(current);
    parts.push(
      [
        current.code ? `code=${current.code}` : "",
        current.message || String(current)
      ].filter(Boolean).join(": ")
    );
    current = current.cause;
  }

  return parts.join(" | ");
}

function csv(value: unknown): string {
  const text = value === null || value === undefined ? "" : String(value);
  return `"${text.replace(/"/g, '""')}"`;
}

async function main() {
  const rows: Array<Record<string, unknown>> = [];

  for (const scenario of scenarios) {
    console.log(`\nTesting ${scenario.id} through Prisma at ${scenario.host}:${scenario.port}`);

    for (let attempt = 1; attempt <= 5; attempt++) {
      let prisma: PrismaClient | undefined;
      const timestamp = new Date().toISOString();

      try {
        const url = new URL(databaseUrl);
        url.hostname = scenario.host;
        url.port = String(scenario.port);
        url.username = "tester";
        url.password = password;
        url.pathname = "/testdb";

        for (const key of ["sslmode", "sslcert", "sslkey", "sslrootcert", "sslpassword"]) {
          url.searchParams.delete(key);
        }

        const adapter = new PrismaPg({
          connectionString: url.toString(),
          ssl: {
            ca,
            rejectUnauthorized: true
          }
        });

        prisma = new PrismaClient({ adapter });

        await prisma.$queryRaw`SELECT 1`;

        rows.push({
          scenario: scenario.id,
          attempt,
          host: scenario.host,
          port: scenario.port,
          outcome: "unexpected_success",
          tls_rejection_confirmed: false,
          error_message: "",
          timestamp
        });

        console.log(`  Attempt ${attempt}: UNEXPECTED SUCCESS`);
      } catch (error) {
        const details = errorDetails(error);
        const tlsRejected = scenario.expected.test(details);

        rows.push({
          scenario: scenario.id,
          attempt,
          host: scenario.host,
          port: scenario.port,
          outcome: tlsRejected ? "tls_rejected" : "non_tls_failure",
          tls_rejection_confirmed: tlsRejected,
          error_message: details,
          timestamp
        });

        console.log(`  Attempt ${attempt}: ${tlsRejected ? "TLS REJECTION CONFIRMED" : "NOT CONFIRMED AS TLS REJECTION"}`);
        console.log(`    ${details}`);
      } finally {
        if (prisma) {
          try {
            await prisma.$disconnect();
          } catch (disconnectError) {
            console.log(`    Disconnect warning: ${String(disconnectError)}`);
          }
        }
      }
    }
  }

  const stamp = new Date().toISOString().replace(/[-:]/g, "").replace(/\.\d{3}Z$/, "Z");
  const outputPath = path.join(resultsDir, `prisma_postgres_negative_tls_${stamp}.csv`);

  const header = [
    "scenario",
    "attempt",
    "host",
    "port",
    "outcome",
    "tls_rejection_confirmed",
    "error_message",
    "timestamp"
  ];

  const lines = [
    header.map(csv).join(","),
    ...rows.map(row => header.map(key => csv(row[key])).join(","))
  ];

  fs.writeFileSync(outputPath, lines.join("\n") + "\n", { encoding: "utf8", flag: "wx" });

  console.log("\n=== SUMMARY ===");
  for (const scenario of scenarios) {
    const selected = rows.filter(row => row.scenario === scenario.id);
    const confirmed = selected.filter(row => row.tls_rejection_confirmed).length;
    console.log(`${scenario.id}: ${confirmed}/5 TLS-specific rejections`);
  }

  console.log(`CSV saved: ${outputPath}`);
}

main().catch(error => {
  console.error("Prisma negative TLS test failed:", error);
  process.exitCode = 1;
});
