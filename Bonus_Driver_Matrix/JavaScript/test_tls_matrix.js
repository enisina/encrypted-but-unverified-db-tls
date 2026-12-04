const fs = require("fs");
const path = require("path");
const { Client } = require("pg");
const mysql = require("mysql2/promise");

const ca = fs.readFileSync(
  path.resolve(__dirname, "../../Certificates/ca.pem"),
  "utf8"
);

const timestamp = new Date().toISOString();
const stamp = timestamp.replace(/[-:]/g, "").replace(/\.\d{3}Z$/, "Z");
const resultsDir = path.resolve(__dirname, "../../Results");

const output = path.join(
  resultsDir,
  `javascript_tls_matrix_${stamp}.csv`
);

function csv(value) {
  const text = String(value ?? "");
  return '"' + text.replace(/"/g, '""') + '"';
}

const rows = [[
  "timestamp", "driver", "version", "mode",
  "success", "tls", "protocol", "cipher", "error"
].join(",")];

async function testPostgres(mode) {
  const config = {
    host: "localhost",
    port: 5432,
    database: "testdb",
    user: "tester",
    password: process.env.POSTGRES_PASSWORD
  };

  if (mode === "encrypted_only") {
    config.ssl = { rejectUnauthorized: false };
  } else if (mode === "verified_tls") {
    config.ssl = { ca, rejectUnauthorized: true };
  }

  const client = new Client(config);

  try {
    await client.connect();
    const result = await client.query(`
      SELECT ssl, version, cipher
      FROM pg_stat_ssl
      WHERE pid = pg_backend_pid()
    `);

    const row = result.rows[0] || {};
    rows.push([
      timestamp, "pg", "8.23.1", mode,
      true, row.ssl === true, row.version || "",
      row.cipher || "", ""
    ].map(csv).join(","));

    console.log(`PostgreSQL ${mode}: connected; TLS=${row.ssl}`);
  } catch (error) {
    rows.push([
      timestamp, "pg", "8.23.1", mode,
      false, "", "", "",
      error.message
    ].map(csv).join(","));

    console.log(`PostgreSQL ${mode}: FAILED - ${error.message}`);
  } finally {
    await client.end().catch(() => {});
  }
}

async function testMysql(mode) {
  const config = {
    host: "localhost",
    port: 3307,
    database: "testdb",
    user: "tester",
    password: process.env.MYSQL_PASSWORD
  };

  if (mode === "encrypted_only") {
    config.ssl = { rejectUnauthorized: false };
  } else if (mode === "verified_tls") {
    config.ssl = { ca, rejectUnauthorized: true };
  }

  let connection;

  try {
    connection = await mysql.createConnection(config);

    const [result] = await connection.query(`
      SHOW SESSION STATUS
      WHERE Variable_name IN ('Ssl_version', 'Ssl_cipher')
    `);

    const status = Object.fromEntries(
      result.map(item => [item.Variable_name, item.Value])
    );

    const protocol = status.Ssl_version || "";
    const cipher = status.Ssl_cipher || "";
    const tls = Boolean(cipher);

    rows.push([
      timestamp, "mysql2", "3.24.6", mode,
      true, tls, protocol, cipher, ""
    ].map(csv).join(","));

    console.log(`MySQL ${mode}: connected; TLS=${tls}`);
  } catch (error) {
    rows.push([
      timestamp, "mysql2", "3.24.6", mode,
      false, "", "", "",
      error.message
    ].map(csv).join(","));

    console.log(`MySQL ${mode}: FAILED - ${error.message}`);
  } finally {
    if (connection) await connection.end().catch(() => {});
  }
}

async function main() {
  if (!process.env.POSTGRES_PASSWORD || !process.env.MYSQL_PASSWORD) {
    throw new Error("Database password environment variables are missing.");
  }

  for (const mode of ["default", "encrypted_only", "verified_tls"]) {
    await testPostgres(mode);
    await testMysql(mode);
  }

  fs.writeFileSync(output, rows.join("\n") + "\n", {
    encoding: "utf8",
    flag: "wx"
  });

  console.log(`\nResults saved to: ${output}`);
}

main().catch(error => {
  console.error("Test runner error:", error.message);
  process.exitCode = 1;
});
