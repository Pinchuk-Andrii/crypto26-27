import math
import re
from collections import Counter

def process_text(text):
    text = text.lower()
    text = re.sub(r'[^а-яё ]', ' ', text)
    text = re.sub(r' +', ' ', text)
    return text.strip()

def calculate_h1(text):
    counts = Counter(text)
    total = len(text)
    entropy = 0
    for count in counts.values():
        p = count / total
        entropy -= p * math.log2(p)
    return entropy, counts.most_common(5)

def calculate_h2(text, step=1):
    bigrams = [text[i:i+2] for i in range(0, len(text) - 1, step) if len(text[i:i+2]) == 2]
    counts = Counter(bigrams)
    total = len(bigrams)
    entropy = 0
    for count in counts.values():
        p = count / total
        entropy -= p * math.log2(p)
    return entropy / 2, counts.most_common(5)

file_path = 'Idiot.txt'

try:
    with open(file_path, 'r', encoding='windows-1251') as f:
        raw_text = f.read()
except FileNotFoundError:
    print(f"Файл {file_path} не знайдено. Перевірте назву та шлях.")
    exit()

norm_text_spaces = process_text(raw_text)
norm_text_no_spaces = norm_text_spaces.replace(' ', '')

print("ТЕКСТ З ПРОБІЛАМИ")
h1_sp, top1_sp = calculate_h1(norm_text_spaces)
h2_over_sp, top2_over_sp = calculate_h2(norm_text_spaces, step=1)
h2_non_sp, top2_non_sp = calculate_h2(norm_text_spaces, step=2)

print(f"H1: {h1_sp:.5f}")
print(f"H2 (біграми, що перетинаються): {h2_over_sp:.5f}")
print(f"H2 (біграми, що не перетинаються): {h2_non_sp:.5f}")
print(f"Топ-5 символів: {top1_sp}")
print(f"Топ-5 біграм (перетинаються): {top2_over_sp}")
print(f"Топ-5 біграм (не перетинаються): {top2_non_sp}")


print("\n ТЕКСТ БЕЗ ПРОБІЛІВ")
h1_nosp, top1_nosp = calculate_h1(norm_text_no_spaces)
h2_over_nosp, top2_over_nosp = calculate_h2(norm_text_no_spaces, step=1)
h2_non_nosp, top2_non_nosp = calculate_h2(norm_text_no_spaces, step=2)

print(f"H1: {h1_nosp:.5f}")
print(f"H2 (біграми, що перетинаються): {h2_over_nosp:.5f}")
print(f"H2 (біграми, що не перетинаються): {h2_non_nosp:.5f}")
print(f"Топ-5 символів: {top1_nosp}")
print(f"Топ-5 біграм (перетинаються): {top2_over_nosp}")
print(f"Топ-5 біграм (не перетинаються): {top2_non_nosp}")

import random

print("\nПУНКТ 3: Дослідження впливу розподілу символів")
alphabet = list("абвгдеёжзийклмнопрстуфхцчшщъыьэюя ")
seq_length = 10000
seq_A = norm_text_spaces[:seq_length]
seq_B = "а" * seq_length
seq_V = "".join(random.choices(alphabet, k=seq_length))

h1_A = calculate_h1(seq_A)[0]
h1_B = calculate_h1(seq_B)[0]
h1_V = calculate_h1(seq_V)[0]

print(f"H1 для послідовності А (природний текст): {h1_A:.5f}")
print(f"H1 для послідовності Б (один символ): {h1_B:.5f}")
print(f"H1 для послідовності В (випадкова рівноймовірна): {h1_V:.5f}")


print("\nПУНКТ 4: Дослідження залежностей між символами")
base_block = norm_text_spaces[:100]
seq_D = base_block * 100 

seq_G_list = list(seq_D)
random.shuffle(seq_G_list)
seq_G = "".join(seq_G_list)

h1_G, _ = calculate_h1(seq_G)
h2_over_G, _ = calculate_h2(seq_G, step=1)
h2_non_G, _ = calculate_h2(seq_G, step=2)

h1_D, _ = calculate_h1(seq_D)
h2_over_D, _ = calculate_h2(seq_D, step=1)
h2_non_D, _ = calculate_h2(seq_D, step=2)

print("Послідовність Г (випадковий порядок, ті ж частоти):")
print(f"H1: {h1_G:.5f}")
print(f"H2 (перетинаються): {h2_over_G:.5f}")
print(f"H2 (не перетинаються): {h2_non_G:.5f}")

print("\nПослідовність Д (періодична структура):")
print(f"H1: {h1_D:.5f}")
print(f"H2 (перетинаються): {h2_over_D:.5f}")
print(f"H2 (не перетинаються): {h2_non_D:.5f}")