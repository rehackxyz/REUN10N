<?php
/*
 * paperdesk portal 1.0 — "we keep the session in a cookie, it is simpler than
 * a database and the frontend team likes it".
 */
declare(strict_types=1);

const FLAG_FILE = '/var/www/flag.txt';

function read_auth(): array
{
    $raw = $_COOKIE['pd_auth'] ?? '';
    if ($raw === '') {
        return [];
    }
    $decoded = base64_decode($raw, true);
    if ($decoded === false) {
        return [];
    }
    $data = json_decode($decoded, true);
    return is_array($data) ? $data : [];
}

function set_auth(array $data): void
{
    setcookie('pd_auth', base64_encode(json_encode($data)), [
        'path' => '/', 'httponly' => false, 'samesite' => 'Lax',
    ]);
}

function h(string $s): string
{
    return htmlspecialchars($s, ENT_QUOTES, 'UTF-8');
}

/* shared shell -------------------------------------------------------- */
function shell_start(string $title, array $auth, string $active = ''): void
{
    $who = $auth['user'] ?? null;
    $role = $auth['role'] ?? null;
    $curHome = $active === 'home' ? ' aria-current="page"' : '';
    $curAdmin = $active === 'admin' ? ' aria-current="page"' : '';
    header('Content-Type: text/html; charset=utf-8');
    echo <<<HTML
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{$title} · paperdesk</title>
<link rel="stylesheet" href="/ui/app.css">
<link rel="stylesheet" href="/ui/theme.css">
<script src="/ui/app.js" defer></script>
</head>
<body>
<header class="topbar">
  <div class="brand"><span class="brand-mark">pd</span>
    <span>paperdesk<small>internal portal</small></span></div>
  <nav class="nav">
    <a href="/"{$curHome}>Overview</a>
    <a href="/admin"{$curAdmin}>Admin</a>
  </nav>
  <div class="topbar-right">
HTML;
    if ($who !== null) {
        echo '<span class="avatar">' . h(strtoupper(substr((string) $who, 0, 1))) . '</span>';
        echo '<span class="who"><b>' . h((string) $who) . '</b> · ' . h((string) $role) . '</span>';
        echo '<a class="btn ghost small" href="/logout">Sign out</a>';
    } else {
        echo '<span class="who">not signed in</span>';
    }
    echo <<<HTML
    <button class="ghost small" data-theme-toggle type="button" aria-label="Toggle theme">Theme</button>
  </div>
</header>
<main>
HTML;
}

function shell_end(): void
{
    echo <<<HTML
</main>
<footer class="foot"><span>paperdesk portal 1.0</span><span>·</span><span>status desk</span></footer>
</body>
</html>
HTML;
}

$path = parse_url($_SERVER['REQUEST_URI'] ?? '/', PHP_URL_PATH) ?: '/';
$method = $_SERVER['REQUEST_METHOD'] ?? 'GET';

if ($path === '/login' && $method === 'POST') {
    $user = trim((string) ($_POST['user'] ?? ''));
    if ($user === '' || strlen($user) > 32) {
        http_response_code(400);
        shell_start('Sign in', [], '');
        echo '<div class="alert bad">A username is required (max 32 characters).</div>';
        shell_end();
        exit;
    }
    set_auth(['user' => $user, 'role' => 'guest']);
    header('Location: /', true, 302);
    exit;
}

if ($path === '/logout') {
    setcookie('pd_auth', '', ['path' => '/', 'expires' => time() - 3600]);
    header('Location: /', true, 302);
    exit;
}

if ($path === '/admin') {
    $auth = read_auth();
    if (($auth['role'] ?? '') !== 'admin') {
        http_response_code(403);
        shell_start('Admin', $auth, 'admin');
        echo '<div class="page-head"><h1>Admin</h1><p>Operations console</p></div>';
        echo '<div class="alert bad"><span>⛔</span><div><b>403 — admins only.</b><br>'
           . 'Your session does not carry the admin role.</div></div>';
        shell_end();
        exit;
    }
    shell_start('Admin', $auth, 'admin');
    echo '<div class="page-head"><h1>Admin</h1><p>Operations console · restricted</p></div>';
    echo '<div class="grid">';
    echo '<div class="card"><h2>System status</h2><dl class="kv">'
       . '<dt>Region</dt><dd>eu-west-1</dd><dt>Build</dt><dd class="mono">1.0.3</dd>'
       . '<dt>Session role</dt><dd><span class="badge admin">' . h((string) $auth['role']) . '</span></dd>'
       . '</dl></div>';
    echo '<div class="card"><h2>Deployment secret <span class="sub">read-only</span></h2>';
    echo '<p class="muted small">Values below are printed for the on-call engineer.</p>';
    echo '<pre>' . h(trim((string) file_get_contents(FLAG_FILE))) . '</pre></div>';
    echo '</div>';
    shell_end();
    exit;
}

$auth = read_auth();
shell_start('Overview', $auth, 'home');
echo '<div class="page-head"><h1>Overview</h1><p>Sign in with your desk account.</p></div>';

if ($auth) {
    echo '<div class="grid">';
    echo '<div class="card"><h2>Your session</h2><dl class="kv">'
       . '<dt>User</dt><dd><b>' . h((string) ($auth['user'] ?? '?')) . '</b></dd>'
       . '<dt>Role</dt><dd><span class="badge' . (($auth['role'] ?? '') === 'admin' ? ' admin' : '') . '">'
       . h((string) ($auth['role'] ?? '?')) . '</span></dd>'
       . '</dl><div class="actions"><a class="btn" href="/admin">Open admin area</a>'
       . '<a class="btn ghost" href="/logout">Sign out</a></div></div>';
    echo '<div class="card"><h2>Announcements</h2><p class="small muted">No announcements this week.</p>'
       . '<p class="small">Reminder: the portal keeps your session in the browser so the '
       . 'desk machines stay stateless.</p></div>';
    echo '</div>';
} else {
    echo '<div class="card" style="max-width:420px">';
    echo '<h2>Sign in</h2>';
    echo '<form method="post" action="/login">'
       . '<div class="field"><label for="user">Username</label>'
       . '<input id="user" name="user" autocomplete="username" placeholder="e.g. guest" autofocus></div>'
       . '<div class="actions"><button type="submit">Sign in</button></div>'
       . '<p class="hint">Desk accounts are provisioned automatically; no password is needed on the internal network.</p>'
       . '</form></div>';
}
shell_end();
