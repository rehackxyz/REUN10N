<?php
declare(strict_types=1);
require __DIR__ . '/classes.php';
require __DIR__ . '/ui/shell.php';

session_start();
$route = $_GET['r'] ?? 'home';

function out(string $html, int $code = 200): void
{
    http_response_code($code);
    header('Content-Type: text/html; charset=utf-8');
    echo $html;
}

function nav_link(string $r, string $label, string $active): string
{
    $cur = $r === $active ? ' aria-current="page"' : '';
    return '<a href="/?r=' . $r . '"' . $cur . '>' . $label . '</a>';
}

function chrome(string $title, string $route, string $body, int $code = 200): void
{
    rf_page_start([
        'title' => $title, 'brand' => 'notebox', 'sub' => 'coldstore notes',
        'mark' => 'nb',
        'nav' => [['Home', '/?r=home'], ['Import', '/?r=home'], ['Notes', '/?r=notes']],
        'active' => '/?r=' . $route,
        'right' => '<span class="badge ok">session</span>', 'toggle' => false,
    ]);
    echo $body;
    rf_page_end('notebox · coldstore');
    http_response_code($code);
}

if ($route === 'import' && $_SERVER['REQUEST_METHOD'] === 'POST') {
    $bundle = (string) ($_POST['bundle'] ?? '');
    $raw = base64_decode($bundle, true);
    if ($raw === false || $raw === '') {
        chrome('Import', 'home', '<div class="alert bad"><span>⛔</span><div>Nothing to import.</div></div>', 400);
        exit;
    }
    // drafts and notes only — anything else is not a note bundle
    $obj = @unserialize($raw, ['allowed_classes' => ['Note', 'Draft']]);
    if (!is_object($obj)) {
        chrome('Import', 'home', '<div class="alert bad"><span>⛔</span><div>That is not a note bundle.</div></div>', 422);
        exit;
    }
    if ($obj instanceof Draft) {
        $_SESSION['imported'] = [
            'kind'  => 'draft',
            'title' => $obj->title,
            'body'  => is_string($obj->raw) ? $obj->raw : '',
        ];
    } elseif ($obj instanceof Note) {
        $_SESSION['imported'] = ['kind' => 'note', 'title' => $obj->title, 'body' => $obj->body];
    } else {
        chrome('Import', 'home', '<div class="alert bad"><span>⛔</span><div>Unsupported bundle.</div></div>', 422);
        exit;
    }
    chrome('Import', 'home',
        '<div class="page-head"><h1>Imported</h1><p>Bundle accepted.</p></div>'
        . '<div class="card"><dl class="kv"><dt>Kind</dt><dd><span class="badge">'
        . htmlspecialchars((string) $_SESSION['imported']['kind']) . '</span></dd>'
        . '<dt>Title</dt><dd>' . htmlspecialchars((string) $_SESSION['imported']['title']) . '</dd>'
        . '</dl><div class="actions"><a class="btn" href="/?r=notes">Open the note</a></div></div>');
    exit;
}

if ($route === 'notes') {
    $n = $_SESSION['imported'] ?? null;
    if (!$n) {
        chrome('Notes', 'notes',
            '<div class="page-head"><h1>Notes</h1><p>Imported bundles</p></div>'
            . '<div class="card"><div class="empty">Nothing imported yet. '
            . '<a href="/?r=home">Import a bundle</a> to get started.</div></div>');
        exit;
    }
    chrome('Note', 'notes',
        '<div class="page-head"><h1>' . htmlspecialchars((string) $n['title']) . '</h1>'
        . '<p><span class="badge">' . htmlspecialchars((string) $n['kind']) . '</span></p></div>'
        . '<div class="card"><pre>' . htmlspecialchars((string) $n['body']) . '</pre></div>');
    exit;
}

chrome('Home', 'home', <<<HTML
<div class="page-head">
  <h1>notebox</h1>
  <p>Import a note bundle: base64 of a serialised note or draft.</p>
</div>

<div class="grid">
  <div class="card">
    <h2>Import a bundle</h2>
    <form method="post" action="/?r=import">
      <div class="field">
        <label for="bundle">Bundle (base64)</label>
        <textarea id="bundle" name="bundle" placeholder="gASV..."></textarea>
        <p class="hint">The importer only accepts <code>Note</code> and <code>Draft</code> objects.</p>
      </div>
      <div class="actions"><button type="submit">Import</button>
        <a class="btn ghost" href="/?r=notes">View imported note</a></div>
    </form>
  </div>
  <div class="card">
    <h2>Recent</h2>
    <table class="compact">
      <thead><tr><th>Bundle</th><th>Kind</th></tr></thead>
      <tbody>
        <tr><td class="muted">—</td><td class="muted">no imports this session</td></tr>
      </tbody>
    </table>
  </div>
</div>
HTML);
