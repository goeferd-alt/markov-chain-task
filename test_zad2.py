import random
import pytest

from zad2 import (
    load_words,
    make_pairs,
    build_chain,
    choose_start,
    generate_text,
)

def test_load_words(tmp_path):
    file = tmp_path / "sample.txt"
    file.write_text("Привет мир!\nКак   дела?", encoding="utf-8")

    words = load_words(str(file))
    assert words == ["Привет", "мир!", "Как", "дела?"]

def test_make_pairs_order_1():
    words = ["Раз", "два", "три", "четыре"]
    pairs = list(make_pairs(words, order=1))
    assert pairs == [
        (("Раз",), "два"),
        (("два",), "три"),
        (("три",), "четыре"),
    ]

def test_make_pairs_order_2():
    words = ["Раз", "два", "три", "четыре"]
    pairs = list(make_pairs(words, order=2))
    assert pairs == [
        (("Раз", "два"), "три"),
        (("два", "три"), "четыре"),
    ]

def test_make_pairs_invalid_order():
    with pytest.raises(ValueError):
        list(make_pairs(["Раз", "два"], order=0))

def test_make_pairs_too_few_words():
    with pytest.raises(ValueError):
        list(make_pairs(["Раз", "два"], order=2))

def test_build_chain_keeps_duplicates():
    words = ["и", "солнце", "и", "лес", "и", "солнце"]
    chain = build_chain(words, order=1)
    assert chain[("и",)] == ["солнце", "лес", "солнце"]
    assert chain[("солнце",)] == ["и"]
    assert chain[("лес",)] == ["и"]

def test_choose_start_prefers_uppercase():
    chain = {
        ("привет",): ["мир"],
        ("123",): ["число"],
        ("—",): ["тире"],
        ("Начало",): ["дня"],
        ("Утро",): ["туманное"],
    }
    rng = random.Random(42)
    for _ in range(30):
        start = choose_start(chain, rng=rng)
        assert start[0][0].isupper()

def test_choose_start_fallback_when_no_uppercase():
    chain = {
        ("а",): ["б"],
        ("б",): ["в"],
    }
    start = choose_start(chain, rng=random.Random(1))
    assert start in chain

def test_generate_text_length_and_start():
    words = (
        "Утро было тихим. Над рекой поднимался туман. "
        "Солнце освещало лес. Ветер шевелил листву."
    ).split()
    chain = build_chain(words, order=1)

    result = generate_text(chain, length=15, seed=42)
    result_words = result.split()
    assert len(result_words) == 15
    assert result_words[0][0].isupper()

def test_generate_text_reproducible_with_seed():
    words = "Один два три. Четыре пять один два три.".split()
    chain = build_chain(words, order=1)

    text1 = generate_text(chain, length=12, seed=123)
    text2 = generate_text(chain, length=12, seed=123)
    assert text1 == text2

def test_generate_text_handles_dead_end():
    words = "Начало середина конец".split()
    chain = build_chain(words, order=1)
    result = generate_text(chain, length=10, seed=7)
    assert len(result.split()) == 10

def test_generate_text_edge_cases():
    chain = build_chain("Привет мир тест".split(), order=1)
    assert generate_text(chain, length=0) == ""
    assert generate_text(chain, length=-5) == ""
    assert generate_text({}, length=10) == ""
    assert len(generate_text(chain, length=1, seed=1).split()) == 1

def test_generate_text_length_smaller_than_order():
    words = "Раз два три четыре пять".split()
    chain = build_chain(words, order=2)
    result = generate_text(chain, length=1, seed=1)
    assert len(result.split()) == 1
