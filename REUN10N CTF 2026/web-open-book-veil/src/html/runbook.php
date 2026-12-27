<div class="page-head"><h1>Runbook</h1><p>Where the appliance keeps its pieces.</p></div>

<div class="card">
  <h2>Layout</h2>
  <dl class="kv">
    <dt>Handbook</dt><dd><code>/var/www/html</code></dd>
    <dt>Field notes</dt><dd><code>/var/www/notes</code> — written by the console</dd>
    <dt>Platform secret</dt><dd><code>/var/www/private/flag</code> — bare value, appliance-owned</dd>
  </dl>
  <p class="hint">The router appends <code>.php</code> to whatever page name it is given,
    so the private file is not reachable through it.</p>
</div>
