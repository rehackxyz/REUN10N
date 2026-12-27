<?php
/*
 * paperdesk scratchpad 0.9 — evaluates one PHP statement per connection.
 * The filter exists because the last reviewer complained about "dangerous
 * syntax" in the shared scratchpad.
 */
declare(strict_types=1);

$BAN = [
    "'", '"', '`',
    'system', 'exec', 'passthru', 'popen', 'proc_open', 'pcntl',
    'include', 'require', 'eval', 'assert', 'create_function',
    'call_user_func', 'flag', 'cat', 'readfile', 'file_get_contents',
    'scandir', 'glob',
];

function reply(string $s): void
{
    fwrite(STDOUT, $s . "\n");
}

fwrite(STDOUT, "paperdesk scratchpad 0.9 (php " . PHP_VERSION . ")\nOne statement per line.\n> ");

$line = fgets(STDIN);
if ($line === false) {
    exit(0);
}
$src = rtrim($line, "\r\n");

foreach ($BAN as $word) {
    if (str_contains($src, $word)) {
        reply('blocked: ' . $word . ' is not allowed');
        exit(0);
    }
}
if (strlen($src) > 600) {
    reply('blocked: too long');
    exit(0);
}

try {
    eval($src . ';');
} catch (Throwable $e) {
    reply('error: ' . $e->getMessage());
}
