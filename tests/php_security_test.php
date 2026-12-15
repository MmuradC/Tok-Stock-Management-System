<?php
require_once __DIR__ . '/../dashboard/src/AuthService.php';

use TokStock\AuthService;

AuthService::startSession();
$token = AuthService::csrfToken();
$cookie = session_get_cookie_params();
$_POST['csrf_token'] = $token;
AuthService::requireCsrf();

echo json_encode([
    'token_length' => strlen($token),
    'httponly'     => (bool)($cookie['httponly'] ?? false),
    'samesite'     => $cookie['samesite'] ?? '',
]);
