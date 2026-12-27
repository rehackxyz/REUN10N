<?php
/* Builds the desk database at build time. */
declare(strict_types=1);
$path = $argv[1];
@unlink($path);
$pdo = new PDO('sqlite:' . $path);
$pdo->exec('CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, password_hash TEXT)');
$pdo->exec('CREATE TABLE entries (id INTEGER PRIMARY KEY, title TEXT, status TEXT)');
$pdo->exec('CREATE TABLE secrets (name TEXT PRIMARY KEY, value TEXT)');

$pdo->prepare('INSERT INTO users (name, password_hash) VALUES (?, ?)')
    ->execute(['desk', password_hash('desk', PASSWORD_DEFAULT)]);

$titles = [
    'Vault access request', 'Field sync failure', 'Rack B4 audit', 'Coldstore shard rotation',
    'Operator onboarding', 'Sync backlog', 'Retention policy draft', 'Escalation matrix',
];
foreach ($titles as $i => $t) {
    $pdo->prepare('INSERT INTO entries (title, status) VALUES (?, ?)')
        ->execute([$t, $i % 2 ? 'open' : 'closed']);
}

$flag = getenv('DESK_FLAG') ?: 'rectf26{placeholder}';
$pdo->prepare('INSERT INTO secrets (name, value) VALUES (?, ?)')->execute(['flag', $flag]);
$pdo->prepare('INSERT INTO secrets (name, value) VALUES (?, ?)')->execute(['seed', bin2hex(random_bytes(8))]);
echo "seeded $path\n";
