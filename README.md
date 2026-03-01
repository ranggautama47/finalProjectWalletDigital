# 💳 Fino Digital Wallet

Fino Digital Wallet is a full-stack fintech simulation web application built with Python, Flask, and SQLite.

This project replicates the core logic behind modern digital payment platforms such as GoPay, OVO, or PayPal — focusing on backend architecture, transaction integrity, QR payment logic, and role-based access control.

# 🚀 Live Features
## 🔐 1. Authentication System

User Registration

Secure Login (hashed passwords using Werkzeug)

Session-based authentication

Role-based access (User / Admin)

Each registered user automatically gets a personal wallet.

## 💼 2. Wallet System

One-to-one relationship (1 user = 1 wallet)

Real-time balance updates

All balance changes recorded as transactions

Financial traceability ensured

## 📲 3. QR Payment System (Core Feature)

Users can generate QR codes containing:

Unique UUID token

Payment amount

Expiration timestamp (5 minutes)

Status lifecycle (pending / success / failed)

QR Flow:

User generates QR → stored in qr_codes

QR marked as pending

When payment is processed:

Validate existence

Check expiration

Check sufficient balance

If valid:

Deduct balance

Update transaction

Mark QR as success

If expired/invalid:

Mark QR as failed

This simulates real fintech QRIS logic.

## 📊 4. Transaction System

All financial activities are recorded in transactions.

Types include:

TOPUP

PAYMENT_OUT

PAYMENT_IN

TRANSFER_OUT

TRANSFER_IN

ADMIN_ADJUSTMENT

Each transaction stores:

Wallet reference

Amount

Status

Reference ID

Timestamp

Ensuring audit trail and transparency.

## 🔁 5. Transfer System

Users can transfer balance to other users by username.

System ensures:

Receiver validation

Sufficient balance check

Atomic database transactions (BEGIN / COMMIT / ROLLBACK)

Double transaction records (sender & receiver)

Prevents partial updates.

## 🛠 6. Admin Panel

Admins can:

View all users

Monitor wallets

View all transactions

Adjust balances

Freeze accounts

Implemented using Role-Based Access Control (RBAC).
```
🗂 Project Structure
fino-digital-wallet/
│
├── app.py
├── create_admin.py
├── init_db.py
├── fino.sql
├── README.md
│
├── instance/
│   └── fino.db
│
├── core/
│   ├── __init__.py
│   ├── models.py
│   ├── services.py
│   └── helpers.py
│
├── templates/
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── admin_dashboard.html
│   ├── pay.html
│   ├── show_qr.html
│   ├── history.html
│   ├── transfer.html
│   └── topup.html
│
├── static/
│   ├── css/
│   ├── js/
│   ├── images/
│   └── qrcodes/
│
└── screenshot/
    ├── login.png
    ├── register.png
    ├── dashboard_user.png
    ├── dashboard_admin.png
    ├── qris_payment.png
    ├── show_qris.png
    ├── history.png
    └── transfer.png
```
# 🧠 Architecture Design
Separation of Concerns

app.py → Route & request handling

models.py → Database queries

services.py → Business logic

helpers.py → Utilities & decorators

Database Relationships
users → wallets → transactions
wallets → qr_codes

Design Decisions:

One wallet per user (UNIQUE)

UUID for QR token

Status lifecycle tracking

Expiration stored in DB

Reference ID for traceability

# 🖥 Technology Stack
Backend

Python 3

Flask

Flask-Session

Werkzeug

Database

SQLite

Frontend

HTML5

CSS3

JavaScript

Font Awesome

Google Fonts

Libraries

qrcode

uuid

datetime

## 📸 Application Preview

---

## 🔐 Login Page
![Login](screenshot/login.png)

---

## 📝 Register Page
![Register](screenshot/register.png)

---

## 👤 User Dashboard
![User Dashboard](screenshot/dashboard_user.png)

---

## 🛠 Admin Dashboard
| Admin Dashboard |
| :---: |
| ![Admin Dashboard 1](screenshot/dashboard_admin.png) |
| ![Admin Dashboard 2](screenshot/dashboard_admin2.png) |

---

## 📥 Top Up
![Top Up](screenshot/topup.png)

---

## 💳 QR Payment Creation
![QR Payment](screenshot/qris_payment.png)

---

## 📲 Show QR Code
| Screenshot 1 | Screenshot 2 |
| :---: | :---: |
| ![Show QR 1](screenshot/show_qris.png) | ![Show QR 2](screenshot/show_qris2.png) |

---

## 🔁 Transfer Balance
![Transfer](screenshot/transfer.png)

---

## 📜 Transaction History
![History](screenshot/history.png)

---

# ⚙️ Installation Guide
```
1️⃣ Clone Repository
git clone https://github.com/yourusername/fino-digital-wallet.git
cd fino-digital-wallet
2️⃣ Install Dependencies
pip install flask flask-session qrcode
3️⃣ Initialize Database
python init_db.py
4️⃣ Create Admin (Optional)
python create_admin.py
5️⃣ Run Application
flask run
```
# 🔮 Future Improvements
```
Real QRIS API integration

Payment gateway integration

Email verification

Two-factor authentication

JWT authentication

REST API support

PDF transaction export

Cloud deployment (Render / Railway / VPS)
```
# 🎓 Educational Purpose

This project was built as a final project for CS50 and focuses heavily on:

Backend logic

Financial transaction integrity

Database normalization

Security practices

Clean architecture design

# 📌 Conclusion

Fino Digital Wallet demonstrates how a digital wallet system works internally — from authentication to QR-based transactions — using structured backend architecture and relational database design.

It simulates realistic fintech behavior while maintaining clean code organization and scalable design principles.