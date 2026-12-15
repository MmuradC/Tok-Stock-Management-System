<?php
require_once __DIR__ . '/auth_check.php';

use TokStock\AuthService;
use TokStock\Database;

$db     = Database::getConnection();
$userId = $currentUser['id'];

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    header('Location: orders.php');
    exit;
}

AuthService::requireCsrf();
$action = $_POST['action'] ?? '';

if ($action === 'create') {
    $customerName  = trim($_POST['customer_name'] ?? '');
    $customerEmail = trim($_POST['customer_email'] ?? '') ?: null;
    $notes         = trim($_POST['notes'] ?? '') ?: null;

    if ($customerName === '') {
        header('Location: orders.php?error=' . urlencode('Customer name is required.'));
        exit;
    }
    if ($customerEmail !== null && !filter_var($customerEmail, FILTER_VALIDATE_EMAIL)) {
        header('Location: orders.php?error=' . urlencode('Customer email is invalid.'));
        exit;
    }

    $productIds = $_POST['product_id'] ?? [];
    $quantities = $_POST['quantity']   ?? [];
    if (!is_array($productIds) || !is_array($quantities)) {
        header('Location: orders.php?error=' . urlencode('Invalid order items.'));
        exit;
    }

    $items = [];
    foreach ($productIds as $i => $pid) {
        $pid = (int)$pid;
        $qty = (int)($quantities[$i] ?? 0);
        if ($pid > 0) {
            if ($qty < 1) {
                header('Location: orders.php?error=' . urlencode('Quantities must be positive.'));
                exit;
            }
            $items[] = ['product_id' => $pid, 'quantity' => $qty];
        }
    }
    if (empty($items)) {
        header('Location: orders.php?error=' . urlencode('Add at least one product to the order.'));
        exit;
    }

    try {
        if (AuthService::isSystemAdmin() && !empty($_POST['company_id'])) {
            $orderCompanyId = (int)$_POST['company_id'];
        } else {
            $orderCompanyId = $companyId;
        }
        if (!$orderCompanyId) {
            throw new \RuntimeException('Could not determine company for this order.');
        }

        $db->beginTransaction();

        $productStmt = $db->prepare(
            "SELECT price_sale, stock_quantity
             FROM products
             WHERE id = :pid AND company_id = :cid
             FOR UPDATE"
        );
        $total = 0.0;
        foreach ($items as &$item) {
            $productStmt->execute([
                ':pid' => $item['product_id'],
                ':cid' => $orderCompanyId,
            ]);
            $product = $productStmt->fetch();
            if (!$product) {
                throw new \RuntimeException('Product is not available in the selected company.');
            }
            if ((int)$product['stock_quantity'] < $item['quantity']) {
                throw new \RuntimeException('Insufficient stock for product #' . $item['product_id'] . '.');
            }
            $price = (float)$product['price_sale'];
            $item['price_at_sale'] = $price;
            $total += $price * $item['quantity'];
        }
        unset($item);

        $stmt = $db->prepare(
            "INSERT INTO orders (company_id, customer_name, customer_email, status, total_amount, notes, created_by)
             VALUES (:cid, :name, :email, 'pending', :total, :notes, :uid)"
        );
        $stmt->execute([
            ':cid'   => $orderCompanyId,
            ':name'  => $customerName,
            ':email' => $customerEmail,
            ':total' => $total,
            ':notes' => $notes,
            ':uid'   => $userId,
        ]);
        $orderId = (int)$db->lastInsertId();

        $itemStmt = $db->prepare(
            "INSERT INTO order_items (order_id, product_id, quantity, price_at_sale)
             VALUES (:oid, :pid, :qty, :price)"
        );
        $stockStmt = $db->prepare(
            "UPDATE products
             SET stock_quantity = stock_quantity - :qty
             WHERE id = :pid AND company_id = :cid AND stock_quantity >= :qty"
        );
        $logStmt = $db->prepare(
            "INSERT INTO stock_logs (company_id, product_id, change_amount, action_type, user_id, notes)
             VALUES (:cid, :pid, :qty, 'OUT', :uid, :notes)"
        );

        foreach ($items as $item) {
            $itemStmt->execute([
                ':oid'   => $orderId,
                ':pid'   => $item['product_id'],
                ':qty'   => $item['quantity'],
                ':price' => $item['price_at_sale'],
            ]);
            $stockStmt->execute([
                ':qty' => $item['quantity'],
                ':pid' => $item['product_id'],
                ':cid' => $orderCompanyId,
            ]);
            if ($stockStmt->rowCount() !== 1) {
                throw new \RuntimeException('Stock changed while creating the order. Try again.');
            }
            $logStmt->execute([
                ':cid'   => $orderCompanyId,
                ':pid'   => $item['product_id'],
                ':qty'   => $item['quantity'],
                ':uid'   => $userId,
                ':notes' => 'Order #' . $orderId,
            ]);
        }

        $db->commit();
        header('Location: orders.php?msg=created');
        exit;
    } catch (\PDOException $e) {
        if ($db->inTransaction()) {
            $db->rollBack();
        }
        error_log('Order creation failed: ' . $e->getMessage());
        header('Location: orders.php?error=' . urlencode('Database error while creating the order.'));
        exit;
    } catch (\Exception $e) {
        if ($db->inTransaction()) {
            $db->rollBack();
        }
        header('Location: orders.php?error=' . urlencode($e->getMessage()));
        exit;
    }
}

if ($action === 'update_status' || $action === 'delete') {
    AuthService::requireRole('system_admin', 'company_admin');
}

if ($action === 'update_status') {
    $id     = (int)($_POST['id'] ?? 0);
    $status = $_POST['status'] ?? '';

    if ($id <= 0 || !in_array($status, ['pending', 'completed', 'cancelled'], true)) {
        header('Location: orders.php');
        exit;
    }

    try {
        $sql = $companyId
            ? "UPDATE orders SET status = :status WHERE id = :id AND company_id = :cid"
            : "UPDATE orders SET status = :status WHERE id = :id";
        $stmt = $db->prepare($sql);
        $params = [':status' => $status, ':id' => $id];
        if ($companyId) {
            $params[':cid'] = $companyId;
        }
        $stmt->execute($params);
        header('Location: orders.php?msg=updated');
        exit;
    } catch (\Exception $e) {
        header('Location: orders.php?error=' . urlencode('Could not update order status.'));
        exit;
    }
}

if ($action === 'delete') {
    $id = (int)($_POST['id'] ?? 0);
    if ($id <= 0) {
        header('Location: orders.php');
        exit;
    }

    try {
        $sql = $companyId
            ? "DELETE FROM orders WHERE id = :id AND company_id = :cid"
            : "DELETE FROM orders WHERE id = :id";
        $stmt = $db->prepare($sql);
        $params = [':id' => $id];
        if ($companyId) {
            $params[':cid'] = $companyId;
        }
        $stmt->execute($params);
        header('Location: orders.php?msg=deleted');
        exit;
    } catch (\Exception $e) {
        header('Location: orders.php?error=' . urlencode('Could not delete the order.'));
        exit;
    }
}

header('Location: orders.php');
exit;
