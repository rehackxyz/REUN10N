<?php
/*
 * forms-desk — a small "element search" console for a forms product.
 * Two controllers expose the same query surface; only one of them was
 * hardened after the March advisory.
 */
declare(strict_types=1);

require __DIR__ . '/ui/shell.php';

session_start();

const DB = '/var/lib/formsdesk/desk.sqlite';

function db(): PDO
{
    static $pdo = null;
    if ($pdo === null) {
        $pdo = new PDO('sqlite:' . DB, null, null, [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION]);
    }
    return $pdo;
}

function criteria(): array
{
    $raw = $_GET['criteria'] ?? [];
    if (!is_array($raw)) {
        http_response_code(400);
        exit("criteria must be an array\n");
    }
    return $raw;
}

/* The patched controller: after CVE-2026-25495 it unsets the raw query bits. */
function element_indexes(): void
{
    $c = criteria();
    unset($c['orderBy'], $c['where'], $c['select'], $c['limit']);
    render($c, 'index');
}

/* The one the fix never reached. */
function element_search(): void
{
    $c = criteria();
    render($c, 'search');
}

function render(array $c, string $view): void
{
    $where = $c['where'] ?? null;
    $orderBy = $c['orderBy'] ?? 'id ASC';

    $sql = 'SELECT id, title, status FROM entries';
    if (is_string($where) && $where !== '') {
        $sql .= ' WHERE ' . $where;          // string criteria are raw by design
    }
    $sql .= ' ORDER BY ' . $orderBy;

    $rows = [];
    try {
        $stmt = db()->query($sql);
        $rows = $stmt->fetchAll(PDO::FETCH_ASSOC);
    } catch (Throwable $e) {
        $rows = [['id' => '-', 'title' => 'query error', 'status' => 'error']];
    }

    $title = $view === 'search' ? 'Element search' : 'Element index';
    rf_page_start([
        'title' => $title, 'brand' => 'forms-desk', 'sub' => 'element console', 'mark' => 'fd',
        'nav' => [['Index', '/?r=index'], ['Search', '/?r=search']],
        'active' => '/?r=' . $view,
        'right' => '<span class="badge ' . ($view === 'search' ? 'warn' : 'ok') . '">'
                 . ($view === 'search' ? 'unpatched' : 'patched') . '</span>',
    ]);
    echo '<div class="page-head"><h1>' . $title . '</h1><p>'
       . count($rows) . ' result' . (count($rows) === 1 ? '' : 's')
       . ' · controller <code>' . htmlspecialchars($view, ENT_QUOTES) . '</code></p></div>';
    echo '<div class="card"><table class="rows"><thead><tr>'
       . '<th style="width:64px">id</th><th>title</th><th style="width:120px">status</th>'
       . '</tr></thead><tbody>';
    foreach ($rows as $r) {
        echo '<tr>';
        foreach ($r as $v) {
            echo '<td>' . htmlspecialchars((string) $v, ENT_QUOTES) . '</td>';
        }
        echo '</tr>';
    }
    echo '</tbody></table></div>';
    rf_page_end('forms-desk · element console');
}

function login(): void
{
    header('Content-Type: text/plain');
    $user = $_POST['user'] ?? '';
    $pass = $_POST['pass'] ?? '';
    $stmt = db()->prepare('SELECT id, password_hash FROM users WHERE name = ?');
    $stmt->execute([$user]);
    $row = $stmt->fetch(PDO::FETCH_ASSOC);
    if (!$row || !password_verify($pass, $row['password_hash'])) {
        http_response_code(401);
        echo "bad credentials\n";
        return;
    }
    $_SESSION['uid'] = $row['id'];
    echo "logged in\n";
}

$route = $_GET['r'] ?? 'home';

if ($route === 'login') {
    login();
    exit;
}
if (empty($_SESSION['uid'])) {
    http_response_code(401);
    header('Content-Type: text/plain');
    echo "login required: POST /?r=login with user=desk&pass=desk\n";
    exit;
}

match ($route) {
    'index' => element_indexes(),
    'search' => element_search(),
    default => (function (): void {
        rf_page_start([
            'title' => 'Dashboard', 'brand' => 'forms-desk', 'sub' => 'element console',
            'mark' => 'fd',
            'nav' => [['Index', '/?r=index'], ['Search', '/?r=search']],
            'active' => '/?r=home',
            'right' => '<span class="badge ok">operator #' . (int) $_SESSION['uid'] . '</span>',
        ]);
        echo '<div class="page-head"><h1>Dashboard</h1><p>Signed in as operator #'
           . (int) $_SESSION['uid'] . '.</p></div>';
        echo '<div class="grid">'
           . '<div class="card"><h2>Element index</h2><p class="small">The hardened controller: '
           . 'raw string criteria are dropped before the query is built.</p>'
           . '<div class="actions"><a class="btn" href="/?r=index">Open index</a></div></div>'
           . '<div class="card"><h2>Element search</h2><p class="small">The search controller. '
           . 'It accepts the same query surface as the index.</p>'
           . '<div class="actions"><a class="btn ghost" href="/?r=search">Open search</a></div></div>'
           . '</div>';
        rf_page_end('forms-desk · element console');
    })(),
};
