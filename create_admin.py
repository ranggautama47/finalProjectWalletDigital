from core import models
from core.helpers import hash_password

username = "admin"
email = "admin@email.com"
password = "admin123"

# cek apakah admin sudah ada
existing = models.get_user_by_username(username)

if existing:
    print("Admin already exists!")
else:
    password_hash = hash_password(password)
    user_id = models.create_user(username, email, password_hash)
    models.set_role(user_id, "admin")
    print("Admin created successfully!")
