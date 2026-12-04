package research.t4b;

import java.io.BufferedWriter;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.sql.Connection;
import java.sql.DriverManager;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.Properties;

public class MysqlNegativeTlsTest {

    private record TestCase(String mode, String host, String truststore) {}

    private static String csv(String value) {
        if (value == null) value = "";
        return "\"" + value.replace("\"", "\"\"") + "\"";
    }

    private static Properties properties(String truststore) {
        Properties p = new Properties();
        p.setProperty("user", "tester");
        p.setProperty("password", System.getenv("MYSQL_PASSWORD"));
        p.setProperty("connectTimeout", "10000");
        p.setProperty("sslMode", "VERIFY_IDENTITY");
        p.setProperty("trustCertificateKeyStoreUrl",
            Path.of(truststore).toAbsolutePath().toUri().toString());
        p.setProperty("trustCertificateKeyStoreType", "PKCS12");
        p.setProperty("trustCertificateKeyStorePassword", "changeit");
        return p;
    }

    private static void run(TestCase test, int trial, BufferedWriter out)
            throws Exception {

        String success = "false";
        String error = "";

        String url = "jdbc:mysql://" + test.host() + ":3307/testdb";

        try (Connection connection =
                 DriverManager.getConnection(url, properties(test.truststore()))) {
            success = "true";
        } catch (Exception e) {
            StringBuilder details = new StringBuilder();
            Throwable current = e;
            int depth = 0;

            while (current != null && depth < 10) {
                if (depth > 0) details.append(" | caused by: ");
                details.append(current.getClass().getName())
                    .append(": ")
                    .append(String.valueOf(current.getMessage())
                        .replace('\n', ' ')
                        .replace('\r', ' '));
                current = current.getCause();
                depth++;
            }

            error = details.toString();
        }

        String line = String.join(",",
            csv(LocalDateTime.now().toString()),
            csv("MySQL Connector/J 26.10.0"),
            csv(test.mode()),
            csv(Integer.toString(trial)),
            csv(test.host()),
            csv(success),
            csv(error)
        );

        out.write(line);
        out.newLine();
        out.flush();

        System.out.printf(
            "%s | trial=%d | host=%s | success=%s | %s%n",
            test.mode(), trial, test.host(), success,
            error.isBlank() ? "no error" : error
        );
    }

    public static void main(String[] args) throws Exception {
        try {
            if (System.getenv("MYSQL_PASSWORD") == null ||
                System.getenv("MYSQL_PASSWORD").isBlank()) {
                throw new IllegalStateException("MYSQL_PASSWORD is not set.");
            }

            TestCase[] tests = {
                new TestCase(
                    "M1_untrusted_certificate",
                    "localhost",
                    "t4b-verification-test-ca.p12"
                ),
                new TestCase(
                    "M3_wrong_hostname",
                    "127.0.0.2",
                    "t4b-ca-truststore.p12"
                )
            };

            Path outputDirectory = Path.of("..", "..", "Results")
                .toAbsolutePath().normalize();
            Files.createDirectories(outputDirectory);

            String timestamp = LocalDateTime.now().format(
                DateTimeFormatter.ofPattern("yyyyMMdd_HHmmss")
            );

            Path output = outputDirectory.resolve(
                "mysql_connector_j_negative_tls_" + timestamp + ".csv"
            );

            try (BufferedWriter writer = Files.newBufferedWriter(
                    output,
                    StandardCharsets.UTF_8,
                    StandardOpenOption.CREATE_NEW,
                    StandardOpenOption.WRITE)) {

                writer.write(
                    "timestamp,database,mode,trial,host,success,error"
                );
                writer.newLine();

                for (TestCase test : tests) {
                    for (int trial = 1; trial <= 5; trial++) {
                        run(test, trial, writer);
                    }
                }
            }

            System.out.println("Results saved to: " + output);
        } finally {
            com.mysql.cj.jdbc.AbandonedConnectionCleanupThread.checkedShutdown();
        }
    }
}