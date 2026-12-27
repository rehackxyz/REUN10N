import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.Base64;
import javax.crypto.Cipher;
import javax.crypto.spec.IvParameterSpec;
import javax.crypto.spec.SecretKeySpec;

/** Produces the prefs payload the app would have written after a sync. */
public class Gen {
    public static void main(String[] a) throws Exception {
        String phrase = a[0], flag = a[1];
        byte[] salt = new byte[16], iv = new byte[16];
        new java.security.SecureRandom().nextBytes(salt);
        new java.security.SecureRandom().nextBytes(iv);

        MessageDigest md = MessageDigest.getInstance("SHA-256");
        md.update(salt);
        byte[] key = md.digest(phrase.getBytes(StandardCharsets.UTF_8));

        Cipher c = Cipher.getInstance("AES/CBC/PKCS5Padding");
        c.init(Cipher.ENCRYPT_MODE, new SecretKeySpec(key, "AES"), new IvParameterSpec(iv));
        byte[] ct = c.doFinal(flag.getBytes(StandardCharsets.UTF_8));
        byte[] blob = new byte[16 + ct.length];
        System.arraycopy(iv, 0, blob, 0, 16);
        System.arraycopy(ct, 0, blob, 16, ct.length);

        StringBuilder hex = new StringBuilder();
        for (byte b : salt) hex.append(String.format("%02x", b));
        System.out.println(hex);
        System.out.println(Base64.getEncoder().encodeToString(blob));
    }
}
