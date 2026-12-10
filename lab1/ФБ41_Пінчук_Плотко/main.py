import csv
import random
import re
import sys
from collections import Counter
from math import log2
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUT_DIR = BASE_DIR / "results"

# Алфавіт: 32 літери (ё -> е), ъ та ь окремо. Пробіл додається як 33-й символ.
LETTERS = "абвгдежзийклмнопрстуфхцчшщъыьэюя"
SEQ_LEN = 100_000
SEED = 42

# Результати експериментів у CoolPinkProgram (m = 32 символи, H0 = 5.0 біт)
COOL_PINK_BOUNDS = {
    "H^(10)": (1.73108380369571, 2.47233697680935),
    "H^(20)": (2.09655212102571, 2.98475086769625),
    "H^(30)": (1.52379815167231, 2.18752902292088),
}


def clean(text: str, keep_spaces: bool = True) -> str:
    text = text.lower()
    text = text.replace("ё", "е")
    text = re.sub(f"[^{LETTERS}]+", " ", text).strip()
    if not keep_spaces:
        text = text.replace(" ", "")
    return text


def bigram_counts(text: str, overlapping: bool) -> Counter:
    """Біграми зі зсувом на 1 символ (перетинні) або на 2 (неперетинні)."""
    step = 1 if overlapping else 2
    return Counter(text[i:i + 2] for i in range(0, len(text) - 1, step))


def entropy(counts: Counter) -> float:
    """H = -sum(p * log2(p)), без від'ємного нуля."""
    total = sum(counts.values())
    if total == 0:
        return 0.0
    h = -sum((c / total) * log2(c / total) for c in counts.values() if c > 0)
    return 0.0 if h == 0 else h


def h1(text: str) -> float:
    return entropy(Counter(text))


def h2(text: str, overlapping: bool) -> float:
    """Питома ентропія біграми на один символ."""
    return entropy(bigram_counts(text, overlapping)) / 2


def redundancy(h: float, alphabet_size: int) -> float:
    """Надлишковість R = 1 - H / log2(m)."""
    return 1.0 - h / log2(alphabet_size)


def format_top(counts: Counter, n: int = 5) -> str:
    total = sum(counts.values())
    return ", ".join(f"'{k}' {v / total:.4f}" for k, v in counts.most_common(n))


def save_table(path: Path, counts: Counter) -> None:
    total = sum(counts.values())
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["символ", "кількість", "частота"])
        for symbol, count in counts.most_common():
            writer.writerow([symbol, count, f"{count / total:.6f}"])


def step1_prepare(source_path: Path) -> tuple[str, str]:
    print("=== 1. Підготовка тексту ===")
    raw = source_path.read_text(encoding="utf-8")
    with_spaces = clean(raw, keep_spaces=True)
    no_spaces = clean(raw, keep_spaces=False)

    (BASE_DIR / "text_with_spaces.txt").write_text(with_spaces, encoding="utf-8")
    (BASE_DIR / "text_no_spaces.txt").write_text(no_spaces, encoding="utf-8")

    print(f"вихідний текст: {len(raw)} символів")
    print(f"з пробілами:    {len(with_spaces)} символів, різних: {len(set(with_spaces))}")
    print(f"без пробілів:   {len(no_spaces)} символів, різних: {len(set(no_spaces))}")
    return with_spaces, no_spaces


def step2_stats(with_spaces: str, no_spaces: str) -> dict[str, dict[str, float]]:
    print("\n=== 2. Статистичні характеристики тексту ===")
    OUT_DIR.mkdir(exist_ok=True)
    summary: dict[str, dict[str, float]] = {}

    for name, text in (("with_spaces", with_spaces), ("no_spaces", no_spaces)):
        m = len(set(text))
        lc = Counter(text)
        h1_val = entropy(lc)
        save_table(OUT_DIR / f"{name}_letters.csv", lc)

        print(f"\n--- {name} (довжина={len(text)}, m={m}, H0={log2(m):.4f}) ---")
        print(f"H1 = {h1_val:.4f} біт (R = {redundancy(h1_val, m):.4f})")
        print(f"  топ-5 символів: {format_top(lc)}")

        summary[name] = {"m": m, "H1": h1_val}
        for overlapping, label, tag in ((True, "перетинні", "overlap"),
                                        (False, "неперетинні", "nonoverlap")):
            bc = bigram_counts(text, overlapping)
            h2_val = entropy(bc) / 2
            summary[name][f"H2_{tag}"] = h2_val
            print(f"H2 ({label}) = {h2_val:.4f} біт (R = {redundancy(h2_val, m):.4f}) "
                  f"[біграм: {sum(bc.values())}, різних: {len(bc)}]")
            print(f"  топ-5 біграм: {format_top(bc)}")
            save_table(OUT_DIR / f"{name}_bigrams_{tag}.csv", bc)

    return summary


def step3_distribution(no_spaces: str) -> None:
    print("\n=== 3. Вплив розподілу символів на ентропію ===")
    random.seed(SEED)
    alphabet = sorted(set(no_spaces))

    seq_a = no_spaces[:SEQ_LEN]
    seq_b = "а" * SEQ_LEN
    seq_v = "".join(random.choice(alphabet) for _ in range(SEQ_LEN))

    print(f"алфавіт (m={len(alphabet)}): {''.join(alphabet)}")
    print(f"H0 = log2({len(alphabet)}) = {log2(len(alphabet)):.4f} біт")
    for name, seq in (("А (природний текст)", seq_a),
                      ("Б (повторення символу)", seq_b),
                      ("В (випадкова рівноймовірна)", seq_v)):
        print(f"{name}: довжина={len(seq)}, різних={len(set(seq))}, H1={h1(seq):.4f} біт")


def step4_dependencies() -> None:
    print("\n=== 4. Дослідження залежностей між символами ===")
    random.seed(SEED)
    alphabet = "ab"

    symbols = list(alphabet) * (SEQ_LEN // len(alphabet))
    random.shuffle(symbols)
    seq_g = "".join(symbols)
    seq_d = (alphabet * (SEQ_LEN // len(alphabet) + 1))[:SEQ_LEN]

    for name, seq in (("Г (випадковий порядок)", seq_g),
                      ("Д (періодична структура)", seq_d)):
        print(f"\n--- {name} ---")
        print(f"довжина={len(seq)}, частоти: {dict(Counter(seq))}")
        print(f"H1 = {h1(seq):.4f} біт")
        for overlapping, label in ((True, "перетинні"), (False, "неперетинні")):
            bc = bigram_counts(seq, overlapping)
            print(f"H2 ({label}) = {h2(seq, overlapping):.4f} біт "
                  f"[біграми: {dict(bc.most_common())}]")


def step6_redundancy(summary: dict[str, dict[str, float]]) -> None:
    print("\n=== 6. Оцінювання надлишковості ===")
    for label, key in (("З пробілами (m=33, H0=5.0444)", "with_spaces"),
                       ("Без пробілів (m=32, H0=5.0000)", "no_spaces")):
        data = summary[key]
        m = int(data["m"])
        r1 = redundancy(data["H1"], m) * 100
        r2 = redundancy(data["H2_overlap"], m) * 100
        print(f"{label}: R(H1) = {r1:.2f}%, R(H2 перетинні) = {r2:.2f}%")

    print("CoolPinkProgram (m=32, H0=5.0000):")
    for name, (h_low, h_high) in COOL_PINK_BOUNDS.items():
        r_low = redundancy(h_high, 32) * 100
        r_high = redundancy(h_low, 32) * 100
        print(f"  {name}: {h_low:.4f} < H < {h_high:.4f} -> R in [{r_low:.2f}%; {r_high:.2f}%]")


def main() -> None:
    source_path = Path(sys.argv[1]) if len(sys.argv) > 1 else BASE_DIR / "master_margarita.txt"
    if not source_path.exists():
        sys.exit(f"Файл не знайдено: {source_path}")

    with_spaces, no_spaces = step1_prepare(source_path)
    summary = step2_stats(with_spaces, no_spaces)
    step3_distribution(no_spaces)
    step4_dependencies()
    step6_redundancy(summary)


if __name__ == "__main__":
    main()