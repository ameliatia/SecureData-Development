from crypto_utils import generate_email_index

email_1 = "andi@securedata.test"
email_2 = "siti@securedata.test"
email_3 = " ANDI@SECUREDATA.TEST "

index_1 = generate_email_index(email_1)
index_2 = generate_email_index(email_1)
index_3 = generate_email_index(email_2)
index_4 = generate_email_index(email_3)

print("=" * 60)
print("TC-CR06 - Konsistensi Blind Index")
print("Email   :", email_1)
print("Index 1 :", index_1)
print("Index 2 :", index_2)
print("Status  :", "PASS" if index_1 == index_2 else "FAIL")

print("=" * 60)
print("TC-CR07 - Perbedaan Email")
print("Email 1 :", email_1)
print("Email 2 :", email_2)
print("Index 1 :", index_1)
print("Index 2 :", index_3)
print("Status  :", "PASS" if index_1 != index_3 else "FAIL")

print("=" * 60)
print("TC-CR08 - Normalisasi Email")
print("Email 1 :", email_1)
print("Email 2 :", email_3)
print("Index 1 :", index_1)
print("Index 2 :", index_4)
print("Status  :", "PASS" if index_1 == index_4 else "FAIL")