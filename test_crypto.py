from crypto_utils import encrypt_data, decrypt_data

data = {
    "Nama": "Andi Pratama",
    "Email": "andi@securedata.test",
    "Nomor HP": "080000000002"
}

for field, plaintext in data.items():
    encrypted = encrypt_data(plaintext)
    decrypted = decrypt_data(encrypted)

    print("=" * 60)
    print("Field      :", field)
    print("Plaintext  :", plaintext)
    print("Ciphertext :", encrypted)
    print("Decrypted  :", decrypted)
    print("Status     :", "PASS" if plaintext == decrypted else "FAIL")