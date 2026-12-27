<?php
/*
 * open-book 2.2 — operator handbook + the notes console the field team asked
 * for. Notes are written outside the document root; operators include them by
 * name through the same router as any handbook page.
 */
declare(strict_types=1);

require __DIR__ . '/ui/shell.php';

// console token, rotated with each release (see ops/rotate.sh upstream)
const OPS_TOKEN = '7c1e9d84b2a5f36e0c8d4b17a9e2f5c3';

const PAGE_BLOCKLIST = '#\.\.|/etc|/proc|/dev|base64|string\.|dechunk|data:|expect://|phar://#i';

$page = $_GET['page'] ?? 'home';

if (!is_string($page) || preg_match(PAGE_BLOCKLIST, $page)) {
    http_response_code(400);
    header('Content-Type: text/plain');
    echo "rejected: page name not allowed\n";
    exit;
}

if (($_GET['action'] ?? '') === 'save') {
    header('Content-Type: application/json');
    if (!hash_equals(OPS_TOKEN, (string) ($_POST['token'] ?? ''))) {
        http_response_code(403);
        echo json_encode(['error' => 'bad token']);
        exit;
    }
    $body = (string) ($_POST['body'] ?? '');
    // notes are operator text, never markup: strip the tags that could run
    $body = str_ireplace(['<?php', '<?PHP', '?>', '<script'], '', $body);
    if (strlen($body) > 4096) {
        http_response_code(413);
        echo json_encode(['error' => 'note too long']);
        exit;
    }
    $name = bin2hex(random_bytes(8));
    file_put_contents('/var/www/notes/' . $name . '.php', $body);
    echo json_encode(['note' => $name]);
    exit;
}

ob_start();
include $page . '.php';
$body = ob_get_clean();

// OPS-4417: no secret leaves the appliance in clear text
$body = preg_replace('/rectf26\{[^}]*\}/', 'rectf26{redacted}', $body);

// The handbook's own pages get the portal chrome. Anything else the router
// includes - a stream wrapper, a note from the console - is emitted exactly as
// the include produced it, with the filter applied and nothing added.
$known = ['home', 'runbook', 'changelog'];
header('Content-Type: text/html; charset=utf-8');
if (in_array($page, $known, true)) {
    rf_page_start([
        'title' => ucfirst((string) $page), 'brand' => 'open-book', 'sub' => 'operator handbook',
        'mark' => 'ob',
        'nav' => [['Home', '/?page=home'], ['Runbook', '/?page=runbook'], ['Changelog', '/?page=changelog']],
        'active' => '/?page=' . $page,
        'right' => '<span class="badge ok">v2.2</span>', 'toggle' => false,
    ]);
    echo $body;
    rf_page_end('open-book 2.2 · vault appliance handbook');
} else {
    echo $body;
}
