import hmac
import hashlib
import os
import base64
from pathlib import Path

from dotenv import load_dotenv
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

# Membaca konfigurasi dari file .env
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

# Mengambil kunci enkripsi
key_encoded = os.getenv("AES_KEY")

if not key_encoded:
    raise ValueError("AES_KEY tidak ditemukan")

# Mengubah Base64 menjadi bytes
AES_KEY = base64.b64decode(key_encoded, validate=True)

# Memastikan panjang kunci 256 bit
if len(AES_KEY) != 32:
    raise ValueError("Kunci AES harus berukuran 256 bit")

aesgcm = AESGCM(AES_KEY)


def encrypt_data(plaintext: str) -> str:
    # Membuat nonce acak 96 bit
    nonce = os.urandom(12)

    # Melakukan enkripsi AES-256-GCM
    ciphertext = aesgcm.encrypt(
        nonce,
        plaintext.encode("utf-8"),
        None
    )

    # Menggabungkan nonce, ciphertext, dan tag
    encrypted_data = nonce + ciphertext

    # Mengubah hasil menjadi Base64
    return base64.b64encode(
        encrypted_data
    ).decode("utf-8")


def decrypt_data(encrypted_data: str) -> str:
    # Mengubah Base64 menjadi bytes
    raw_data = base64.b64decode(
        encrypted_data, validate=True
    )

    # Memisahkan nonce dan ciphertext
    nonce = raw_data[:12]
    ciphertext = raw_data[12:]

    # Melakukan dekripsi dan verifikasi tag
    plaintext = aesgcm.decrypt(
        nonce,
        ciphertext,
        None
    )

    return plaintext.decode("utf-8")


# Mengambil kunci HMAC dari environment
hmac_key_encoded = os.getenv("HMAC_KEY")

if not hmac_key_encoded:
    raise ValueError("HMAC_KEY tidak ditemukan")

HMAC_KEY = base64.b64decode(
    hmac_key_encoded,
    validate=True
)

if len(HMAC_KEY) != 32:
    raise ValueError("Kunci HMAC harus berukuran 256 bit")


def generate_email_index(email: str) -> str:
    # Normalisasi email
    normalized_email = email.strip().lower()

    # Menghasilkan blind index HMAC-SHA256
    return hmac.new(
        HMAC_KEY,
        normalized_email.encode("utf-8"),
        hashlib.sha256
    ).hexdigest()