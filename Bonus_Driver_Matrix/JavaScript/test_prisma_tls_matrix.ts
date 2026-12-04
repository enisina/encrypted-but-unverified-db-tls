import { PrismaPg } from "@prisma/adapter-pg";
import { PrismaClient } from "./generated/prisma/client.ts";
import fs from "node:fs";
import path from "node:path";

async function main() {
const databaseUrl = process.env.DATABASE_URL;

if (!databaseUrl) {
  throw new Error("DATABASE_URL is not set. No connection attempted.");
}

const caPath = path.resolve(process.cwd(), "../../Certificates/ca.pem");
if (!fs.existsSync(caPath)) {
  throw new Error(`CA certificate not found: ${caPath}`);
}

const ca = fs.readFileSync(caPath, "utf8");

const modes = [
  { name: "default" },
  { name: "encrypted_only", ssl: { rejectUnauthorized: false } },
  { name: "verified_tls", ssl: { ca, rejectUnauthorized: true } },
];

function csv(value: unknown): string {
  const text = value === null || value === undefined ? "" : String(value);
  return `"${text.replace(/"/g, '""')}"`;
}

const results: string[][] = [];

for (const mode of modes) {
  let prisma: PrismaClient | undefined;

  try {
    const poolConfig = {
      connectionString: databaseUrl,
      ...(mode.ssl ? { ssl: mode.ssl } : {}),
    };

    const adapter = new PrismaPg(poolConfig);
    prisma = new PrismaClient({ adapter });

    const rows = await prisma.$queryRaw<
      Array<{ ssl: boolean; version: string | null; cipher: string | null }>
    >`
      SELECT ssl, version, cipher
      FROM pg_stat_ssl
      WHERE pid = pg_backend_pid()
    `;

    const session = rows[0];

    if (!session) {
      throw new Error("PostgreSQL returned no TLS session metadata.");
    }

    results.push([
      new Date().toISOString(),
      "PostgreSQL",
      "Prisma 7.10.1",
      "PrismaPg / node-postgres",
      mode.name,
      "true",
      String(session.ssl),
      session.version ?? "",
      session.cipher ?? "",
      "",
    ]);

    console.log(
      `${mode.name}: connected; TLS=${session.ssl}; protocol=${session.version ?? "none"}`
    );
  } catch (error) {
    const message = error instanceof Error ? error.message : String(error);

    results.push([
      new Date().toISOString(),
      "PostgreSQL",
      "Prisma 7.10.1",
      "PrismaPg / node-postgres",
      mode.name,
      "false",
      "",
      "",
      "",
      message,
    ]);

    console.log(`${mode.name}: connection failed — ${message}`);
  } finally {
    if (prisma) {
      await prisma.$disconnect();
    }
  }
}

const resultsDirectory = path.resolve(process.cwd(), "../../Results");
fs.mkdirSync(resultsDirectory, { recursive: true });

const timestamp = new Date().toISOString().replace(/[-:.]/g, "");
const outputPath = path.join(
  resultsDirectory,
  `prisma_postgres_tls_matrix_${timestamp}.csv`
);

const header = [
  "timestamp",
  "database",
  "orm",
  "adapter",
  "mode",
  "success",
  "tls",
  "protocol",
  "cipher",
  "error",
];

const content = [
  header.map(csv).join(","),
  ...results.map((row) => row.map(csv).join(",")),
].join("\n") + "\n";

fs.writeFileSync(outputPath, content, { encoding: "utf8", flag: "wx" });

console.log(`Results saved to: ${outputPath}`);
console.log(`Completed ${results.length} read-only connection attempts.`);

}

main().catch((error) => {
  console.error("Prisma TLS test stopped:", error);
  process.exitCode = 1;
});