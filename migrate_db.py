import sqlite3
from pathlib import Path
from datetime import datetime

from crypto_utils import (
    encrypt_data,
    decrypt_data,
    generate_email_index
)

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "database" / "securedata.db"

BACKUP_PATH = BASE_DIR / "database" / (
    "securedata_before_encryption_"
    + datetime.now().strftime("%Y%m%d_%H%M%S")
    + ".db"
)


def migrate_database():
    if not DB_PATH.is_file():
        raise FileNotFoundError("Database tidak ditemukan.")

    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row

    try:
        columns = {
            row["name"]
            for row in db.execute(
                "PRAGMA table_info(users)"
            ).fetchall()
        }

        required = {
            "id", "name", "email", "phone",
            "password_hash", "role"
        }

        if not required.issubset(columns):
            raise RuntimeError("Struktur database tidak sesuai.")

        # Mencegah migrasi atau enkripsi ganda
        if "email_index" in columns:
            print("Migrasi dihentikan: email_index sudah tersedia.")
            return

        # Backup database
        with sqlite3.connect(BACKUP_PATH) as backup:
            db.backup(backup)

        print("Backup database berhasil.")

        db.execute("PRAGMA secure_delete = ON")
        db.execute("BEGIN IMMEDIATE")

        users = db.execute("""
            SELECT id, name, email, phone
            FROM users
        """).fetchall()

        # Menambahkan kolom blind index
        db.execute("""
            ALTER TABLE users
            ADD COLUMN email_index TEXT
        """)

        for user in users:
            encrypted_name = encrypt_data(user["name"])
            encrypted_email = encrypt_data(user["email"])
            encrypted_phone = encrypt_data(user["phone"])

            email_index = generate_email_index(user["email"])

            # Verifikasi hasil enkripsi
            if (
                decrypt_data(encrypted_name) != user["name"]
                or decrypt_data(encrypted_email) != user["email"]
                or decrypt_data(encrypted_phone) != user["phone"]
            ):
                raise RuntimeError("Verifikasi enkripsi gagal.")

            db.execute("""
                UPDATE users
                SET name = ?,
                    email = ?,
                    phone = ?,
                    email_index = ?
                WHERE id = ?
            """, (
                encrypted_name,
                encrypted_email,
                encrypted_phone,
                email_index,
                user["id"]
            ))

            print(f"User ID {user['id']} : PASS")

        # Mencegah duplikasi email
        db.execute("""
            CREATE UNIQUE INDEX idx_users_email_index
            ON users(email_index)
        """)

        db.commit()

        print("=" * 60)
        print("Migrasi database berhasil.")
        print("Total pengguna :", len(users))
        print("Total field terenkripsi :", len(users) * 3)
        print("Status : PASS")

    except Exception as error:
        db.rollback()
        print("Migrasi gagal:", error)
        raise

    finally:
        db.close()


if __name__ == "__main__":
    migrate_database()