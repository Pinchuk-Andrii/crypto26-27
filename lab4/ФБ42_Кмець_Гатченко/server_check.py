"""Допоміжна перевірка КП4 з RSA Testing Environment.

Працює разом із prime.py та rsa.py зі спрощеної реалізації.
Використовує p, q, p1, q1 з останнього запуску користувача.
Усі значення для вебформи виводяться у шістнадцятковій системі.
"""

from rsa_cypher import GenerateKeyPair, Encrypt, Decrypt, Sign, Verify, SendKey, ReceiveKey

P = 69363145030451147526836392672278265586286233649331677074523937739419558306337
Q = 69399244967410130762578674833295365002522800096898421446997136286380793037039
P1 = 70341480921784671428341045453773913533744110646796264711554301084412400150583
Q1 = 74713150466897872389240076557239035824640339346927135051653039909172765772629

PUBLIC_A, PRIVATE_A = GenerateKeyPair(P, Q)
PUBLIC_B, PRIVATE_B = GenerateKeyPair(P1, Q1)
MESSAGE = 42
KEY = 42


def to_hex(value):
    result = f"{value:X}"
    return result if len(result) % 2 == 0 else "0" + result


def from_hex(prompt, default=None):
    value = input(prompt).strip().replace(" ", "").replace("_", "")
    if not value and default is not None:
        return default
    if not value:
        raise ValueError("Поле не може бути порожнім")
    return int(value, 16)


def show_public_key(name, public_key):
    e, n = public_key
    print(f"{name} / Modulus = {to_hex(n)}")
    print(f"{name} / Public exponent = {e:X}")


def show_keys():
    print("\n--- Наші відкриті ключі (для вставлення на сайт) ---")
    show_public_key("A", PUBLIC_A)
    show_public_key("B", PUBLIC_B)
    print(f"Тестове повідомлення: M = {to_hex(MESSAGE)} (hex) = {MESSAGE} (dec)")


def encrypt_and_send_to_server():
    print("\nНа вкладці Server Key задайте 1024 і натисніть Get key.")
    server_n = from_hex("Вставте серверний Modulus (hex): ")
    server_e = from_hex("Public exponent сервера (hex; Enter = 10001): ", 0x10001)
    server_public = (server_e, server_n)
    if PUBLIC_A[1] > server_n:
        print("ПОМИЛКА: модуль сервера менший за модуль A. Згенеруйте серверний ключ 1024 біт.")
        return

    cipher = Encrypt(MESSAGE, server_public)
    encrypted_key, encrypted_signature = SendKey(KEY, PRIVATE_A, server_public)
    print("\n[Decryption на сайті] Вставте в поле Ciphertext:")
    print(to_hex(cipher))
    print("Очікуваний Message після Decrypt: 2A")
    print("\n[Receive Key на сайті] Вставте такі значення:")
    print(f"Key = {to_hex(encrypted_key)}")
    print(f"Signature = {to_hex(encrypted_signature)}")
    print(f"Modulus (відкритий ключ A) = {to_hex(PUBLIC_A[1])}")
    print(f"Public exponent (A) = {PUBLIC_A[0]:X}")
    print("Очікування: Key = 2A, Verification = true")


def decrypt_from_server():
    print("\n[Encryption на сайті] Вставте відкритий ключ A та Message = 2A (режим Bytes).")
    show_public_key("A", PUBLIC_A)
    cipher = from_hex("Скопіюйте результат Ciphertext із сайту (hex): ")
    recovered = Decrypt(cipher, PRIVATE_A)
    print(f"Локально розшифровано: {to_hex(recovered)}; має бути 2A: {recovered == MESSAGE}")


def verify_server_signature():
    print("\n[Signature на сайті] Підпишіть Message = 2A (режим Bytes).")
    server_n = from_hex("Modulus чинного ключа сервера (hex): ")
    server_e = from_hex("Public exponent сервера (hex; Enter = 10001): ", 0x10001)
    signature = from_hex("Signature, яку видав сайт (hex): ")
    passed = Verify((MESSAGE, signature), (server_e, server_n))
    print(f"Verify у нашій програмі = {passed}")


def sign_for_server():
    print("\n[Verification на сайті] Скопіюйте значення:")
    _, signature = Sign(MESSAGE, PRIVATE_A)
    print(f"Message = {to_hex(MESSAGE)}")
    print(f"Signature = {to_hex(signature)}")
    print(f"Modulus (A) = {to_hex(PUBLIC_A[1])}")
    print(f"Public exponent (A) = {PUBLIC_A[0]:X}")
    print("Очікування: Verification = true")


def receive_from_server():
    print("\n[Server Key] Згенеруйте НОВИЙ серверний ключ розміром 256 біт.")
    print("[Send Key] Вставте відкритий ключ B та натисніть Send.")
    show_public_key("B", PUBLIC_B)
    server_n = from_hex("Modulus нового серверного ключа (hex): ")
    server_e = from_hex("Public exponent сервера (hex; Enter = 10001): ", 0x10001)
    encrypted_key = from_hex("Значення Key з вкладки Send Key (hex): ")
    encrypted_signature = from_hex("Значення Signature з вкладки Send Key (hex): ")
    recovered = ReceiveKey(
        (encrypted_key, encrypted_signature), PRIVATE_B, (server_e, server_n)
    )
    print(f"Ключ отримано, підпис підтверджено. k = {to_hex(recovered)} (hex) = {recovered} (dec)")


OPTIONS = {
    "1": show_keys,
    "2": encrypt_and_send_to_server,
    "3": decrypt_from_server,
    "4": verify_server_signature,
    "5": sign_for_server,
    "6": receive_from_server,
}


def main():
    assert PUBLIC_A[1] <= PUBLIC_B[1]
    print("Допоміжна перевірка RSA-сервера. Використано твої останні p, q, p1, q1.")
    while True:
        print("\n1 - Показати відкриті ключі A, B")
        print("2 - Encrypt/SendKey локально -> Decryption/Receive Key на сервері (1024 біт)")
        print("3 - Encryption на сервері -> Decrypt локально")
        print("4 - Signature на сервері -> Verify локально")
        print("5 - Sign локально -> Verification на сервері")
        print("6 - Send Key на сервері (256 біт) -> ReceiveKey локально")
        print("0 - Вихід")
        choice = input("Оберіть дію: ").strip()
        if choice == "0":
            return
        action = OPTIONS.get(choice)
        if action is None:
            print("Невідомий пункт меню")
            continue
        try:
            action()
        except ValueError as exc:
            print(f"Помилка значення: {exc}")


if __name__ == "__main__":
    main()
