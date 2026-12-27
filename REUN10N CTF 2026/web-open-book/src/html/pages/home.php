<?php require __DIR__ . '/../ui/shell.php'; ?>
<?php rf_page_start([
    'title' => 'Home', 'brand' => 'Open Book', 'sub' => 'operator handbook',
    'nav' => [['Home', '/?page=pages/home'], ['Runbook', '/?page=pages/runbook'], ['Changelog', '/?page=pages/changelog']],
    'active' => '/?page=pages/home', 'right' => '<span class="badge ok">v3.2</span>', 'toggle' => false,
]); ?>
<div class="page-head">
  <h1>Everything on-call needs</h1>
  <p>The portal was rewritten last sprint: the old wiki kept breaking, so pages are now plain includes rendered by a three-line router.</p>
</div>

<div class="grid">
  <div class="card">
    <h2>Start here</h2>
    <p class="small">New to the rotation? Read the runbook first — it explains where
      the appliance keeps its configuration and who owns each piece.</p>
    <div class="actions"><a class="btn" href="/?page=runbook">Open the runbook</a></div>
  </div>
  <div class="card">
    <h2>How pages work</h2>
    <p class="small">Content owners keep files under <code>pages/</code>. Everything
      else in the deploy tree is out of scope for this portal.</p>
    <pre><code>include $page . '.php';</code></pre>
  </div>
</div>

<div class="card">
  <h2>Recently updated</h2>
  <table class="compact">
    <thead><tr><th>Page</th><th>Owner</th><th>Updated</th></tr></thead>
    <tbody>
      <tr><td><a href="/?page=runbook">Runbook</a></td><td>ops</td><td class="muted">2026-11-02</td></tr>
      <tr><td><a href="/?page=changelog">Changelog</a></td><td>platform</td><td class="muted">2026-11-02</td></tr>
    </tbody>
  </table>
</div>
<?php rf_page_end('open-book v3.2 · internal only'); ?>
