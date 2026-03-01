from flask import Flask, flash, redirect, render_template, request, session
from flask_session import Session

import math
from core import models
from core.helpers import hash_password, verify_password, login_required, admin_required
from core.services import (
    weekly_summary,
    monthly_summary,
    create_qr_payment,
    process_qr_payment,
    expire_pending_qr
)

# Configure application
app = Flask(__name__)

# Configure session
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# =========================
# route
# =========================
@app.route("/")
def index():
    if "user_id" not in session:
        return redirect("/login")

    user = models.get_user_by_id(session["user_id"])[0]

    if user["role"] == "admin":
        return redirect("/admin")
    else:
        return redirect("/dashboard")

# =========================
# dashboard
# =========================
@app.route("/dashboard")
@login_required
def dashboard():

    user = models.get_user_by_id(session["user_id"])[0]
    wallet = models.get_wallet(session["user_id"])[0]

    weekly = weekly_summary(wallet["id"])
    monthly = monthly_summary(wallet["id"])

    return render_template(
        "dashboard.html",
        user=user,
        wallet=wallet,
        weekly=weekly,
        monthly=monthly
    )

# ===============================
# REGISTER
# ===============================
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":

        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")
        confirmation = request.form.get("confirmation")

        if not username or not email or not password:
            flash("All fields required")
            return redirect("/register")

        if password != confirmation:
            flash("Passwords do not match")
            return redirect("/register")

        password_hash = hash_password(password)

        try:
            user_id = models.create_user(username, email, password_hash)
        except:
            flash("Username or email already exists")
            return redirect("/register")

        models.create_wallet(user_id)

        session["user_id"] = user_id
        flash("Registered successfully!")
        return redirect("/dashboard")

    return render_template("register.html")


# ===============================
# LOGIN
# ===============================
@app.route("/login", methods=["GET", "POST"])
def login():

    session.clear()

    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")

        rows = models.get_user_by_username(username)

        # Cek user ada & password benar
        if len(rows) != 1 or not verify_password(password, rows[0]["password_hash"]):
            flash("Invalid username or password")
            return redirect("/login")

        #  CEK STATUS USER DI SINI
        if rows[0]["status"] != "active":
            flash("Account suspended")
            return redirect("/login")

        session["user_id"] = rows[0]["id"]

        if rows[0]["role"] == "admin":
            return redirect("/admin")
        else:
             return redirect("/dashboard")

    return render_template("login.html")

# ===========================
# admin
# ============================
@app.route("/admin/promote/<int:user_id>")
@admin_required
def promote(user_id):
    models.set_role(user_id, "admin")
    flash("User promoted to admin")
    return redirect("/admin")



@app.route("/admin")
@admin_required
def admin_dashboard():

    users = models.get_all_users()
    transactions = models.get_all_transactions()

    return render_template(
        "admin_dashboard.html",
        users=users,
        transactions=transactions
    )

@app.route("/admin/suspend/<int:user_id>")
@admin_required
def suspend(user_id):

    target_user = models.get_user_by_id(user_id)[0]

    # ❌ Tidak boleh suspend admin
    if target_user["role"] == "admin":
        flash("Cannot suspend another admin")
        return redirect("/admin")

    # ❌ Tidak boleh suspend diri sendiri
    if user_id == session["user_id"]:
        flash("You cannot suspend yourself")
        return redirect("/admin")

    models.suspend_user(user_id)
    flash("User suspended")
    return redirect("/admin")

@app.route("/admin/reset/<int:wallet_id>")
@admin_required
def reset(wallet_id):

    models.reset_balance(wallet_id)
    flash("Balance reset")
    return redirect("/admin")

@app.route("/debug_wallets")
def debug_wallets():
    return str(models.get_wallet(session["user_id"]))

# ===========================
# Top Up
# ============================
@app.route("/topup", methods=["GET", "POST"])
@login_required
def topup():
    if request.method == "POST":
        amount = request.form.get("amount")
        if not amount or int(amount) < 10000:
            flash("Minimum top up Rp 10.000", "error")
            return redirect("/topup")

        models.top_up(session["user_id"], int(amount))
        flash("Top up berhasil!", "success")
        return redirect("/dashboard")

    # GET - kirim balance ke template
    wallet_data = models.get_wallet(session["user_id"])
    balance = wallet_data[0]["balance"] if wallet_data else 0
    return render_template("topup.html", balance=balance)

# ===========================
# pay
# ============================
@app.route("/pay", methods=["GET", "POST"])
@login_required
def pay():

     # Ambil wallet via models
    wallet_data = models.get_wallet(session["user_id"])


    # Kalau tidak ada wallet, set balance 0
    if wallet_data:
        wallet = wallet_data[0]
    else:
        wallet = {"balance": 0}

    # =====================
    # GET → tampilkan form
    # =====================
    if request.method == "GET":
        return render_template("pay.html", wallet=wallet)

    # =====================
    # POST → proses bayar
    # =====================
    try:
        amount = int(request.form.get("amount"))
    except:
        flash("Invalid amount")
        return redirect("/pay")

    category = request.form.get("category")
    description = request.form.get("description")

    if amount <= 0:
        flash("Invalid amount")
        return redirect("/pay")


    success, message, qr_token = create_qr_payment(
        user_id=session["user_id"],
        amount=amount,
        category=category,
        description=description
    )

    print("CREATE QR RESULT:", success, message, qr_token)

    if not success:
        flash(message)
        return redirect("/pay")

    return render_template(
    "show_qr.html",
    qr_image=qr_token,
    amount=amount,
    category=category,
    description=description
)


@app.route("/process_qr/<qr_token>", methods=["POST"])
@login_required
def process_qr(qr_token):

    print("PROCESS QR ROUTE CALLED")
    print("TOKEN:", qr_token)

    success, message = process_qr_payment(qr_token)

    if not success:
        flash(message)
        return redirect("/dashboard")

    flash("Payment success")
    return redirect("/history")



# ===============================
# history
# ===============================
@app.route("/history")
@login_required
def history():

    # Auto clean expired QR
    expire_pending_qr()

    wallet = models.get_wallet(session["user_id"])[0]

    keyword = request.args.get("search")
    page = request.args.get("page", 1, type=int)

    per_page = 10
    offset = (page - 1) * per_page

    # ===============================
    # Jika ada search
    # ===============================
    if keyword:

        # Total data search
        total = models.count_search_transactions(wallet["id"], keyword)

        transactions = models.search_transactions_paginated(
            wallet["id"], keyword, per_page, offset
        )

    else:

        # Total semua transaksi
        total = models.count_transactions(wallet["id"])

        transactions = models.get_transactions_paginated(
            wallet["id"], per_page, offset
        )

    total_pages = math.ceil(total / per_page)

    return render_template(
        "history.html",
        transactions=transactions,
        page=page,
        total_pages=total_pages,
        keyword=keyword
    )

# ===============================
# transfer
# ===============================
@app.route("/transfer", methods=["GET", "POST"])
@login_required
def transfer():
    if request.method == "POST":
        username = request.form.get("username")
        amount = int(request.form.get("amount"))

        result = models.transfer(session["user_id"], username, amount)

        if result == "USER_NOT_FOUND":
            flash("User not found")
        elif result == "INSUFFICIENT_BALANCE":
            flash("Insufficient balance")
        else:
            flash("Transfer successful")

        return redirect("/dashboard")

    # GET - kirim balance dan semua user ke template
    wallet_data = models.get_wallet(session["user_id"])
    balance = wallet_data[0]["balance"] if wallet_data else 0

    # Ambil semua user kecuali diri sendiri untuk search
    all_users = models.get_all_users_for_transfer(session["user_id"])

    return render_template("transfer.html", balance=balance, users=all_users)

# ===============================
# LOGOUT
# ===============================
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


# ===============================
# RUN
# ===============================
if __name__ == "__main__":
    app.run(debug=True)
