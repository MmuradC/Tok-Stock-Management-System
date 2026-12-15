<?php
namespace TokStock;

use PDO;
use PDOException;

class Database {
    private static ?PDO $instance = null;

    public static function getConnection(): PDO {
        if (self::$instance === null) {
            $host    = getenv('DB_HOST')     ?: 'mariadb';
            $db      = getenv('DB_NAME')     ?: 'tok_stock_db';
            $user    = getenv('DB_USER')     ?: 'tok_admin';
            $pass    = getenv('DB_PASSWORD');
            $charset = 'utf8mb4';
            if ($pass === false || $pass === '') {
                throw new \RuntimeException('DB_PASSWORD is not set. Configure .env before starting the app.');
            }

            $dsn = "mysql:host=$host;dbname=$db;charset=$charset";
            $options = [
                PDO::ATTR_ERRMODE            => PDO::ERRMODE_EXCEPTION,
                PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
                PDO::ATTR_EMULATE_PREPARES   => false,
            ];

            try {
                self::$instance = new PDO($dsn, $user, $pass, $options);
            } catch (PDOException $e) {
                error_log('Database connection failed: ' . $e->getMessage());
                throw new \RuntimeException('Database connection failed. Check DB_HOST, DB_NAME, DB_USER and DB_PASSWORD.');
            }
        }

        return self::$instance;
    }
}
