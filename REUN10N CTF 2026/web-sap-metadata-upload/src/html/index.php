<?php
/* Visual Composer console — the admin surface. */
declare(strict_types=1);
require __DIR__ . '/ui/shell.php';

rf_page_start([
    'title' => 'Visual Composer', 'brand' => 'NetWeaver', 'sub' => 'development server',
    'mark' => 'NW', 'nav' => [['Console', '/'], ['Deployments', '/?view=deploys']],
    'active' => '/', 'right' => '<span class="badge ok">7.50 SP12</span>', 'toggle' => false,
]);
?>
<div class="page-head">
  <h1>Development server</h1>
  <p>Component deployment console · system NW1</p>
</div>

<div class="alert warn"><span>!</span><div>
  The Metadata Uploader is used by the design-time toolchain. It accepts model
  metadata without a session so that build agents can publish before SSO is up.
</div></div>

<div class="grid">
  <div class="card">
    <h2>Metadata uploader</h2>
    <table class="compact">
      <thead><tr><th>Field</th><th>Value</th></tr></thead>
      <tbody>
        <tr><td class="mono">endpoint</td><td class="mono">/developmentserver/metadatauploader</td></tr>
        <tr><td class="mono">method</td><td>POST multipart/form-data</td></tr>
        <tr><td class="mono">CLIENT</td><td class="mono">1</td></tr>
        <tr><td class="mono">OVERWRITE</td><td class="mono">true</td></tr>
        <tr><td class="mono">FILENAME</td><td>stored under the upload root</td></tr>
      </tbody>
    </table>
    <p class="hint">Build agents post here; the design-time tool then picks the files up.</p>
  </div>
  <div class="card">
    <h2>System</h2>
    <dl class="kv">
      <dt>Upload root</dt><dd class="mono">/var/www/data/uploads</dd>
      <dt>Document root</dt><dd class="mono">/var/www/html</dd>
      <dt>Build agent</dt><dd><span class="badge ok">connected</span></dd>
    </dl>
  </div>
</div>
<?php rf_page_end('NetWeaver Visual Composer · internal'); ?>
