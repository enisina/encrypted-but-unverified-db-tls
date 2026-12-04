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

public class MariaDbUntrustedCertificateTest {

    private static final String URL =
        "jdbc:mariadb://localhost:33311/t4b_bonus";

    private static final String WRONG_CA =
        Path.of("../../Certificates/VerificationTest/ca.pem")
            .toAbsolutePath().normalize().toString();

    private static String csv(String value) {
        if (value == null) return "";
        return "\"" + value.replace("\"", "\"\"")
            .replace('\n', ' ').replace('\r', ' ') + "\"";
    }

    private static void run(int trial, BufferedWriter out)
            throws Exception {

        String success = "false";
        String certificateRejection = "false";
        String error = "";

        String password = System.getenv("MARIADB_BONUS_PASSWORD");
        if (password == null || password.isBlank()) {
            throw new IllegalStateException(
                "MARIADB_BONUS_PASSWORD is missing"
            );
        }

        Properties p = new Properties();
        p.setProperty("user", "t4b_bonus");
        p.setProperty("password", password);
        p.setProperty("connectTimeout", "10000");
        p.setProperty("sslMode", "verify-full");
        p.setProperty("serverSslCert", WRONG_CA);

        try (Connection connection =
                 DriverManager.getConnection(URL, p)) {
            success = "true";
        } catch (Exception e) {
            error = e.getClass().getSimpleName() + ": " +
                String.valueOf(e.getMessage());

            String lower = error.toLowerCase();
            if (lower.contains("certificate") ||
                lower.contains("pkix") ||
                lower.contains("trust") ||
                lower.contains("issuer") ||
                lower.contains("certification path")) {
                certificateRejection = "true";
            }
        }

        String line = String.join(",",
            csv(LocalDateTime.now().toString()),
            csv("MariaDB"),
            csv("MariaDB Connector/J 3.5.11"),
            csv("M1_untrusted_certificate"),
            csv(Integer.toString(trial)),
            csv(success),
            csv(certificateRejection),
            csv(error)
        );

        out.write(line);
        out.newLine();
        out.flush();

        System.out.printf(
            "MariaDB M1 | trial=%d | success=%s | " +
            "certificate rejection=%s | %s%n",
            trial, success, certificateRejection,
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
            "mariadb_untrusted_certificate_" + timestamp + ".csv"
        );

        try (BufferedWriter writer = Files.newBufferedWriter(
                output,
                StandardCharsets.UTF_8,
                StandardOpenOption.CREATE_NEW,
                StandardOpenOption.WRITE)) {

            writer.write(
                "timestamp,database,driver,mode,trial,success," +
                "certificate_rejection,error"
            );
            writer.newLine();

            for (int trial = 1; trial <= 5; trial++) {
                run(trial, writer);
            }
        }

        System.out.println("Results saved to: " + output);
    }
}
