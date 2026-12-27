<?php
/*
 * rectf26 shared page shell. Include this from a web challenge and use
 * rf_page_start()/rf_page_end() so every app has the same chrome:
 *
 *   rf_page_start(['title' => 'Runbook', 'brand' => 'Open Book',
 *                  'sub' => 'operator handbook',
 *                  'nav' => [['Home', '/?page=home'], ['Runbook', '/?page=runbook']],
 *                  'active' => '/?page=runbook',
 *                  'who' => $_SESSION['user'] ?? null]);
 *   ... page body ...
 *   rf_page_end('open-book v3 · internal');
 *
 * It emits no logic of its own, only markup, so it cannot change a challenge.
 */

function rf_h($s): string
{
    return htmlspecialchars((string) $s, ENT_QUOTES, 'UTF-8');
}

function rf_page_start(array $o = []): void
{
    if (!headers_sent()) {
        header('Content-Type: text/html; charset=utf-8');
    }
    $title  = $o['title']  ?? 'paperdesk';
    $brand  = $o['brand']  ?? 'paperdesk';
    $sub    = $o['sub']    ?? '';
    $mark   = $o['mark']   ?? substr(preg_replace('/\W+/', '', (string) $brand) ?: 'pd', 0, 2);
    $nav    = $o['nav']    ?? [];
    $active = $o['active'] ?? '';
    $who    = $o['who']    ?? null;
    $right  = $o['right']  ?? '';
    $toggle = $o['toggle'] ?? true;      // fixed-palette apps have nothing to toggle
    $theme  = $o['theme']  ?? '/ui/theme.css';

    echo '<!doctype html><html lang="en"><head><meta charset="utf-8">'
       . '<meta name="viewport" content="width=device-width, initial-scale=1">'
       . '<title>' . rf_h($title) . ' · ' . rf_h($brand) . '</title>'
       . '<link rel="stylesheet" href="/ui/app.css">'
       . '<link rel="stylesheet" href="' . rf_h($theme) . '">'
       . '<script src="/ui/app.js" defer></script></head><body>'
       . '<header class="topbar"><div class="brand"><span class="brand-mark">'
       . rf_h(strtolower($mark)) . '</span><span>' . rf_h($brand)
       . ($sub !== '' ? '<small>' . rf_h($sub) . '</small>' : '') . '</span></div>';

    if ($nav) {
        echo '<nav class="nav">';
        foreach ($nav as [$label, $href]) {
            $cur = ($href === $active) ? ' aria-current="page"' : '';
            echo '<a href="' . rf_h($href) . '"' . $cur . '>' . rf_h($label) . '</a>';
        }
        echo '</nav>';
    }

    echo '<div class="topbar-right">' . $right;
    if ($who !== null && $who !== '') {
        echo '<span class="avatar">' . rf_h(strtoupper(substr((string) $who, 0, 1))) . '</span>'
           . '<span class="who"><b>' . rf_h($who) . '</b></span>';
    }
    if ($toggle) {
        echo '<button class="ghost small" data-theme-toggle type="button" '
           . 'aria-label="Toggle theme">Theme</button>';
    }
    echo '</div></header><main>';
}

function rf_page_end(string $foot = ''): void
{
    echo '</main>';
    if ($foot !== '') {
        echo '<footer class="foot"><span>' . rf_h($foot) . '</span></footer>';
    }
    echo '</body></html>';
}
