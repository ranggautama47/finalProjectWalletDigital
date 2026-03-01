import qrcode
import os
from datetime import datetime, timedelta
import uuid
from core.models import db

# ======================
# waktu indonesia
# ======================
from datetime import timezone

WIB = timezone(timedelta(hours=7))

datetime.now(WIB)


# ======================
# Generate QR
# ======================
def create_qr_payment(user_id, amount, category, description):

    try:
        wallet = db.execute(
            "SELECT * FROM wallets WHERE user_id = ?",
            user_id
        )

        if len(wallet) != 1:
            return False, "Wallet not found", None

        wallet = wallet[0]

        qr_token = str(uuid.uuid4())

        # waktu sekarang WIB
        now = datetime.utcnow() + timedelta(hours=7)

        # expired 5 menit
        expires_at = now + timedelta(minutes=5)

        # === GENERATE QR IMAGE ===
        qr_data = f"FINO|{qr_token}|{amount}"
        qr_img = qrcode.make(qr_data)

        os.makedirs("static/qrcodes", exist_ok=True)
        qr_img.save(f"static/qrcodes/{qr_token}.png")



        # Insert transaksi pending
        db.execute("""
            INSERT INTO transactions
            (wallet_id, type, category, amount, description, status, reference_id, created_at)
            VALUES (?, 'expense', ?, ?, ?, 'pending', ?, datetime('now', '+7 hours'))
        """, wallet["id"], category, amount, description, qr_token)

        # Insert QR
        db.execute("""
            INSERT INTO qr_codes
            (wallet_id, amount, qr_token, status, expires_at)
            VALUES (?, ?, ?, 'pending', ?)
        """, wallet["id"], amount, qr_token, expires_at)

        return True, "QR created", qr_token

    except Exception as e:
        print("CREATE QR ERROR:", e)
        return False, "System error", None

# ======================
# Process QR
# ======================
def process_qr_payment(qr_token):

    try:
        qr = db.execute("""
            SELECT * FROM qr_codes
            WHERE qr_token = ?
            AND status = 'pending'
        """, qr_token)

        if len(qr) != 1:
            return False, "QR not found or already processed"

        qr = qr[0]

        now = datetime.utcnow() + timedelta(hours=7)
        expires_time = datetime.fromisoformat(qr["expires_at"])

        # cek expired
        if now > expires_time:

            db.execute("""
                UPDATE qr_codes
                SET status = 'failed'
                WHERE qr_token = ?
            """, qr_token)

            db.execute("""
                UPDATE transactions
                SET status = 'failed'
                WHERE reference_id = ?
            """, qr_token)

            return False, "QR expired"

        # CEK BALANCE DULU
        wallet_data = db.execute(
            "SELECT balance FROM wallets WHERE id = ?",
            qr["wallet_id"]
        )
        if len(wallet_data) != 1:
            return False, "Wallet not found"

        current_balance = wallet_data[0]["balance"]

        print("CURRENT BALANCE:", current_balance)
        print("QR AMOUNT:", qr["amount"])
        
        if current_balance < qr["amount"]:
            return False, "Insufficient balance"
        
        # BARU POTONG SALDO
        db.execute("""
            UPDATE wallets
            SET balance = balance - ?
            WHERE id = ?
        """, qr["amount"], qr["wallet_id"])

        # ubah status transaksi
        db.execute("""
            UPDATE transactions
            SET status = 'success'
            WHERE reference_id = ?
        """, qr_token)

        # ubah status QR
        db.execute("""
            UPDATE qr_codes
            SET status = 'success'
            WHERE qr_token = ?
        """, qr_token)

        return True, "Payment success"

    except Exception as e:
        print("QR PAYMENT ERROR:", e)
        return False, "System error"

# ======================
# Auto expire QR
# ======================
def expire_pending_qr():

    db.execute("""
        UPDATE qr_codes
        SET status = 'failed'
        WHERE status = 'pending'
        AND expires_at < datetime('now', '+7 hours')
    """)

    db.execute("""
        UPDATE transactions
        SET status = 'failed'
        WHERE status = 'pending'
        AND reference_id IN (
            SELECT qr_token FROM qr_codes WHERE status = 'failed'
        )
    """)

# ==================
# Weekly Summary
# ================
def weekly_summary(wallet_id):

    result = db.execute("""
        SELECT type, SUM(amount) as total
        FROM transactions
        WHERE wallet_id = ?
        AND created_at >= datetime('now', '-7 days')
        GROUP BY type
    """, wallet_id)

    summary = {
        "income": 0,
        "expense": 0
    }

    for row in result:
        if row["type"] in ["income", "transfer_in"]:
            summary["income"] += row["total"]
        elif row["type"] in ["expense", "transfer_out"]:
            summary["expense"] += row["total"]

    return summary

# ==================
# Monthly Summary
# =================
def monthly_summary(wallet_id):

    result = db.execute("""
        SELECT type, SUM(amount) as total
        FROM transactions
        WHERE wallet_id = ?
        AND strftime('%Y-%m', created_at) = strftime('%Y-%m', 'now')
        GROUP BY type
    """, wallet_id)

    summary = {
        "income": 0,
        "expense": 0
    }

    for row in result:
        if row["type"] in ["income", "transfer_in"]:
            summary["income"] += row["total"]
        elif row["type"] in ["expense", "transfer_out"]:
            summary["expense"] += row["total"]

    return summary
