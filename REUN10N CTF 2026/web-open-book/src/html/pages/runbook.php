<?php require __DIR__ . '/../ui/shell.php'; ?>
<?php rf_page_start([
    'title' => 'Runbook', 'brand' => 'Open Book', 'sub' => 'operator handbook',
    'nav' => [['Home', '/?page=pages/home'], ['Runbook', '/?page=pages/runbook'], ['Changelog', '/?page=pages/changelog']],
    'active' => '/?page=pages/runbook', 'right' => '<span class="badge ok">v3.2</span>', 'toggle' => false,
]); ?>
<div class="page-head">
  <h1>Runbook</h1>
  <p>Deploy, rotate, and where the appliance keeps its configuration.</p>
</div>

<div class="card">
  <h2>Layout on the appliance</h2>
  <dl class="kv">
    <dt>Portal</dt><dd><code>/var/www/html</code> — this handbook</dd>
    <dt>Pages</dt><dd><code>/var/www/html/pages</code> — one include per page</dd>
    <dt>Secrets</dt><dd><code>/var/www/flag.php</code> — one directory above the web root</dd>
  </dl>
  <p class="hint">The health endpoint outside Apache reads the secrets file directly;
    the portal never includes it.</p>
</div>

<div class="card">
  <h2>Rotating the deploy id</h2>
  <p class="small">Bump <code>$DEPLOY_ID</code> in the secrets file, then redeploy the
    health endpoint. Nothing in the portal needs to change.</p>
</div>
<?php rf_page_end('open-book v3.2 · internal only'); ?>
