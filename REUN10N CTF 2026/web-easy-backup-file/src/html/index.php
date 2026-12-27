<?php
/* paperdesk status desk — tiny internal app with a maintenance endpoint. */
declare(strict_types=1);
const STAFF_TOKEN = 'pd-m4int-7f3a91';
$path = parse_url($_SERVER['REQUEST_URI'] ?? '/', PHP_URL_PATH) ?: '/';

function h($s): string { return htmlspecialchars((string) $s, ENT_QUOTES, 'UTF-8'); }

if ($path === '/staff/flag.php') {
    header('Content-Type: text/plain');
    if (hash_equals(STAFF_TOKEN, (string) ($_GET['token'] ?? ''))) {
        echo file_get_contents('/var/www/flag.txt');
    } else {
        http_response_code(403);
        echo "staff token required\n";
    }
    exit;
}

header('Content-Type: text/html; charset=utf-8');
$token = isset($_GET['token']) ? (string) $_GET['token'] : '';
$ok = $token !== '' && hash_equals(STAFF_TOKEN, $token);
?>
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Status desk · paperdesk</title>
<link rel="stylesheet" href="/ui/app.css">
<link rel="stylesheet" href="/ui/theme.css">
<script src="/ui/app.js" defer></script>
</head>
<body>
<header class="topbar">
  <div class="brand"><span class="brand-mark">pd</span>
    <span>paperdesk<small>status desk</small></span></div>
  <nav class="nav">
    <a href="/" aria-current="page">Status</a>
    <a href="/old/">Deploy archive</a>
    <a href="/staff/flag.php">Maintenance</a>
  </nav>
  <div class="topbar-right">
    <span class="badge ok">all systems nominal</span>
    <button class="ghost small" data-theme-toggle type="button">Theme</button>
  </div>
</header>
<main>
  <div class="page-head">
    <h1>Status desk</h1>
    <p>Build 0.3.1 · region eu-west-1 · last deploy 14 Mar</p>
  </div>

  <?php if ($ok): ?>
  <div class="alert ok"><span>✔</span><div><b>Staff token accepted.</b>
    The maintenance endpoint is unlocked.</div></div>
  <?php elseif ($token !== ''): ?>
  <div class="alert bad"><span>⛔</span><div>That staff token was rejected.</div></div>
  <?php endif; ?>

  <div class="grid">
    <div class="card">
      <h2>Services</h2>
      <table class="compact">
        <thead><tr><th>Service</th><th>Status</th><th>Checked</th></tr></thead>
        <tbody>
          <tr><td>desk-api</td><td><span class="badge ok">up</span></td><td class="muted">12 s ago</td></tr>
          <tr><td>worker</td><td><span class="badge ok">up</span></td><td class="muted">12 s ago</td></tr>
          <tr><td>migration</td><td><span class="badge warn">pending</span></td><td class="muted">12 s ago</td></tr>
        </tbody>
      </table>
    </div>

    <div class="card">
      <h2>Maintenance access</h2>
      <p class="muted small">The maintenance endpoint takes a staff token from the
        deploy configuration. It is not exposed in this page.</p>
      <form method="get" action="/staff/flag.php">
        <div class="field">
          <label for="token">Staff token</label>
          <input id="token" name="token" placeholder="pd-…" autocomplete="off">
        </div>
        <div class="actions"><button type="submit">Check token</button></div>
      </form>
    </div>
  </div>

  <div class="card">
    <h2>Deploy archive</h2>
    <p class="small">Old tooling is kept under <a href="/old/">/old/</a> until the
      rewrite is signed off. Do not delete.</p>
    <p class="hint">Migration notes, config backups and the previous release are
      all in that folder.</p>
  </div>
</main>
<footer class="foot"><span>paperdesk status desk</span><span>·</span>
  <span>build 0.3.1</span></footer>
</body>
</html>
