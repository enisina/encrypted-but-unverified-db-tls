package main

import (
	"context"
	"crypto/tls"
	"crypto/x509"
	"database/sql"
	"encoding/csv"
	"fmt"
	"os"
	"path/filepath"
	"strings"
	"time"

	mysql "github.com/go-sql-driver/mysql"
	"github.com/jackc/pgx/v5"
	"github.com/jackc/pgx/v5/stdlib"
	_ "github.com/lib/pq"
)

type testCase struct {
	driver string
	mode   string
	port   string
	server string
}

func isTLSRejection(err error) bool {
	if err == nil {
		return false
	}
	msg := strings.ToLower(err.Error())
	markers := []string{
		"certificate",
		"x509",
		"tls:",
		"tls ",
		"unknown authority",
		"hostname",
		"not valid for",
		"doesn't contain",
		"does not contain",
		"self-signed",
		"handshake failure",
		"bad certificate",
		"certificate verify failed",
		"certificate is not trusted",
	}
	for _, marker := range markers {
		if strings.Contains(msg, marker) {
			return true
		}
	}
	return false
}

func makeTLSConfig(roots *x509.CertPool, serverName string) *tls.Config {
	return &tls.Config{
		RootCAs:    roots,
		ServerName: serverName,
		MinVersion: tls.VersionTLS12,
	}
}

func runAttempt(tc testCase, pgPassword, myPassword, caPath string, roots *x509.CertPool) (string, bool, string) {
	ctx, cancel := context.WithTimeout(context.Background(), 15*time.Second)
	defer cancel()

	var db *sql.DB
	var err error

	switch tc.driver {
	case "pgx":
		dsn := fmt.Sprintf(
			"postgres://tester:%s@127.0.0.1:%s/testdb?sslmode=verify-full&sslrootcert=%s",
			urlEscape(pgPassword), tc.port, urlEscape(caPath),
		)
		cfg, parseErr := pgx.ParseConfig(dsn)
		if parseErr != nil {
			return "connection_error", false, parseErr.Error()
		}
		cfg.TLSConfig = makeTLSConfig(roots, tc.server)
		db = stdlib.OpenDB(*cfg)

	case "lib/pq":
		host := "localhost"
		if tc.mode == "M3" {
			host = "mismatch.invalid"
		}
		dsn := fmt.Sprintf(
			"host=%s hostaddr=127.0.0.1 port=%s user=tester password='%s' dbname=testdb sslmode=verify-full sslrootcert='%s' connect_timeout=10",
			host, tc.port, pqEscape(pgPassword), pqEscape(strings.ReplaceAll(caPath, "\\", "/")),
		)
		db, err = sql.Open("postgres", dsn)
		if err != nil {
			return "connection_error", false, err.Error()
		}

	case "go-sql-driver/mysql":
		cfg := mysql.NewConfig()
		cfg.User = "tester"
		cfg.Passwd = myPassword
		cfg.Net = "tcp"
		cfg.Addr = "127.0.0.1:" + tc.port
		cfg.DBName = "testdb"
		cfg.Timeout = 10 * time.Second
		cfg.ReadTimeout = 10 * time.Second
		cfg.WriteTimeout = 10 * time.Second
		cfg.TLS = makeTLSConfig(roots, tc.server)
		connector, connectorErr := mysql.NewConnector(cfg)
		if connectorErr != nil {
			return "connection_error", false, connectorErr.Error()
		}
		db = sql.OpenDB(connector)
	}

	if db == nil {
		return "connection_error", false, "database handle was not created"
	}
	defer db.Close()

	err = db.PingContext(ctx)
	if err != nil {
		if isTLSRejection(err) {
			return "tls_rejected", true, err.Error()
		}
		return "connection_error", false, err.Error()
	}
	return "connected", false, ""
}

func urlEscape(s string) string {
	r := strings.NewReplacer(
		"%", "%25", " ", "%20", "@", "%40",
		":", "%3A", "/", "%2F", "#", "%23",
		"?", "%3F", "&", "%26", "=", "%3D",
	)
	return r.Replace(s)
}

func pqEscape(s string) string {
	return strings.ReplaceAll(s, "'", "''")
}

func main() {
	pgPassword := os.Getenv("POSTGRES_PASSWORD")
	myPassword := os.Getenv("MYSQL_PASSWORD")
	if pgPassword == "" || myPassword == "" {
		fmt.Println("Required database password environment variable is missing.")
		os.Exit(1)
	}

	caPath, err := filepath.Abs(filepath.Join(
		"..", "..", "Certificates", "VerificationTest", "ca.pem",
	))
	if err != nil {
		panic(err)
	}
	caPEM, err := os.ReadFile(caPath)
	if err != nil {
		panic("Could not read VerificationTest CA: " + err.Error())
	}
	roots := x509.NewCertPool()
	if !roots.AppendCertsFromPEM(caPEM) {
		panic("Could not load VerificationTest CA certificate")
	}

	cases := []testCase{
		{"pgx", "M1", "55433", "localhost"},
		{"pgx", "M3", "55432", "mismatch.invalid"},
		{"lib/pq", "M1", "55433", "localhost"},
		{"lib/pq", "M3", "55432", "mismatch.invalid"},
		{"go-sql-driver/mysql", "M1", "33310", "localhost"},
		{"go-sql-driver/mysql", "M3", "33307", "mismatch.invalid"},
	}

	resultsDir := filepath.Join("..", "..", "Results")
	if err := os.MkdirAll(resultsDir, 0755); err != nil {
		panic(err)
	}
	filename := filepath.Join(
		resultsDir,
		"go_negative_tls_"+time.Now().UTC().Format("20060102T150405Z")+".csv",
	)
	file, err := os.OpenFile(filename, os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0600)
	if err != nil {
		panic("Could not create a new results file: " + err.Error())
	}
	defer file.Close()

	writer := csv.NewWriter(file)
	defer writer.Flush()

	header := []string{
		"timestamp_utc", "driver", "database", "mode",
		"attempt", "outcome", "tls_rejection_confirmed", "error",
	}
	if err := writer.Write(header); err != nil {
		panic(err)
	}

	fmt.Println("Starting Go negative TLS tests (6 combinations, 5 attempts each).")
	fmt.Println("Passwords will not be written to the results file.")

	for _, tc := range cases {
		for attempt := 1; attempt <= 5; attempt++ {
			outcome, confirmed, message := runAttempt(
				tc, pgPassword, myPassword, caPath, roots,
			)
			message = strings.ReplaceAll(message, pgPassword, "[REDACTED]")
			message = strings.ReplaceAll(message, myPassword, "[REDACTED]")

			row := []string{
				time.Now().UTC().Format(time.RFC3339Nano),
				tc.driver,
				"postgresql",
				tc.mode,
				fmt.Sprint(attempt),
				outcome,
				fmt.Sprint(confirmed),
				message,
			}
			if strings.Contains(tc.driver, "mysql") {
				row[2] = "mysql"
			}
			if err := writer.Write(row); err != nil {
				panic(err)
			}
			writer.Flush()
			if err := writer.Error(); err != nil {
				panic(err)
			}

			fmt.Printf(
				"%-22s %-2s attempt %d: %-16s TLS-confirmed=%v\n",
				tc.driver, tc.mode, attempt, outcome, confirmed,
			)
		}
	}

	writer.Flush()
	if err := writer.Error(); err != nil {
		panic(err)
	}
	fmt.Println("\nResults saved to:", filename)
}
