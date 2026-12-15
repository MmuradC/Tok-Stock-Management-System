<?php
require_once __DIR__ . '/../dashboard/src/Database.php';

putenv('DB_PASSWORD=');
try {
    TokStock\Database::getConnection();
    echo 'unexpected_connection';
} catch (RuntimeException $error) {
    echo str_contains($error->getMessage(), 'DB_PASSWORD') ? 'ok' : 'wrong_error';
}
