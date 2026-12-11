import base64
from cryptography.exceptions import InvalidTag
from crypto_utils import encrypt_data, decrypt_data

plaintext = "Andi Pratama"

# TC-CR04: Pengujian integritas ciphertext
print("=" * 60)
print("TC-CR04 - Pengujian Integritas Ciphertext")

encrypted = encrypt_data(plaintext)

raw_data = bytearray(base64.b64decode(encrypted))

# Mengubah satu byte ciphertext untuk simulasi kerusakan data
raw_data[12] ^= 1

modified = base64.b64encode(raw_data).decode("utf-8")

print("Ciphertext asli     :", encrypted)
print("Ciphertext diubah   :", modified)

try:
    decrypt_data(modified)
    print("Status : FAIL")
except InvalidTag:
    print("Dekripsi ditolak: InvalidTag")
    print("Status : PASS")


# TC-CR05: Pengujian nonce acak
print("=" * 60)
print("TC-CR05 - Pengujian Nonce Acak")

encrypted_1 = encrypt_data(plaintext)
encrypted_2 = encrypt_data(plaintext)

print("Plaintext    :", plaintext)
print("Ciphertext 1 :", encrypted_1)
print("Ciphertext 2 :", encrypted_2)

nonce_1 = base64.b64decode(encrypted_1)[:12]
nonce_2 = base64.b64decode(encrypted_2)[:12]

if (
    nonce_1 != nonce_2
    and encrypted_1 != encrypted_2
    and decrypt_data(encrypted_1) == plaintext
    and decrypt_data(encrypted_2) == plaintext
):
    print("Nonce dan ciphertext berbeda")
    print("Hasil dekripsi tetap sama")
    print("Status : PASS")
else:
    print("Status : FAIL")