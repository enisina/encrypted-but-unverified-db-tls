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
import java.sql.ResultSet;
import java.sql.Statement;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.LinkedHashMap;
import java.util.Map;

public class HibernateTlsMatrixTest {

    private static final int TRIALS = 5;

    private static String env(String name) {
        String value = System.getenv(name);
        if (value == null || value.isBlank()) {
            throw new IllegalStateException(
                "Missing environment variable: " + name
            );
        }
        return value;
    }

    private static String csv(String value) {
        if (value == null) return "";
        return "\"" + value.replace("\"", "\"\"")
            .replace("\r", " ").replace("\n", " ") + "\"";
    }

    private static Map<String, Object> settings(String mode) {
        Map<String, Object> p = new LinkedHashMap<>();

        p.put("hibernate.connection.driver_class",
            "org.postgresql.Driver");
        p.put("hibernate.connection.url",
            "jdbc:postgresql://localhost:5432/testdb");
        p.put("hibernate.connection.username", "tester");
        p.put("hibernate.connection.password",
            env("POSTGRES_PASSWORD"));
        p.put("hibernate.dialect",
            "org.hibernate.dialect.PostgreSQLDialect");
        p.put("hibernate.show_sql", "false");
        p.put("hibernate.hbm2ddl.auto", "none");

        if (mode.equals("encrypted_only")) {
            p.put("hibernate.connection.url",
                "jdbc:postgresql://localhost:5432/testdb?sslmode=require");
        }

        if (mode.equals("verified_tls")) {
            String ca = Path.of("../../Certificates/ca.pem")
                .toAbsolutePath().normalize().toString();

            p.put("hibernate.connection.url",
                "jdbc:postgresql://localhost:5432/testdb" +
                "?sslmode=verify-full&sslrootcert=" + ca);
        }

        return p;
    }

    private static void run(
        String mode, int trial, BufferedWriter out
    ) throws Exception {

        String success = "false";
        String tls = "";
        String protocol = "";
        String cipher = "";
        String error = "";

        StandardServiceRegistry registry = null;

        try {
            registry = new StandardServiceRegistryBuilder()
                .applySettings(settings(mode))
                .build();

            try (SessionFactory factory =
                     new MetadataSources(registry)
                         .buildMetadata()
                         .buildSessionFactory();
                 Session session = factory.openSession()) {

                session.doWork(connection -> {
                    try (Statement statement =
                             connection.createStatement();
                         ResultSet rs = statement.executeQuery(
                             "SELECT 1")) {
                        if (!rs.next() || rs.getInt(1) != 1) {
                            throw new java.sql.SQLException(
                                "Unexpected SELECT 1 result"
                            );
                        }
                    }

                    try (Statement statement =
                             connection.createStatement();
                         ResultSet rs = statement.executeQuery(
                             "SELECT ssl, version, cipher " +
                             "FROM pg_stat_ssl " +
                             "WHERE pid = pg_backend_pid()")) {

                        if (rs.next()) {
                            result[0] = Boolean.toString(
                                rs.getBoolean("ssl"));
                            result[1] = rs.getString("version");
                            result[2] = rs.getString("cipher");
                        }
                    }
                });

                success = "true";
                tls = result[0];
                protocol = result[1];
                cipher = result[2];
            }

        } catch (Exception e) {
            error = e.getClass().getSimpleName() + ": " +
                String.valueOf(e.getMessage());
        } finally {
            if (registry != null) {
                StandardServiceRegistryBuilder.destroy(registry);
            }
        }

        out.write(String.join(",",
            csv(LocalDateTime.now().toString()),
            csv("Hibernate ORM 7.4.17.Final"),
            csv("PostgreSQL JDBC 42.7.14"),
            csv(mode),
            csv(Integer.toString(trial)),
            csv(success),
            csv(tls),
            csv(protocol),
            csv(cipher),
            csv(error)
        ));
        out.newLine();
        out.flush();

        System.out.printf(
            "%s trial %d | success=%s | TLS=%s | %s%n",
            mode, trial, success,
            tls.isBlank() ? "unknown" : tls,
            error.isBlank() ? "no error" : error
        );
    }

    private static final String[] result = {"", "", ""};

    public static void main(String[] args) throws Exception {
        Path outputDirectory = Path.of("..", "..", "Results")
            .toAbsolutePath().normalize();
        Files.createDirectories(outputDirectory);

        String timestamp = LocalDateTime.now().format(
            DateTimeFormatter.ofPattern("yyyyMMdd_HHmmss")
        );

        Path output = outputDirectory.resolve(
            "hibernate_postgres_tls_matrix_" + timestamp + ".csv"
        );

        try (BufferedWriter writer = Files.newBufferedWriter(
            output,
            StandardCharsets.UTF_8,
            StandardOpenOption.CREATE_NEW,
            StandardOpenOption.WRITE
        )) {
            writer.write(
                "timestamp,orm,underlying_driver,mode,trial," +
                "success,tls,protocol,cipher,error"
            );
            writer.newLine();

            for (String mode : new String[]{
                "default", "encrypted_only", "verified_tls"
            }) {
                for (int trial = 1; trial <= TRIALS; trial++) {
                    run(mode, trial, writer);
                }
            }
        }

        System.out.println("Results saved to: " + output);
    }
}