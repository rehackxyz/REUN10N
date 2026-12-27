<?php
declare(strict_types=1);

/** A note the operator wrote. */
class Note
{
    public string $title = '';
    public string $body = '';
}

/** A saved draft: the snapshot is kept verbatim so a draft can be restored. */
class Draft
{
    public string $title = 'restored draft';
    public $raw = '';

    public function __wakeup(): void
    {
        // the snapshot is stored in the same format we serialise in
        if (is_string($this->raw)) {
            $this->raw = @unserialize($this->raw);
        }
    }
}

/** The note cache: every theme write lands in the public cache directory. */
class Cache
{
    public static string $dir = '/var/www/html/cache';

    public static function put(string $name, string $data): void
    {
        $path = self::$dir . '/' . basename($name);
        @file_put_contents($path, $data);
    }
}

/** A display theme, flushed to the cache when the request ends. */
class Theme
{
    public string $name = 'default.css';
    public string $css = '';
    public string $accent = '#ffffff';

    public function __destruct()
    {
        Cache::put($this->name, $this->css);
    }
}
