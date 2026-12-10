import random

def power_modulo(x, a, m):
    y = 1

    while a > 0:
        if a % 2 == 1:
            y = (y * x) % m

        x = (x * x) % m
        a //= 2

    return y

def gcd(a, b):
    while b:
        a, b = b, a % b
    return a

def miller_rabin(p, k, show_debug=False):
    if p < 2:
        return False
    if p == 2 or p == 3:
        return True
    if p % 2 == 0:
        return False

    d = p-1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1

    for i in range(k):
        x = random.randrange(2, p-1)
        if gcd(x, p) != 1:
            return False
        x_0 = power_modulo(x, d, p)
        if x_0 == 1 or x_0 == p-1:
            continue

        for r in range(s-1):
            x_0 = x_0**2 % p
            if x_0 == p-1:
                break
            if x_0 == 1:
                return False
        else:
            return False
    
    if show_debug:
        print(f"debug for k = {k-1}")
        print(f"x = {x}")
        x_0 = power_modulo(x, d, p)
        print(f"x_0 = {x_0}")
        for r in range(s-1):
            x_0 = x_0**2 % p
            print(f"x_{r+1} = {x_0}")
            if x_0 == p-1:
                break
    return True

def trial_division(n):
    small_primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]

    for prime in small_primes:
        if n == prime:
            return True

        if n % prime == 0:
            return False

    return True

def random_prime(length=256, show_debug=False):
    while True:
        p = random.getrandbits(length)

        p |= (1 << (length - 1)) # making sure length is 256 bits
        p |= 1

        if not trial_division(p):
            continue

        if miller_rabin(p, 10, show_debug):
            return p

def get_primes_for_rsa():
    p_A = random_prime()
    q_A = random_prime()
    p_B = random_prime()
    q_B = random_prime()
    if p_A * q_A > p_B * q_B:
        p_A, q_A, p_B, q_B = p_B, q_B, p_A, q_A
    return ((p_A, q_A), (p_B, q_B))

def inverse_by_modulo(a, m):
    a %= m
    r, r_next = a, m
    u, u_next = 1, 0
    while r_next:
        q = r // r_next
        r, r_next = r_next, r - q * r_next
        u, u_next = u_next, u - q * u_next
    if r != 1:
        return None
    return u % m

def generate_rsa_keys(p, q):
    n = p * q
    phi = (p - 1) * (q - 1)

    e = 2**16+1
    if gcd(e, phi) != 1:
        while True:
            e = random.randrange(3, phi, 2)
            if gcd(e, phi) == 1:
                break

    d = inverse_by_modulo(e, phi)

    public_key = (e, n)
    private_key = (d, p, q)

    return public_key, private_key

def encrypt_message(msg, pk):
    return power_modulo(msg, pk[0], pk[1])

def decrypt_message(msg, sk):
    return power_modulo(msg, sk[0], sk[1]*sk[2])

def sign_message(msg, sk):
    return (msg, decrypt_message(msg, sk))

def check_signature(signed, pk):
    return signed[0] == encrypt_message(signed[1], pk)

def send_key(key, pk_B, sk_A):
    S = decrypt_message(key, sk_A)
    S_1 = encrypt_message(S, pk_B)
    k_1 = encrypt_message(key, pk_B)
    return (k_1, S_1)

def receive_key(msg, sk_B, pk_A):
    k = decrypt_message(msg[0], sk_B)
    S = decrypt_message(msg[1], sk_B)
    return k == encrypt_message(S, pk_A)

def main():
    #1
    print(random_prime(show_debug=True))
    
    #2
    (primes_A, primes_B) = get_primes_for_rsa()

    #3
    (pk_A, sk_A) = generate_rsa_keys(*primes_A)
    (pk_B, sk_B) = generate_rsa_keys(*primes_B)
    print(f"for A: (e, n) = {pk_A}, (d, p, q) = {sk_A}")

    #4
    msg = random.getrandbits(256)
    print(f"M = {msg}")
    crypt = encrypt_message(msg, pk_B)
    print(f"C = {crypt}")
    decrypt = decrypt_message(crypt, sk_B)
    print(f"Decrypted: {decrypt}")
    signed = sign_message(msg, sk_A)
    print(f"Signed: {signed}")
    correct_signature = check_signature(signed, pk_A)
    print(f"Correct signature: {correct_signature}")

    #5
    k = random.randrange(pk_A[1])
    print(f"k = {k}")
    sent_key = send_key(k, pk_B, sk_A)
    print(f"sent = {sent_key}")
    msg_is_correct = receive_key(sent_key, sk_B, pk_A)
    print(f"k is received and is correct: {msg_is_correct}")




if __name__ == "__main__":
    main()