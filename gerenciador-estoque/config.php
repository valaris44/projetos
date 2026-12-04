<?php

declare(strict_types=1);

$host = getenv('ESTOQUE_DB_HOST') ?: '127.0.0.1';
$banco = getenv('ESTOQUE_DB_NOME') ?: 'estoque_simples';
$usuario = getenv('ESTOQUE_DB_USUARIO') ?: 'root';
$senha = getenv('ESTOQUE_DB_SENHA') ?: '';

$pdo = new PDO(
    "mysql:host={$host};dbname={$banco};charset=utf8mb4",
    $usuario,
    $senha,
    [
        PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
        PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
        PDO::ATTR_EMULATE_PREPARES => false,
    ]
);

return $pdo;
