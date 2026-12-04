package main

import (
	"context"
	"crypto/tls"
	"crypto/x509"
	"database/sql"
	"encoding/csv"
	"fmt"
	"net/url"
	"os"
	"path/filepath"
	"strings"
	"time"

	mysql "github.com/go-sql-driver/mysql"
	_ "github.com/jackc/pgx/v5/stdlib"
	_ "github.com/lib/pq"
)

type testCase struct {
	driver string
	dbType string
	mode   string
}

type result struct {
	timestamp string
	driver    string
	dbType    string
	mode      string
	success   bool
	tls       bool
	protocol  string
	cipher    string
	err       string
}

func postgresURL(password, mode, caPath string) string {
	u := url.URL{
		Scheme: "postgres",
		User:   url.UserPassword("tester", password),
		Host:   "localhost:5432",
		Path:   "testdb",
	}

	q := url.Values{}
	if mode == "encrypted_only" {
		q.Set("sslmode", "require")
	}
	if mode == "verified_tls" {
		q.Set("sslmode", "verify-full")
		q.Set("sslrootcert", caPath)
	}
	u.RawQuery = q.Encode()
	return u.String()
}

func mysqlDSN(password, mode string) string {
	cfg := mysql.NewConfig()
	cfg.User = "tester"
	cfg.Passwd = password
	cfg.Net = "tcp"
	cfg.Addr = "localhost:3307"
	cfg.DBName = "testdb"
	cfg.Timeout = 15 * time.Second
	cfg.ReadTimeout = 15 * time.Second
	cfg.WriteTimeout = 15 * time.Second

	if mode == "encrypted_only" {
		cfg.TLSConfig = "skip-verify"
	}
	if mode == "verified_tls" {
		cfg.TLSConfig = "t4b-verified"
	}

	return cfg.FormatDSN()
}

func runTest(tc testCase, pgPassword, myPassword, caPath string) result {
	r := result{
		timestamp: time.Now().UTC().Format(time.RFC3339Nano),
		driver:    tc.driver,
		dbType:    tc.dbType,
		mode:      tc.mode,
	}

	var driverName, dsn string

	if tc.dbType == "postgresql" {
		dsn = postgresURL(pgPassword, tc.mode, caPath)
		if tc.driver == "pgx" {
			driverName = "pgx"
		} else {
			driverName = "postgres"
		}
	} else {
		driverName = "mysql"
		dsn = mysqlDSN(myPassword, tc.mode)
	}

	db, err := sql.Open(driverName, dsn)
	if err != nil {
		r.err = redact(err.Error(), pgPassword, myPassword)
		return r
	}
	defer db.Close()

	ctx, cancel := context.WithTimeout(context.Background(), 20*time.Second)
	defer cancel()

	if err := db.PingContext(ctx); err != nil {
		r.err = redact(err.Error(), pgPassword, myPassword)
		return r
	}

	r.success = true

	if tc.dbType == "postgresql" {
		err = db.QueryRowContext(ctx,
			`SELECT ssl, COALESCE(version, ''), COALESCE(cipher, '')
             FROM pg_stat_ssl WHERE pid = pg_backend_pid()`,
		).Scan(&r.tls, &r.protocol, &r.cipher)
	} else {
		rows, queryErr := db.QueryContext(ctx,
			"SHOW SESSION STATUS WHERE Variable_name IN ('Ssl_version','Ssl_cipher')")
		err = queryErr
		if err == nil {
			defer rows.Close()
			for rows.Next() {
				var name, value string
				if scanErr := rows.Scan(&name, &value); scanErr != nil {
					err = scanErr
					break
				}
				switch name {
				case "Ssl_version":
					r.protocol = value
				case "Ssl_cipher":
					r.cipher = value
				}
			}
			if err == nil {
				err = rows.Err()
			}
		}
		r.tls = r.protocol != "" && r.cipher != ""
	}

	if err != nil {
		r.success = false
		r.err = redact(err.Error(), pgPassword, myPassword)
	}

	return r
}

func redact(message, pgPassword, myPassword string) string {
	if pgPassword != "" {
		message = strings.ReplaceAll(message, pgPassword, "[REDACTED]")
	}
	if myPassword != "" {
		message = strings.ReplaceAll(message, myPassword, "[REDACTED]")
	}
	return message
}

func main() {
	pgPassword := os.Getenv("POSTGRES_PASSWORD")
	myPassword := os.Getenv("MYSQL_PASSWORD")

	if pgPassword == "" || myPassword == "" {
		fmt.Println("Required database password environment variable is missing.")
		os.Exit(1)
	}

	caPath, err := filepath.Abs(filepath.Join("..", "..", "Certificates", "ca.pem"))
	if err != nil {
		panic(err)
	}
	if _, err := os.Stat(caPath); err != nil {
		panic("Project CA certificate not found: " + caPath)
	}

	roots, err := x509.SystemCertPool()
	if err != nil || roots == nil {
		roots = x509.NewCertPool()
	}
	caPEM, err := os.ReadFile(caPath)
	if err != nil {
		panic(err)
	}
	if ok := roots.AppendCertsFromPEM(caPEM); !ok {
		panic("Could not load project CA certificate")
	}

	err = mysql.RegisterTLSConfig("t4b-verified", &tls.Config{
		RootCAs:    roots,
		ServerName: "localhost",
		MinVersion: tls.VersionTLS12,
	})
	if err != nil {
		panic(err)
	}

	cases := []testCase{}
	for _, driver := range []string{"pgx", "lib/pq"} {
		for _, mode := range []string{"default", "encrypted_only", "verified_tls"} {
			cases = append(cases, testCase{driver, "postgresql", mode})
		}
	}
	for _, mode := range []string{"default", "encrypted_only", "verified_tls"} {
		cases = append(cases, testCase{"go-sql-driver/mysql", "mysql", mode})
	}

	results := make([]result, 0, len(cases))
	for _, tc := range cases {
		r := runTest(tc, pgPassword, myPassword, caPath)
		results = append(results, r)

		if r.success {
			fmt.Printf("%s / %s: connected; TLS=%t; protocol=%s\n",
				r.driver, r.mode, r.tls, r.protocol)
		} else {
			fmt.Printf("%s / %s: FAILED: %s\n",
				r.driver, r.mode, r.err)
		}
	}

	outputDir := filepath.Join("..", "..", "Results")
	if err := os.MkdirAll(outputDir, 0755); err != nil {
		panic(err)
	}

	filename := "go_tls_matrix_" +
		time.Now().UTC().Format("20060102T150405.000000000Z") + ".csv"
	outputPath := filepath.Join(outputDir, filename)

	file, err := os.OpenFile(outputPath, os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0600)
	if err != nil {
		panic(err)
	}

	writer := csv.NewWriter(file)
	if err := writer.Write([]string{
		"timestamp", "driver", "database", "mode",
		"success", "tls", "protocol", "cipher", "error",
	}); err != nil {
		file.Close()
		panic(err)
	}

	for _, r := range results {
		record := []string{
			r.timestamp, r.driver, r.dbType, r.mode,
			fmt.Sprint(r.success), fmt.Sprint(r.tls),
			r.protocol, r.cipher, r.err,
		}
		if err := writer.Write(record); err != nil {
			file.Close()
			panic(err)
		}
	}

	writer.Flush()
	if err := writer.Error(); err != nil {
		file.Close()
		panic(err)
	}
	if err := file.Close(); err != nil {
		panic(err)
	}

	fmt.Printf("\nCompleted %d connection attempts.\n", len(results))
	fmt.Println("Results saved to:", outputPath)
}
