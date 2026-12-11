import os
import sqlite3

from functools import wraps
from flask import (
    Flask, render_template, request,
    redirect, url_for, session, flash, abort
)
from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from crypto_utils import (
    encrypt_data,
    decrypt_data,
    generate_email_index
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(
    BASE_DIR, "database", "securedata.db"
)

app = Flask(__name__)

app.secret_key = os.environ.get("SECRET_KEY")
if not app.secret_key:
    raise RuntimeError("SECRET_KEY tidak ditemukan.")

# Versi development menggunakan secured mode
APP_MODE = "secured"


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# Dekripsi field sensitif
def decrypt_user(row):
    if row is None:
        return None

    user = dict(row)

    for field in ("name", "email", "phone"):
        if field in user:
            user[field] = decrypt_data(user[field])

    return user


def init_db():
    os.makedirs(
        os.path.dirname(DB_PATH),
        exist_ok=True
    )

    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                phone TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'user',
                email_index TEXT NOT NULL
            )
        """)

        columns = {
            row["name"]
            for row in db.execute(
                "PRAGMA table_info(users)"
            ).fetchall()
        }

        if "email_index" not in columns:
            raise RuntimeError(
                "Jalankan migrate_db.py terlebih dahulu."
            )

        db.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS
            idx_users_email_index
            ON users(email_index)
        """)

        count = db.execute(
            "SELECT COUNT(*) AS n FROM users"
        ).fetchone()["n"]

        if count == 0:
            demo = [
                (
                    "Admin SecureData",
                    "admin@securedata.test",
                    "080000000001",
                    "Admin123!",
                    "admin"
                ),
                (
                    "Andi Pratama",
                    "andi@securedata.test",
                    "080000000002",
                    "User123!",
                    "user"
                ),
                (
                    "Siti Rahma",
                    "siti@securedata.test",
                    "080000000003",
                    "User123!",
                    "user"
                ),
                (
                    "Budi Santoso",
                    "budi@securedata.test",
                    "080000000004",
                    "User123!",
                    "user"
                )
            ]

            for name, email, phone, password, role in demo:
                db.execute("""
                    INSERT INTO users (
                        name, email, phone,
                        password_hash, role, email_index
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    encrypt_data(name),
                    encrypt_data(email),
                    encrypt_data(phone),
                    generate_password_hash(password),
                    role,
                    generate_email_index(email)
                ))


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash(
                "Silakan login terlebih dahulu.",
                "warning"
            )
            return redirect(url_for("login"))

        return view(*args, **kwargs)

    return wrapped


def current_user():
    if "user_id" not in session:
        return None

    with get_db() as db:
        row = db.execute("""
            SELECT id, name, email, phone, role
            FROM users
            WHERE id = ?
        """, (session["user_id"],)).fetchone()

    return decrypt_user(row)


@app.context_processor
def inject_globals():
    return {
        "logged_user": current_user(),
        "app_mode": APP_MODE
    }


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get(
            "email", ""
        ).strip().lower()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")

        if not all([name, email, phone, password]):
            flash("Semua kolom wajib diisi.", "danger")

        elif len(password) < 8:
            flash(
                "Password minimal 8 karakter.",
                "danger"
            )

        else:
            try:
                with get_db() as db:
                    db.execute("""
                        INSERT INTO users (
                            name, email, phone,
                            password_hash, email_index
                        )
                        VALUES (?, ?, ?, ?, ?)
                    """, (
                        encrypt_data(name),
                        encrypt_data(email),
                        encrypt_data(phone),
                        generate_password_hash(password),
                        generate_email_index(email)
                    ))

                flash(
                    "Akun berhasil dibuat. Silakan login.",
                    "success"
                )

                return redirect(url_for("login"))

            except sqlite3.IntegrityError:
                flash("Email sudah terdaftar.", "danger")

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get(
            "email", ""
        ).strip().lower()
        password = request.form.get("password", "")

        email_index = generate_email_index(email)

        with get_db() as db:
            user = db.execute("""
                SELECT id, name, password_hash, role
                FROM users
                WHERE email_index = ?
            """, (email_index,)).fetchone()

        if user and check_password_hash(
            user["password_hash"], password
        ):
            name = decrypt_data(user["name"])

            session.clear()
            session["user_id"] = user["id"]
            session["role"] = user["role"]

            flash(
                f"Selamat datang, {name}!",
                "success"
            )

            return redirect(url_for("dashboard"))

        flash(
            "Email atau password tidak sesuai.",
            "danger"
        )

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Kamu sudah logout.", "info")
    return redirect(url_for("index"))


@app.route("/dashboard")
@login_required
def dashboard():
    user = current_user()

    if user is None:
        abort(403)

    with get_db() as db:
        total = db.execute(
            "SELECT COUNT(*) AS n FROM users"
        ).fetchone()["n"]

        if user["role"] != "admin":
            recent = db.execute("""
                SELECT id, name, email, role
                FROM users
                WHERE id = ?
            """, (user["id"],)).fetchall()

        else:
            recent = db.execute("""
                SELECT id, name, email, role
                FROM users
                ORDER BY id DESC
                LIMIT 5
            """).fetchall()

    recent = [
        decrypt_user(row) for row in recent
    ]

    return render_template(
        "dashboard.html",
        user=user,
        total=total,
        recent=recent
    )


@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    user = current_user()

    if user is None:
        abort(403)

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()

        if not name or not phone:
            flash(
                "Nama dan nomor HP tidak boleh kosong.",
                "danger"
            )

        else:
            with get_db() as db:
                db.execute("""
                    UPDATE users
                    SET name = ?, phone = ?
                    WHERE id = ?
                """, (
                    encrypt_data(name),
                    encrypt_data(phone),
                    user["id"]
                ))

            flash(
                "Profil berhasil diperbarui.",
                "success"
            )

            return redirect(url_for("profile"))

    return render_template(
        "profile.html",
        user=user
    )


@app.route("/users")
@login_required
def users():
    user = current_user()

    if user is None:
        abort(403)

    with get_db() as db:
        if user["role"] != "admin":
            rows = db.execute("""
                SELECT id, name, email, role
                FROM users
                WHERE id = ?
            """, (user["id"],)).fetchall()

        else:
            rows = db.execute("""
                SELECT id, name, email, role
                FROM users
                ORDER BY id
            """).fetchall()

    rows = [
        decrypt_user(row) for row in rows
    ]

    return render_template(
        "users.html",
        users=rows
    )


@app.route("/user/<int:user_id>")
@login_required
def user_detail(user_id):
    user = current_user()

    if user is None:
        abort(403)

    with get_db() as db:
        target = db.execute("""
            SELECT id, name, email, phone, role
            FROM users
            WHERE id = ?
        """, (user_id,)).fetchone()

    if target is None:
        abort(404)

    # Authorization before decryption
    if (
        user["id"] != user_id
        and user["role"] != "admin"
    ):
        abort(403)

    person = decrypt_user(target)

    return render_template(
        "user_detail.html",
        person=person
    )


@app.errorhandler(403)
def forbidden(_error):
    return render_template(
        "error.html",
        code=403,
        message=(
            "Kamu tidak memiliki izin "
            "untuk mengakses data ini."
        )
    ), 403


@app.errorhandler(404)
def not_found(_error):
    return render_template(
        "error.html",
        code=404,
        message=(
            "Halaman atau data yang kamu cari "
            "tidak ditemukan."
        )
    ), 404


if __name__ == "__main__":
    init_db()

    print(
        f"SecureData running in {APP_MODE.upper()} mode"
    )

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )