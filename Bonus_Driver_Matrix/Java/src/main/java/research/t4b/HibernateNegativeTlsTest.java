package research.t4b;

import org.hibernate.Session;
import org.hibernate.SessionFactory;
import org.hibernate.boot.MetadataSources;
import org.hibernate.boot.registry.StandardServiceRegistry;
import org.hibernate.boot.registry.StandardServiceRegistryBuilder;

import java.io.BufferedWriter;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.List;
import java.util.LinkedHashMap;
import java.util.Map;

public class HibernateNegativeTlsTest {

    private static final int TRIALS = 5;

    private record TestCase(String mode, String url) {}

    private static String requiredEnv(String name) {
        String value = System.getenv(name);
        if (value == null || value.isBlank()) {
            throw new IllegalStateException(
                "Required environment variable is missing: " + name
            );
        }
        return value;
    }

    private static String csv(String value) {
        if (value == null) return "";
        return "\"" + value.replace("\"", "\"\"")
            .replace("\r", " ").replace("\n", " ") + "\"";
    }

    private static List<TestCase> cases() {
        Path certificates = Path.of("..", "..", "Certificates")
            .toAbsolutePath().normalize();

        String mainCa = certificates.resolve("ca.pem")
            .toString().replace("\\", "/");

        String verificationCa = certificates.resolve("VerificationTest")
            .resolve("ca.pem").toString().replace("\\", "/");

        return List.of(
            new TestCase(
                "M1_untrusted_certificate",
                "jdbc:postgresql://localhost:55433/testdb" +
                    "?sslmode=verify-full&sslrootcert=" + mainCa
            ),
            new TestCase(
                "M3_wrong_hostname",
                "jdbc:postgresql://127.0.0.2:55432/testdb" +
                    "?sslmode=verify-full&sslrootcert=" + verificationCa
            )
        );
    }

    private static Map<String, Object> settings(TestCase test) {
        Map<String, Object> p = new LinkedHashMap<>();

        p.put("hibernate.connection.driver_class",
            "org.postgresql.Driver");
        p.put("hibernate.connection.url", test.url());
        p.put("hibernate.connection.username", "tester");
        p.put("hibernate.connection.password",
            requiredEnv("POSTGRES_PASSWORD"));
        p.put("hibernate.dialect",
            "org.hibernate.dialect.PostgreSQLDialect");
        p.put("hibernate.show_sql", "false");
        p.put("hibernate.hbm2ddl.auto", "none");

        return p;
    }

    private static String exceptionDetails(Throwable error) {
        StringBuilder details = new StringBuilder();
        Throwable current = error;

        while (current != null) {
            if (details.length() > 0) details.append(" | ");
            details.append(current.getClass().getSimpleName())
                .append(": ")
                .append(String.valueOf(current.getMessage()));
            current = current.getCause();
        }

        return details.toString();
    }

    private static boolean isTlsFailure(String details) {
        String text = details.toLowerCase();

        return text.contains("ssl")
            || text.contains("tls")
            || text.contains("certificate")
            || text.contains("certification")
            || text.contains("pkix")
            || text.contains("hostname")
            || text.contains("subject alternative")
            || text.contains("does not match")
            || text.contains("not trusted")
            || text.contains("unknown ca")
            || text.contains("self-signed");
    }

    private static void run(
        TestCase test, int trial, BufferedWriter writer
    ) throws Exception {

        boolean accepted = false;
        String error = "";
        StandardServiceRegistry registry = null;

        try {
            registry = new StandardServiceRegistryBuilder()
                .applySettings(settings(test))
                .build();

            try (SessionFactory factory =
                     new MetadataSources(registry)
                         .buildMetadata()
                         .buildSessionFactory();
                 Session session = factory.openSession()) {

                session.doWork(connection -> {
                    try (var statement = connection.createStatement();
                         var result = statement.executeQuery("SELECT 1")) {
                        if (!result.next() || result.getInt(1) != 1) {
                            throw new java.sql.SQLException(
                                "Unexpected SELECT 1 result"
                            );
                        }
                    }
                });

                accepted = true;
            }

        } catch (Exception e) {
            error = exceptionDetails(e);
        } finally {
            if (registry != null) {
                StandardServiceRegistryBuilder.destroy(registry);
            }
        }

        boolean tlsSpecific = !accepted && isTlsFailure(error);
        boolean expectedRejection = !accepted && tlsSpecific;

        writer.write(String.join(",",
            csv(LocalDateTime.now().toString()),
            csv("Hibernate ORM 7.4.17.Final"),
            csv("PostgreSQL JDBC 42.7.14"),
            csv(test.mode()),
            csv(Integer.toString(trial)),
            csv(Boolean.toString(accepted)),
            csv(Boolean.toString(tlsSpecific)),
            csv(Boolean.toString(expectedRejection)),
            csv(error)
        ));
        writer.newLine();
        writer.flush();

        System.out.printf(
            "%s | trial=%d | accepted=%s | TLS-specific=%s | %s%n",
            test.mode(), trial, accepted, tlsSpecific,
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
            "hibernate_postgres_negative_tls_" + timestamp + ".csv"
        );

        try (BufferedWriter writer = Files.newBufferedWriter(
            output,
            StandardCharsets.UTF_8,
            StandardOpenOption.CREATE_NEW,
            StandardOpenOption.WRITE
        )) {
            writer.write(
                "timestamp,orm,underlying_driver,mode,trial," +
                "connection_accepted,tls_specific_failure," +
                "expected_rejection,error"
            );
            writer.newLine();

            for (TestCase test : cases()) {
                for (int trial = 1; trial <= TRIALS; trial++) {
                    run(test, trial, writer);
                }
            }
        }

        System.out.println("Results saved to: " + output);
    }
}