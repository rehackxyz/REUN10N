<?php
$path = $argv[1];
@unlink($path);
$pdo = new PDO('sqlite:' . $path);
$pdo->exec('CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT UNIQUE, password_hash TEXT, api_token TEXT)');
$pdo->exec('CREATE TABLE devices (id INTEGER PRIMARY KEY, user_id INTEGER, name TEXT)');
$pdo->exec('CREATE TABLE screens (id INTEGER PRIMARY KEY, device_id INTEGER, html TEXT)');
echo "seeded\n";
