<?php
declare(strict_types=1);

/*
 * Open Book — the team's internal documentation portal.
 * Pages are plain PHP includes; the router keeps things simple.
 */

$page = $_GET['page'] ?? 'pages/home';

if (!is_string($page)) {
    http_response_code(400);
    exit("bad request\n");
}

header('Content-Type: text/html; charset=utf-8');

// Resolve the page. The portal ships as a folder of includes, so a page is
// just its name plus the standard extension.
include $page . '.php';
