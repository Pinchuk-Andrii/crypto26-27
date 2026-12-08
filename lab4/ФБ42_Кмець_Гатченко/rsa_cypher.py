import random
from prime_number import gcd, mod_power


def extended_gcd(a, b):
    old_r, r = a, b
    old_s, s = 1, 0
    while r:
        quotient = old_r // r
        old_r, r = r, old_r - quotient * r
        old_s, s = s, old_s - quotient * s
    return old_r, old_s


def modular_inverse(value, modulus):
    divisor, coefficient = extended_gcd(value, modulus)
    if divisor != 1:
        raise ValueError("Оберненого елемента не існує")
    return coefficient % modulus


def GenerateKeyPair(p, q):
    if p == q:
        raise ValueError("Прості числа p та q мають відрізнятися")
    n = p * q
    phi = (p - 1) * (q - 1)
    e = 65537
    while gcd(e, phi) != 1:
        e = random.randrange(3, phi, 2)
    d = modular_inverse(e, phi)
    return (e, n), (d, p, q)


def Encrypt(message, public_key):
    e, n = public_key
    if not 0 <= message < n:
        raise ValueError("Потрібно 0 <= M < n")
    return mod_power(message, e, n)


def Decrypt(ciphertext, private_key):
    d, p, q = private_key
    n = p * q
    if not 0 <= ciphertext < n:
        raise ValueError("Потрібно 0 <= C < n")
    return mod_power(ciphertext, d, n)


def Sign(message, private_key):
    d, p, q = private_key
    n = p * q
    if not 0 <= message < n:
        raise ValueError("Потрібно 0 <= M < n")
    return message, mod_power(message, d, n)


def Verify(signed_message, public_key):
    message, signature = signed_message
    e, n = public_key
    return (0 <= message < n and 0 <= signature < n
            and mod_power(signature, e, n) == message)


def SendKey(k, sender_private_key, recipient_public_key):
    _, p, q = sender_private_key
    n = p * q
    _, n1 = recipient_public_key
    if not 0 < k < n or n > n1:
        raise ValueError("Потрібно 0 < k < n_A <= n_B")

    signature = Sign(k, sender_private_key)[1]
    encrypted_key = Encrypt(k, recipient_public_key)
    encrypted_signature = Encrypt(signature, recipient_public_key)
    return encrypted_key, encrypted_signature


def ReceiveKey(packet, recipient_private_key, sender_public_key):
    encrypted_key, encrypted_signature = packet
    _, p1, q1 = recipient_private_key
    _, n = sender_public_key
    if n > p1 * q1:
        raise ValueError("Потрібно n_A <= n_B")

    recovered_key = Decrypt(encrypted_key, recipient_private_key)
    recovered_signature = Decrypt(encrypted_signature, recipient_private_key)
    if not 0 < recovered_key < n or not Verify(
        (recovered_key, recovered_signature), sender_public_key
    ):
        raise ValueError("Отриманий ключ або підпис некоректний")
    return recovered_key
