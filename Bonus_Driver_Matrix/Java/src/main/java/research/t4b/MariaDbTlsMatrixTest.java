package research.t4b;

import java.io.BufferedWriter;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.ResultSet;
import java.sql.Statement;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.Properties;

public class MariaDbTlsMatrixTest {

    private static final String URL =
        "jdbc:mariadb://localhost:33311/t4b_bonus";

    private static final String CA_FILE =
        Path.of("../../Certificates/ca.pem")
            .toAbsolutePath().normalize().toString();

    private static String csv(String value) {
        if (value == null) return "";
        return "\"" + value.replace("\"", "\"\"") + "\"";
    }

    private static Properties properties(String mode) {
        String password = System.getenv("MARIADB_BONUS_PASSWORD");
        if (password == null || password.isBlank()) {
            throw new IllegalStateException(
                "MARIADB_BONUS_PASSWORD is missing from this PowerShell session"
            );
        }

        Properties p = new Properties();
        p.setProperty("user", "t4b_bonus");
        p.setProperty("password", password);
        p.setProperty("connectTimeout", "10000");

        if (mode.equals("encrypted_only")) {
            p.setProperty("sslMode", "trust");
        } else if (mode.equals("verified_tls")) {
            p.setProperty("sslMode", "verify-full");
            p.setProperty("serverSslCert", CA_FILE);
        }

        return p;
    }

    private static void run(String mode, int trial, BufferedWriter out)
            throws Exception {

        String success = "false";
        String tls = "";
        String protocol = "";
        String cipher = "";
        String error = "";

        try (Connection connection =
                 DriverManager.getConnection(URL, properties(mode))) {

            success = "true";

            try (Statement st = connection.createStatement();
                 ResultSet rs = st.executeQuery(
                     "SHOW SESSION STATUS LIKE 'Ssl_version'")) {
                if (rs.next()) protocol = rs.getString(2);
            }

            try (Statement st = connection.createStatement();
                 ResultSet rs = st.executeQuery(
                     "SHOW SESSION STATUS LIKE 'Ssl_cipher'")) {
                if (rs.next()) cipher = rs.getString(2);
            }

            tls = Boolean.toString(
                cipher != null && !cipher.isBlank()
            );

        } catch (Exception e) {
            error = e.getClass().getSimpleName() + ": " +
                String.valueOf(e.getMessage())
                    .replace('\n', ' ').replace('\r', ' ');
        }

        String line = String.join(",",
            csv(LocalDateTime.now().toString()),
            csv("MariaDB"),
            csv("MariaDB Connector/J 3.5.11"),
            csv(mode),
            csv(Integer.toString(trial)),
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
            "MariaDB | %s | trial=%d | success=%s | TLS=%s | %s%n",
            mode, trial, success,
            tls.isBlank() ? "unknown" : tls,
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
            "mariadb_connector_j_tls_" + timestamp + ".csv"
        );

        try (BufferedWriter writer = Files.newBufferedWriter(
                output,
                StandardCharsets.UTF_8,
                StandardOpenOption.CREATE_NEW,
                StandardOpenOption.WRITE)) {

            writer.write(
                "timestamp,database,driver,mode,trial,success,tls," +
                "protocol,cipher,error"
            );
            writer.newLine();

            for (String mode : new String[] {
                    "default", "encrypted_only", "verified_tls" }) {
                for (int trial = 1; trial <= 5; trial++) {
                    run(mode, trial, writer);
                }
            }
        }

        System.out.println("Results saved to: " + output);
    }
}
