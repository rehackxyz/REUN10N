<?php require __DIR__ . '/../ui/shell.php'; ?>
<?php rf_page_start([
    'title' => 'Changelog', 'brand' => 'Open Book', 'sub' => 'operator handbook',
    'nav' => [['Home', '/?page=pages/home'], ['Runbook', '/?page=pages/runbook'], ['Changelog', '/?page=pages/changelog']],
    'active' => '/?page=pages/changelog', 'right' => '<span class="badge ok">v3.2</span>', 'toggle' => false,
]); ?>
<div class="page-head"><h1>Changelog</h1><p>What changed, and why.</p></div>

<div class="card">
  <table>
    <thead><tr><th style="width:120px">Date</th><th>Change</th></tr></thead>
    <tbody>
      <tr><td class="mono">2026-11-02</td><td>Router rewritten. Pages are includes again; the YAML loader is gone.</td></tr>
      <tr><td class="mono">2026-10-19</td><td>Moved the deploy-time configuration out of the web root.</td></tr>
      <tr><td class="mono">2026-09-30</td><td>Imported 41 pages from the old wiki.</td></tr>
      <tr><td class="mono">2026-09-12</td><td>First commit.</td></tr>
    </tbody>
  </table>
</div>
<?php rf_page_end('open-book v3.2 · internal only'); ?>
