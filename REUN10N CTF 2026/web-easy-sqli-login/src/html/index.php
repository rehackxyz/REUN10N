<?php
/* paperdesk staff desk — sign in with your desk account. */
declare(strict_types=1);
$db = new PDO('sqlite:/var/www/data/desk.sqlite');
$db->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
$path = parse_url($_SERVER['REQUEST_URI'] ?? '/', PHP_URL_PATH) ?: '/';

function h($s): string { return htmlspecialchars((string) $s, ENT_QUOTES, 'UTF-8'); }

function shell_start(string $title, ?string $user, string $active = ''): void
{
    header('Content-Type: text/html; charset=utf-8');
    $curHome = $active === 'home' ? ' aria-current="page"' : '';
    $curDesk = $active === 'desk' ? ' aria-current="page"' : '';
    echo <<<HTML
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{$title} · staff desk</title>
<link rel="stylesheet" href="/ui/app.css">
<link rel="stylesheet" href="/ui/theme.css">
<script src="/ui/app.js" defer></script>
</head>
<body>
<header class="topbar">
  <div class="brand"><span class="brand-mark">pd</span>
    <span>paperdesk<small>staff desk</small></span></div>
  <nav class="nav">
    <a href="/"{$curHome}>Sign in</a>
    <a href="/?desk=1"{$curDesk}>Desk</a>
  </nav>
  <div class="topbar-right">
HTML;
    if ($user !== null) {
        echo '<span class="avatar">' . h(strtoupper(substr($user, 0, 1))) . '</span>'
           . '<span class="who"><b>' . h($user) . '</b></span>';
    } else {
        echo '<span class="who">not signed in</span>';
    }
    echo '</div></header><main>';
}

function shell_end(): void
{
    echo '</main><footer class="foot"><span>paperdesk staff desk</span><span>·</span>'
       . '<span>accounts are provisioned by IT</span></footer></body></html>';
}

$msg = '';
$msgKind = 'bad';

if ($path === '/login' && $_SERVER['REQUEST_METHOD'] === 'POST') {
    $u = (string) ($_POST['user'] ?? '');
    $p = (string) ($_POST['pass'] ?? '');
    /* the classic: the query is assembled by hand */
    $sql = "SELECT user, role FROM users WHERE user = '$u' AND pass = '$p'";
    try {
        $row = $db->query($sql)->fetch(PDO::FETCH_ASSOC);
    } catch (Throwable $e) {
        $row = false;
        $msg = 'The directory is unavailable right now.';
    }
    if ($row) {
        if ($row['role'] === 'admin') {
            shell_start('Desk', (string) $row['user'], 'desk');
            echo '<div class="page-head"><h1>Staff desk</h1><p>Signed in · administrator</p></div>';
            echo '<div class="alert ok"><span>✔</span><div>Welcome back, <b>' . h($row['user'])
               . '</b>. Admin tooling unlocked.</div></div>';
            echo '<div class="grid">';
            echo '<div class="card"><h2>Account</h2><dl class="kv">'
               . '<dt>User</dt><dd><b>' . h($row['user']) . '</b></dd>'
               . '<dt>Role</dt><dd><span class="badge admin">admin</span></dd></dl></div>';
            echo '<div class="card"><h2>Deployment secret</h2>'
               . '<p class="muted small">Shown once per session for the on-call rotation.</p>'
               . '<pre>' . h(trim((string) file_get_contents('/var/www/flag.txt'))) . '</pre></div>';
            echo '</div>';
            shell_end();
            exit;
        }
        $msg = 'Signed in as ' . $row['user'] . ' — the staff area needs an admin desk.';
        $msgKind = 'warn';
    } else {
        $msg = $msg ?: 'No account matches those details.';
    }
}

shell_start('Sign in', null, 'home');
echo '<div class="page-head"><h1>Staff desk</h1><p>Sign in with your desk account.</p></div>';
if ($msg !== '') {
    echo '<div class="alert ' . $msgKind . '"><span>' . ($msgKind === 'warn' ? '!' : '⛔')
       . '</span><div>' . h($msg) . '</div></div>';
}
echo '<div class="grid"><div class="card"><h2>Sign in</h2>';
echo '<form method="post" action="/login">'
   . '<div class="field"><label for="user">User</label>'
   . '<input id="user" name="user" autocomplete="username" placeholder="firstname.lastname" autofocus></div>'
   . '<div class="field"><label for="pass">Password</label>'
   . '<input id="pass" name="pass" type="password" autocomplete="current-password" placeholder="••••••••"></div>'
   . '<div class="actions"><button type="submit">Sign in</button>'
   . '<span class="hint" style="margin:0">Forgot the password? Ask IT.</span></div>'
   . '</form></div>';
echo '<div class="card"><h2>Desk notices</h2>'
   . '<table class="compact"><thead><tr><th>When</th><th>Notice</th></tr></thead><tbody>'
   . '<tr><td>02 Mar</td><td>Quarterly access review open</td></tr>'
   . '<tr><td>18 Feb</td><td>Desk accounts migrated to the new directory</td></tr>'
   . '<tr><td>09 Feb</td><td>No self-service password reset yet</td></tr>'
   . '</tbody></table></div></div>';
shell_end();
