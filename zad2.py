from collections import defaultdict
from pathlib import Path
import random


def load_words(filepath: str) -> list[str]:
    """Читает файл в кодировке UTF-8 и разбивает текст на слова."""
    text = Path(filepath).read_text(encoding="utf-8")
    return text.split()


def make_pairs(words: list[str], order: int = 1):
    """Генерирует связки: текущее состояние (order слов) -> следующее слово."""
    if order < 1:
        raise ValueError("Порядок цепочки (order) должен быть не меньше 1.")
    if len(words) <= order:
        raise ValueError("В тексте недостаточно слов для выбранного порядка цепочки.")

    for i in range(len(words) - order):
        state = tuple(words[i : i + order])
        next_word = words[i + order]
        yield state, next_word


def build_chain(words: list[str], order: int = 1) -> dict[tuple[str, ...], list[str]]:
    """Составляет словарь цепочек: ключ -> список всех возможных следующих слов."""
    chain: dict[tuple[str, ...], list[str]] = defaultdict(list)
    for state, next_word in make_pairs(words, order=order):
        chain[state].append(next_word)
    return dict(chain)


def choose_start(
    chain: dict[tuple[str, ...], list[str]],
    rng: random.Random | None = None,
) -> tuple[str, ...]:
    """Выбирает случайное начало цепочки с заглавной первой буквой."""
    picker = rng or random
    candidates = [state for state in chain if state[0] and state[0][0].isupper()]
    if not candidates:
        candidates = list(chain.keys())
    return picker.choice(candidates)


def generate_text(
    chain: dict[tuple[str, ...], list[str]],
    length: int = 30,
    seed: int | None = None,
) -> str:
    """Генерирует текст заданной длины на основе словаря цепочек."""
    if not chain or length <= 0:
        return ""

    rng = random.Random(seed)
    order = len(next(iter(chain)))
    current = choose_start(chain, rng=rng)
    result = list(current)

    while len(result) < length:
        next_words = chain.get(current)
        if not next_words:
            # Если попали в конец исходного текста (тупик), стартуем заново
            current = choose_start(chain, rng=rng)
            result.extend(current)
            continue

        result.append(rng.choice(next_words))
        current = tuple(result[-order:])

    return " ".join(result[:length])


if __name__ == "__main__":
    input_path = "input.txt"   # файл с исходным текстом рядом со скриптом
    chain_order = 1            # 1 — пары слов, 2 — тройки (более связный текст)
    output_length = 30         # количество слов на выходе

    words = load_words(input_path)
    markov_chain = build_chain(words, order=chain_order)
    print(generate_text(markov_chain, length=output_length))