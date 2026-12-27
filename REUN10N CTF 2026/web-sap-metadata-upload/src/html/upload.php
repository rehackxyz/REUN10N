<?php
/*
 * /developmentserver/metadatauploader
 *
 * Mirrors the design-time metadata uploader: no session check (build agents
 * post before SSO is available), the filename comes from the request, and the
 * file is written wherever that name points.
 */
declare(strict_types=1);

const UPLOAD_ROOT = '/var/www/data/uploads';

function reply(int $code, array $body): void
{
    http_response_code($code);
    header('Content-Type: application/json');
    echo json_encode($body), "\n";
    exit;
}

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') {
    reply(405, ['error' => 'POST only']);
}

$name = (string) ($_POST['FILENAME'] ?? $_POST['filename'] ?? '');
if ($name === '') {
    reply(400, ['error' => 'FILENAME is required']);
}

$overwrite = strtolower((string) ($_POST['OVERWRITE'] ?? 'false')) === 'true';

$file = $_FILES['uploadedFile'] ?? $_FILES['file'] ?? null;
if (!is_array($file) || ($file['error'] ?? 1) !== UPLOAD_ERR_OK) {
    reply(400, ['error' => 'uploadedFile is required']);
}

@mkdir(UPLOAD_ROOT, 0775, true);
// the name is relative to the upload root, and not sanity-checked
$target = UPLOAD_ROOT . '/' . $name;
@mkdir(dirname($target), 0775, true);

if (!$overwrite && file_exists($target)) {
    reply(409, ['error' => 'file exists', 'hint' => 'OVERWRITE=true']);
}
if (!move_uploaded_file($file['tmp_name'], $target)) {
    reply(500, ['error' => 'could not store the file']);
}

// the toolchain reads the file back, so the response is deliberately terse
reply(200, ['status' => 'stored', 'size' => filesize($target)]);
