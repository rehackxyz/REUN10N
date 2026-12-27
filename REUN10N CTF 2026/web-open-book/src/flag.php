<?php
/*
 * deploy-time secrets — owned by ops, kept one level above the web root.
 * the portal never includes this file: it is read by the health endpoint
 * that runs outside apache.
 */

$FLAG      = 'rectf26{stream_wr4pp3rs_byp4ss_th3_suff1x}';
$DEPLOY_ID = 'ob-2026-11-02-f3a91c';

http_response_code(403);
header('Content-Type: text/plain; charset=utf-8');
echo "Access denied.\n";
