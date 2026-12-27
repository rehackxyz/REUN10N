<?php
/*
 * paperdesk — a tiny Laravel-style API that renders operator-supplied "display
 * markup" for e-ink devices, the way the upstream product does.
 */
declare(strict_types=1);

require '/app/vendor/autoload.php';
require __DIR__ . '/ui/shell.php';

use Illuminate\Filesystem\Filesystem;
use Illuminate\View\Compilers\BladeCompiler;

const DB = '/var/lib/paperdesk/paperdesk.sqlite';

function db(): PDO
{
    static $pdo = null;
    if ($pdo === null) {
        $pdo = new PDO('sqlite:' . DB, null, null, [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION]);
    }
    return $pdo;
}

/** Same contract as Illuminate's Blade facade: compile the markup, then run it. */
function blade_render(string $markup): string
{
    $cache = '/tmp/paperdesk-views';
    @mkdir($cache, 0777, true);
    $compiler = new BladeCompiler(new Filesystem(), $cache);
    $php = $compiler->compileString($markup);

    ob_start();
    try {
        eval('?>' . $php);
    } catch (Throwable $e) {
        echo 'template error: ' . htmlspecialchars($e->getMessage());
    }
    return (string) ob_get_clean();
}

function body(): array
{
    $raw = file_get_contents('php://input');
    $json = json_decode($raw ?: '[]', true);
    return is_array($json) ? $json : [];
}

function bearer(): ?string
{
    $h = $_SERVER['HTTP_AUTHORIZATION']
        ?? $_SERVER['REDIRECT_HTTP_AUTHORIZATION']
        ?? '';
    if ($h === '' && function_exists('getallheaders')) {
        foreach (getallheaders() as $k => $v) {
            if (strcasecmp($k, 'Authorization') === 0) {
                $h = $v;
            }
        }
    }
    return preg_match('/^Bearer\s+(\S+)$/i', $h, $m) ? $m[1] : null;
}

function user(): ?array
{
    $t = bearer();
    if ($t === null) {
        return null;
    }
    $stmt = db()->prepare('SELECT id, email FROM users WHERE api_token = ?');
    $stmt->execute([hash('sha256', $t)]);
    return $stmt->fetch(PDO::FETCH_ASSOC) ?: null;
}

function json_out(array $data, int $code = 200): void
{
    http_response_code($code);
    header('Content-Type: application/json');
    echo json_encode($data), "\n";
}

$path = parse_url($_SERVER['REQUEST_URI'] ?? '/', PHP_URL_PATH) ?: '/';
$method = $_SERVER['REQUEST_METHOD'] ?? 'GET';

if ($path === '/api/register' && $method === 'POST') {
    $in = body();
    $email = (string) ($in['email'] ?? '');
    $pass = (string) ($in['password'] ?? '');
    if (!filter_var($email, FILTER_VALIDATE_EMAIL) || strlen($pass) < 6) {
        json_out(['error' => 'email and a 6+ char password are required'], 422);
        return;
    }
    $token = bin2hex(random_bytes(16));
    try {
        db()->prepare('INSERT INTO users (email, password_hash, api_token) VALUES (?, ?, ?)')
            ->execute([$email, password_hash($pass, PASSWORD_DEFAULT), hash('sha256', $token)]);
    } catch (Throwable $e) {
        json_out(['error' => 'email already registered'], 409);
        return;
    }
    json_out(['api_token' => $token], 201);
    return;
}

/* ---- operator console (browser UI) ---------------------------------- */
if ($path === '/' && $method === 'GET') {
    rf_page_start([
        'title' => 'Display console', 'brand' => 'paperdesk', 'sub' => 'e-ink display API',
        'mark' => 'pd', 'nav' => [['Console', '/']],
        'active' => '/', 'right' => '<span class="badge ok">api v1</span>', 'toggle' => false,
    ]);
    ?>
<div class="page-head">
  <h1>Display console</h1>
  <p>Register a device, push operator markup, and inspect what the last render produced.</p>
</div>

<div class="alert warn"><span>!</span><div>
  Every <code>/api</code> call needs a bearer token. Register once with
  <code>POST /api/register</code> and paste the returned token below — it stays in this browser.
</div></div>

<div class="grid">
  <div class="card">
    <h2>1 · Token</h2>
    <div class="field">
      <label for="token">API token</label>
      <input id="token" placeholder="paste the api_token here" autocomplete="off">
      <p class="hint">Kept in <code>localStorage</code>; it is only ever sent to this API.</p>
    </div>
  </div>

  <div class="card">
    <h2>2 · Device</h2>
    <div class="field">
      <label for="dname">Device name</label>
      <input id="dname" value="office-desk" autocomplete="off">
    </div>
    <div class="actions"><button id="mkdev" type="button">Create device</button></div>
    <p class="hint" id="devout">No device yet.</p>
  </div>
</div>

<div class="card">
  <h2>3 · Display markup</h2>
  <form id="push">
    <div class="field">
      <label for="markup">Operator markup (Blade)</label>
      <textarea id="markup" spellcheck="false">@php
    echo "hello from the display";
@endphp</textarea>
      <p class="hint">Compiled by the same Blade compiler the product uses.</p>
    </div>
    <div class="actions">
      <button type="submit">Render &amp; push</button>
      <button type="button" class="ghost" id="latest">Show latest render</button>
    </div>
  </form>
  <div id="render" style="margin-top:16px"></div>
</div>

<script>
(function () {
  var $ = function (id) { return document.getElementById(id); };
  var token = function () { return $("token").value.trim(); };
  var saved = localStorage.getItem("pd-token");
  if (saved) { $("token").value = saved; }
  $("token").addEventListener("change", function () { localStorage.setItem("pd-token", token()); });

  function call(method, url, body) {
    return fetch(url, {
      method: method,
      headers: Object.assign({ "Content-Type": "application/json" },
                              token() ? { Authorization: "Bearer " + token() } : {}),
      body: body ? JSON.stringify(body) : undefined
    }).then(function (r) { return r.json().then(function (j) { return { ok: r.ok, j: j }; }); });
  }
  function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;"); }

  $("mkdev").addEventListener("click", function () {
    call("POST", "/api/devices", { name: $("dname").value }).then(function (r) {
      if (r.ok) { window.pdDevice = r.j.device_id; $("devout").textContent = "Device #" + r.j.device_id + " ready."; }
      else { $("devout").textContent = r.j.error || "failed"; }
    });
  });

  $("push").addEventListener("submit", function (ev) {
    ev.preventDefault();
    if (!window.pdDevice) {
      $("render").innerHTML = '<div class="alert bad"><span>!</span><div>Create a device first.</div></div>';
      return;
    }
    call("POST", "/api/display/update", { device_id: window.pdDevice, markup: $("markup").value })
      .then(function (r) {
        if (!r.ok) {
          $("render").innerHTML = '<div class="alert bad"><span>!</span><div>' + esc(r.j.error || "failed") + '</div></div>';
          return;
        }
        $("render").innerHTML = '<h2 style="font-size:14px;margin:0 0 8px">Rendered output</h2><pre>'
          + esc(r.j.rendered) + '</pre>';
      });
  });

  $("latest").addEventListener("click", function () {
    call("GET", "/api/display/latest").then(function (r) {
      $("render").innerHTML = '<h2 style="font-size:14px;margin:0 0 8px">Latest render</h2><pre>'
        + esc(r.j.html === null ? "(nothing rendered yet)" : r.j.html) + '</pre>';
    });
  });
})();
</script>
    <?php
    rf_page_end('paperdesk · display API v1');
    return;
}

$me = user();
if ($me === null) {
    json_out(['error' => 'bearer token required'], 401);
    return;
}

if ($path === '/api/devices' && $method === 'POST') {
    $in = body();
    $name = substr((string) ($in['name'] ?? 'desk'), 0, 40);
    db()->prepare('INSERT INTO devices (user_id, name) VALUES (?, ?)')->execute([$me['id'], $name]);
    json_out(['device_id' => (int) db()->lastInsertId()], 201);
    return;
}

if ($path === '/api/display/update' && $method === 'POST') {
    $in = body();
    $deviceId = (int) ($in['device_id'] ?? 0);
    $stmt = db()->prepare('SELECT id FROM devices WHERE id = ? AND user_id = ?');
    $stmt->execute([$deviceId, $me['id']]);
    if (!$stmt->fetch()) {
        json_out(['error' => 'forbidden'], 403);
        return;
    }
    $markup = (string) ($in['markup'] ?? '');
    $view = blade_render($markup);
    db()->prepare('INSERT INTO screens (device_id, html) VALUES (?, ?)')->execute([$deviceId, $view]);
    json_out(['message' => 'success', 'rendered' => $view]);
    return;
}

if ($path === '/api/display/latest' && $method === 'GET') {
    $stmt = db()->prepare(
        'SELECT s.html FROM screens s JOIN devices d ON d.id = s.device_id
         WHERE d.user_id = ? ORDER BY s.id DESC LIMIT 1');
    $stmt->execute([$me['id']]);
    $row = $stmt->fetch(PDO::FETCH_ASSOC);
    json_out(['html' => $row['html'] ?? null]);
    return;
}

json_out(['error' => 'not found'], 404);
