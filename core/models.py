from cs50 import SQL

db = SQL("sqlite:///instance/fino.db")

# =========================
# ADMIN FUNCTIONS
# =========================

def get_all_users():
    return db.execute("""
        SELECT
            users.*,
            wallets.id AS wallet_id,
            wallets.balance
        FROM users
        LEFT JOIN wallets
            ON users.id = wallets.user_id
        ORDER BY users.created_at DESC
    """)


def get_all_transactions():
    return db.execute("""
        SELECT transactions.*, users.username
        FROM transactions
        JOIN wallets ON transactions.wallet_id = wallets.id
        JOIN users ON wallets.user_id = users.id
        ORDER BY transactions.created_at DESC
    """)


def suspend_user(user_id):
    db.execute("UPDATE users SET status='suspended' WHERE id=?", user_id)


def reset_balance(wallet_id):
    db.execute("UPDATE wallets SET balance=0 WHERE id=?", wallet_id)

# =========================
# USER FUNCTIONS
# =========================

def create_user(username, email, password_hash):
    return db.execute("""
        INSERT INTO users (username, email, password_hash, role, created_at)
        VALUES (?, ?, ?, 'user', datetime('now'))
    """, username, email, password_hash)


def get_user_by_username(username):
    return db.execute("SELECT * FROM users WHERE username = ?", username)


def get_user_by_id(user_id):
    return db.execute("SELECT * FROM users WHERE id = ?", user_id)

def set_role(user_id, role):
    db.execute(
        "UPDATE users SET role = ? WHERE id = ?",
        role,
        user_id
    )

# =========================
# hadle search
# =========================
def search_transactions(wallet_id, keyword):
    return db.execute("""
        SELECT * FROM transactions
        WHERE wallet_id = ?
        AND (
            category LIKE ?
            OR description LIKE ?
        )
        ORDER BY created_at DESC
    """, wallet_id, f"%{keyword}%", f"%{keyword}%")

# =========================
# TOP UP
# =========================

def top_up(user_id, amount):

    wallet_data = get_wallet(user_id)

    if not wallet_data:
        create_wallet(user_id)
        wallet_data = get_wallet(user_id)

    wallet = wallet_data[0]

    new_balance = wallet["balance"] + amount

    update_balance(wallet["id"], new_balance)

    insert_transaction(
        wallet_id=wallet["id"],
        type="income",
        category="TOP UP",
        amount=amount,
        description="Top up balance"
    )

# =========================
# WALLET FUNCTIONS
# =========================

def create_wallet(user_id):
    db.execute("INSERT INTO wallets (user_id, balance) VALUES (?, 0)", user_id)


def get_wallet(user_id):
     return db.execute("SELECT * FROM wallets WHERE user_id = ?", user_id)


def update_balance(wallet_id, new_balance):
    db.execute("""
        UPDATE wallets
        SET balance = ?
        WHERE id = ?
    """, new_balance, wallet_id)


# =========================
# TRANSACTION FUNCTIONS
# =========================

def insert_transaction(wallet_id, type, category, amount, description):
    db.execute("""
        INSERT INTO transactions
        (wallet_id, type, category, amount, description, status, created_at)
        VALUES (?, ?, ?, ?, ?, 'success', datetime('now', '+7 hours'))
    """, wallet_id, type, category, amount, description)


def get_transactions(wallet_id):
    return db.execute("""
        SELECT * FROM transactions
        WHERE wallet_id = ?
        ORDER BY created_at DESC
    """, wallet_id)


# =========================
# QRIS PAYMENT
# =========================

def pay_qris(user_id, amount, category, description):

    wallet_data = get_wallet(user_id)

    if not wallet_data:
        return False   # atau bisa create_wallet(user_id)

    wallet = wallet_data[0]

    if wallet["balance"] < amount:
        return False

    new_balance = wallet["balance"] - amount

    update_balance(wallet["id"], new_balance)

    insert_transaction(
        wallet_id=wallet["id"],
        type="expense",
        category=category,
        amount=amount,
        description=description
    )

    return True

# =========================
# TRANSFER
# =========================

def transfer(sender_id, receiver_username, amount):

    try:
        db.execute("BEGIN")

        receiver = get_user_by_username(receiver_username)

        if len(receiver) != 1:
            db.execute("ROLLBACK")
            return "USER_NOT_FOUND"

        sender_wallet = get_wallet(sender_id)[0]
        receiver_wallet = get_wallet(receiver[0]["id"])[0]

        if sender_wallet["balance"] < amount:
            db.execute("ROLLBACK")
            return "INSUFFICIENT_BALANCE"

        # Kurangi sender
        db.execute(
            "UPDATE wallets SET balance = balance - ? WHERE id = ?",
            amount, sender_wallet["id"]
        )

        # Tambah receiver
        db.execute(
            "UPDATE wallets SET balance = balance + ? WHERE id = ?",
            amount, receiver_wallet["id"]
        )

        # Insert transaksi
        insert_transaction(sender_wallet["id"], "expense", "transfer", amount, f"Transfer to {receiver_username}")
        insert_transaction(receiver_wallet["id"], "income", "transfer", amount, f"Transfer from {sender_id}")

        db.execute("COMMIT")
        return "SUCCESS"

    except:
        db.execute("ROLLBACK")
        return "SYSTEM_ERROR"

def get_all_users_for_transfer(current_user_id):
    return db.execute("""
        SELECT users.id, users.username
        FROM users
        JOIN wallets ON users.id = wallets.user_id
        WHERE users.id != ?
        AND users.status = 'active'
        ORDER BY users.username ASC
    """, current_user_id)

# =========================
# pagination
# =========================
def count_transactions(wallet_id):
    result = db.execute("""
        SELECT COUNT(*) as total
        FROM transactions
        WHERE wallet_id = ?
    """, wallet_id)

    return result[0]["total"]

def get_transactions_paginated(wallet_id, limit, offset):
    return db.execute("""
        SELECT * FROM transactions
        WHERE wallet_id = ?
        ORDER BY created_at DESC
        LIMIT ? OFFSET ?
    """, wallet_id, limit, offset)

def count_search_transactions(wallet_id, keyword):
    result = db.execute("""
        SELECT COUNT(*) as total
        FROM transactions
        WHERE wallet_id = ?
        AND (
            category LIKE ?
            OR description LIKE ?
        )
    """, wallet_id, f"%{keyword}%", f"%{keyword}%")

    return result[0]["total"]

def search_transactions_paginated(wallet_id, keyword, limit, offset):
    return db.execute("""
        SELECT * FROM transactions
        WHERE wallet_id = ?
        AND (
            category LIKE ?
            OR description LIKE ?
        )
        ORDER BY created_at DESC
        LIMIT ? OFFSET ?
    """, wallet_id, f"%{keyword}%", f"%{keyword}%", limit, offset)
