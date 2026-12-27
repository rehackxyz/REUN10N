<div class="page-head"><h1>Runbook</h1><p>Deploy and rotate.</p></div>
<div class="card">
  <h2>Where things live</h2>
  <dl class="kv">
    <dt>Portal</dt><dd><code>/var/www/html</code></dd>
    <dt>Secrets</dt><dd><code>/var/www/flag.php</code> — above the document root</dd>
  </dl>
  <p class="hint">The health endpoint reads the secrets file directly; the portal
    never includes it.</p>
</div>
