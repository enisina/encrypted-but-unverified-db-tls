package research.t4b;

import java.io.BufferedWriter;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.List;
import java.util.Properties;

public class PostgresNegativeTlsTest {

    private record TestCase(
        String mode,
        String url,
        String caFile
    ) {}

    private static String csv(String value) {
        if (value == null) return "";
        return "\"" + value.replace("\"", "\"\"")
            .replace("\n", " ").replace("\r", " ") + "\"";
    }

    private static String requiredEnv(String name) {
        String value = System.getenv(name);
        if (value == null || value.isBlank()) {
            throw new IllegalStateException(
                "Required environment variable is missing: " + name
            );
        }
        return value;
    }

    private static List<TestCase> cases() {
        Path certificates = Path.of("..", "..", "Certificates")
            .toAbsolutePath().normalize();

        List<TestCase> tests = new ArrayList<>();

        tests.add(new TestCase(
            "M1_untrusted_certificate",
            "jdbc:postgresql://localhost:55433/testdb",
            certificates.resolve("ca.pem").toString()
        ));

        tests.add(new TestCase(
            "M3_wrong_hostname",
            "jdbc:postgresql://127.0.0.2:55432/testdb",
            certificates.resolve("VerificationTest")
                .resolve("ca.pem").toString()
        ));

        return tests;
    }

    private static void run(
        TestCase test,
        int trial,
        BufferedWriter writer
    ) throws Exception {

        Properties properties = new Properties();
        properties.setProperty("user", "tester");
        properties.setProperty("password",
            requiredEnv("POSTGRES_PASSWORD"));
        properties.setProperty("connectTimeout", "10");
        properties.setProperty("sslmode", "verify-full");
        properties.setProperty("sslrootcert", test.caFile());

        boolean accepted = false;
        String error = "";

        try (var connection = java.sql.DriverManager.getConnection(
                test.url(), properties)) {
            accepted = true;
        } catch (Exception e) {
            error = e.getClass().getSimpleName() + ": "
                + String.valueOf(e.getMessage());
        }

        boolean expectedRejection = !accepted;

        String line = String.join(",",
            csv(LocalDateTime.now().toString()),
            csv(test.mode()),
            Integer.toString(trial),
            Boolean.toString(accepted),
            Boolean.toString(expectedRejection),
            csv(error)
        );

        writer.write(line);
        writer.newLine();
        writer.flush();

        System.out.printf(
            "%s | trial=%d | connection_accepted=%s | expected_rejection=%s | %s%n",
            test.mode(), trial, accepted, expectedRejection,
            error.isBlank() ? "no error" : error
        );
    }

    public static void main(String[] args) throws Exception {
        Path outputDirectory = Path.of("..", "..", "Results")
            .toAbsolutePath().normalize();
        Files.createDirectories(outputDirectory);

        String timestamp = LocalDateTime.now().format(
            DateTimeFormatter.ofPattern("yyyyMMdd_HHmmss")
        );

        Path output = outputDirectory.resolve(
            "java_postgres_negative_tls_" + timestamp + ".csv"
        );

        try (BufferedWriter writer = Files.newBufferedWriter(
                output,
                StandardCharsets.UTF_8,
                StandardOpenOption.CREATE_NEW,
                StandardOpenOption.WRITE)) {

            writer.write(
                "timestamp,mode,trial,connection_accepted," +
                "expected_rejection,error"
            );
            writer.newLine();

            for (TestCase test : cases()) {
                for (int trial = 1; trial <= 5; trial++) {
                    run(test, trial, writer);
                }
            }
        }

        System.out.println("Results saved to: " + output);
        com.mysql.cj.jdbc.AbandonedConnectionCleanupThread.checkedShutdown();
    }
}
