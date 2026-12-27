import java.io.BufferedReader;
import java.io.InputStreamReader;

/* paperdesk licence desk - Java desktop build.
 * The key is never stored as a string: it is compared one character at a
 * time, so the constant pool only holds the messages, not the secret.
 */
public class Checker {
    private static boolean ok(String s) {
        return s.length() == 15
        && s.charAt(0) == 'n'
        && s.charAt(1) == '0'
        && s.charAt(2) == 't'
        && s.charAt(3) == '3'
        && s.charAt(4) == 'b'
        && s.charAt(5) == '0'
        && s.charAt(6) == '0'
        && s.charAt(7) == 'k'
        && s.charAt(8) == '_'
        && s.charAt(9) == 'a'
        && s.charAt(10) == 'c'
        && s.charAt(11) == 'c'
        && s.charAt(12) == '3'
        && s.charAt(13) == 's'
        && s.charAt(14) == 's';
    }

    public static void main(String[] args) throws Exception {
        System.out.print("licence key: ");
        System.out.flush();
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        String given = in.readLine();
        if (given != null && ok(given.trim())) {
            System.out.println("valid. flag: " + "rectf26{j4v4_cl4ss_f1l3s_k33p_th31r_5tr1ng5}");
        } else {
            System.out.println("invalid licence key");
        }
    }
}
