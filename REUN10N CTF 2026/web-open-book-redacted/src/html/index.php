<?php
/*
 * open-book 2.1 — operator handbook, now with the data-loss filter the
 * compliance team asked for after the last incident.
 */
require __DIR__ . '/ui/shell.php';

$page = $_GET['page'] ?? 'home';

if (!is_string($page)
    || preg_match('#\.\.|/etc|/proc|base64|string\.|dechunk|data:|expect://#i', $page)) {
    http_response_code(400);
    header('Content-Type: text/plain');
    echo "rejected: page name not allowed\n";
    exit;
}

ob_start();
include $page . '.php';
$body = ob_get_clean();

// never let a secret leave the building
$body = preg_replace('/rectf26\{[^}]*\}/', 'rectf26{redacted}', $body);

// Only the handbook's own pages get the portal chrome. Anything else the
// router happens to include is passed through as-is: the filter runs on all
// output, but the shell is not glued onto arbitrary content.
$known = ['home', 'runbook', 'changelog'];
if (in_array($page, $known, true)) {
    rf_page_start([
        'title' => ucfirst((string) $page), 'brand' => 'open-book', 'sub' => 'operator handbook',
        'mark' => 'ob',
        'nav' => [['Home', '/?page=home'], ['Runbook', '/?page=runbook'], ['Changelog', '/?page=changelog']],
        'active' => '/?page=' . $page,
        'right' => '<span class="badge warn">filtered build</span>', 'toggle' => false,
    ]);
    echo $body;
    rf_page_end('open-book 2.1 · data-loss filter active');
} else {
    echo $body;
}
