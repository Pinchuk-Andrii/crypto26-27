import random


SMALL_PRIMES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47)


def gcd(a, b):
    while b:
        a, b = b, a % b
    return a


def mod_power(base, exponent, modulus):
    result = 1
    base %= modulus
    while exponent:
        if exponent & 1:
            result = result * base % modulus
        base = base * base % modulus
        exponent //= 2
    return result


def trial_division(number):
    if number < 2:
        return False
    for prime in SMALL_PRIMES:
        if number == prime:
            return True
        if number % prime == 0:
            return False
    return None


def miller_rabin_round(number, base, odd_part, degree, trace=False):
    if trace:
        print(f"n - 1 = {number - 1} = {odd_part} * 2^{degree}")
        print(f"Основа a = {base}; gcd(a, n) = {gcd(base, number)}")

    if gcd(base, number) != 1:
        return False

    value = mod_power(base, odd_part, number)
    if trace:
        print(f"x_0 = a^d mod n = {value}")
    if value in (1, number - 1):
        return True

    for step in range(1, degree):
        value = value * value % number
        if trace:
            print(f"x_{step} = x_{step - 1}^2 mod n = {value}")
        if value == number - 1:
            return True
        if value == 1:
            return False
    return False


def miller_rabin(number, rounds=20):
    if rounds < 1:
        raise ValueError("Кількість раундів має бути додатною")

    preliminary = trial_division(number)
    if preliminary is not None:
        return preliminary, None

    odd_part = number - 1
    degree = 0
    while odd_part % 2 == 0:
        odd_part //= 2
        degree += 1

    first_base = None
    for _ in range(rounds):
        base = random.randrange(2, number - 1)
        if first_base is None:
            first_base = base
        if not miller_rabin_round(number, base, odd_part, degree):
            return False, None
    return True, first_base


def generate_prime(lower=None, upper=None, bits=None, rounds=20):
    if bits is not None:
        if bits < 2:
            raise ValueError("Потрібно щонайменше 2 біти")
        lower, upper = 1 << (bits - 1), (1 << bits) - 1
    if lower is None or upper is None or lower > upper or upper < 2:
        raise ValueError("Некоректний інтервал")

    lower = max(lower, 2)
    if lower == upper == 2:
        return 2, [], None

    first_odd = max(3, lower | 1)
    last_odd = upper if upper % 2 else upper - 1
    if first_odd > last_odd:
        raise ValueError("У заданому інтервалі немає непарних кандидатів")

    # Випадкова початкова точка, далі послідовна перевірка непарних чисел.
    start = random.randrange(first_odd, last_odd + 1, 2)
    candidate = start
    rejected = []
    while True:
        is_prime, base = miller_rabin(candidate, rounds)
        if is_prime:
            return candidate, rejected, base
        rejected.append(candidate)
        candidate += 2
        if candidate > last_odd:
            candidate = first_odd
        if candidate == start:
            raise ValueError("У заданому інтервалі простих чисел не знайдено")


def show_trace(number, base):
    if base is None:
        print("Число визначено пробними діленнями.")
        return
    odd_part = number - 1
    degree = 0
    while odd_part % 2 == 0:
        odd_part //= 2
        degree += 1
    print(f"Проміжні результати для n = {number}:")
    passed = miller_rabin_round(number, base, odd_part, degree, trace=True)
    print("Результат однієї перевірки:", passed)
