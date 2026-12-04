package research.t4b;

import java.io.BufferedWriter;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.ResultSet;
import java.sql.Statement;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.List;
import java.util.Properties;

public class TlsMatrixTest {

    private record TestCase(
        String database,
        String mode,
        String url,
        Properties properties
    ) {}

    private static final String CA_FILE =
        System.getenv().getOrDefault(
            "T4B_CA_FILE",
            "../../Certificates/ca.pem"
        );

    private static String csv(String value) {
        if (value == null) return "";
        return "\"" + value.replace("\"", "\"\"") + "\"";
    }

    private static String env(String name) {
        String value = System.getenv(name);
        if (value == null || value.isBlank()) {
            throw new IllegalStateException(
                "Required environment variable is missing: " + name
            );
        }
        return value;
    }

    private static Properties properties(String user, String password) {
        Properties p = new Properties();
        p.setProperty("user", user);
        p.setProperty("password", password);
        p.setProperty("connectTimeout", "10000");
        return p;
    }

    private static List<TestCase> cases() {
        List<TestCase> tests = new ArrayList<>();

        String pgUrl = "jdbc:postgresql://localhost:5432/testdb";
        String myUrl = "jdbc:mysql://localhost:3307/testdb";

        Properties pgDefault = properties("tester", env("POSTGRES_PASSWORD"));
        Properties myDefault = properties("tester", env("MYSQL_PASSWORD"));

        tests.add(new TestCase("PostgreSQL", "default", pgUrl, pgDefault));
        tests.add(new TestCase("MySQL", "default", myUrl, myDefault));

        Properties pgRequire = properties("tester", env("POSTGRES_PASSWORD"));
        pgRequire.setProperty("sslmode", "require");
        tests.add(new TestCase("PostgreSQL", "encrypted_only",
            pgUrl, pgRequire));

        Properties myRequire = properties("tester", env("MYSQL_PASSWORD"));
        myRequire.setProperty("sslMode", "REQUIRED");
        tests.add(new TestCase("MySQL", "encrypted_only",
            myUrl, myRequire));

        Properties pgVerify = properties("tester", env("POSTGRES_PASSWORD"));
        pgVerify.setProperty("sslmode", "verify-full");
        pgVerify.setProperty("sslrootcert", CA_FILE);
        tests.add(new TestCase("PostgreSQL", "verified_tls",
            pgUrl, pgVerify));

        Properties myVerify = properties("tester", env("MYSQL_PASSWORD"));
        myVerify.setProperty("sslMode", "VERIFY_IDENTITY");
        myVerify.setProperty("trustCertificateKeyStoreUrl",
            Path.of("t4b-ca-truststore.p12").toAbsolutePath().toUri().toString());
        myVerify.setProperty("trustCertificateKeyStoreType", "PKCS12");
        myVerify.setProperty("trustCertificateKeyStorePassword", "changeit");
        tests.add(new TestCase("MySQL", "verified_tls",
            myUrl, myVerify));

        return tests;
    }

    private static String get(ResultSet rs, String sql) throws Exception {
        try (Statement st = rs.getStatement();
             ResultSet result = st.executeQuery(sql)) {
            if (result.next()) return result.getString(1);
        }
        return "";
    }

    private static void run(TestCase test, BufferedWriter out)
            throws IOException {

        String success = "false";
        String tls = "";
        String protocol = "";
        String cipher = "";
        String error = "";

        try (Connection connection =
                 DriverManager.getConnection(test.url(), test.properties())) {

            success = "true";

            if (test.database().equals("PostgreSQL")) {
                try (Statement st = connection.createStatement();
                     ResultSet rs = st.executeQuery(
                         "SELECT ssl, version, cipher " +
                         "FROM pg_stat_ssl WHERE pid = pg_backend_pid()")) {
                    if (rs.next()) {
                        tls = Boolean.toString(rs.getBoolean("ssl"));
                        protocol = rs.getString("version");
                        cipher = rs.getString("cipher");
                    }
                }
            } else {
                try (Statement st = connection.createStatement();
                     ResultSet rs = st.executeQuery(
                         "SHOW SESSION STATUS LIKE 'Ssl_cipher'")) {
                    if (rs.next()) {
                        cipher = rs.getString(2);
                        tls = Boolean.toString(
                            cipher != null && !cipher.isBlank()
                        );
                    }
                }
                try (Statement st = connection.createStatement();
                     ResultSet rs = st.executeQuery(
                         "SHOW SESSION STATUS LIKE 'Ssl_version'")) {
                    if (rs.next()) protocol = rs.getString(2);
                }
            }

        } catch (Exception e) {
            error = e.getClass().getSimpleName() + ": " +
                String.valueOf(e.getMessage()).replace('\n', ' ')
                    .replace('\r', ' ');
        }

        String line = String.join(",",
            csv(LocalDateTime.now().toString()),
            csv(test.database()),
            csv(test.mode()),
            csv(success),
            csv(tls),
            csv(protocol),
            csv(cipher),
            csv(error)
        );

        out.write(line);
        out.newLine();
        out.flush();

        System.out.printf(
            "%s | %s | success=%s | TLS=%s | %s%n",
            test.database(), test.mode(), success,
            tls.isBlank() ? "unknown" : tls,
            error.isBlank() ? "no error" : error
        );
    }

    public static void main(String[] args) throws Exception {
        try {
            Path outputDirectory = Path.of("..", "..", "Results")
            .toAbsolutePath().normalize();
        Files.createDirectories(outputDirectory);

        String timestamp = LocalDateTime.now().format(
            DateTimeFormatter.ofPattern("yyyyMMdd_HHmmss")
        );

        Path output = outputDirectory.resolve(
            "java_tls_matrix_" + timestamp + ".csv"
        );

        try (BufferedWriter writer = Files.newBufferedWriter(
                output,
                java.nio.charset.StandardCharsets.UTF_8,
                java.nio.file.StandardOpenOption.CREATE_NEW,
                java.nio.file.StandardOpenOption.WRITE)) {

            writer.write(
                "timestamp,database,mode,success,tls,protocol,cipher,error"
            );
            writer.newLine();

            for (TestCase test : cases()) {
                run(test, writer);
            }
        }

        System.out.println("Results saved to: " + output);
        } finally {
            com.mysql.cj.jdbc.AbandonedConnectionCleanupThread.checkedShutdown();
        }
    }
}
