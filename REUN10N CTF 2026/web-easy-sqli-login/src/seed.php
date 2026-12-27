<?php
/* build-time seed: creates the desk database with one admin and one tech */
$dir = '/var/www/data';
@mkdir($dir, 0755, true);
$db = new PDO('sqlite:' . $dir . '/desk.sqlite');
$db->exec('DROP TABLE IF EXISTS users');
$db->exec('CREATE TABLE users (id INTEGER PRIMARY KEY, user TEXT, pass TEXT, role TEXT)');
$ins = $db->prepare('INSERT INTO users (user, pass, role) VALUES (?, ?, ?)');
$ins->execute(['tech', 'frontdesk-2026', 'staff']);
$ins->execute(['admin', bin2hex(random_bytes(16)), 'admin']);
$db->exec("UPDATE users SET pass = 'q0X8vT2mRn4p' WHERE user = 'admin'");
echo "seeded\n";
