import java.io.FileInputStream;
import java.security.cert.CertificateFactory;
import java.security.cert.X509Certificate;

public class InspectServer {
    public static void main(String[] args) throws Exception {
        try (FileInputStream in = new FileInputStream(args[0])) {
            X509Certificate cert = (X509Certificate)
                CertificateFactory.getInstance("X.509")
                    .generateCertificate(in);

            System.out.println("Subject: " + cert.getSubjectX500Principal());
            System.out.println("Issuer: " + cert.getIssuerX500Principal());
            System.out.println("Valid from: " + cert.getNotBefore());
            System.out.println("Valid to: " + cert.getNotAfter());
            System.out.println("Subject Alternative Names: " +
                cert.getSubjectAlternativeNames());
            System.out.println("Key Usage: " +
                java.util.Arrays.toString(cert.getKeyUsage()));
            System.out.println("Basic Constraints: " +
                cert.getBasicConstraints());
            cert.checkValidity();
            System.out.println("Certificate validity: OK");
        }
    }
}