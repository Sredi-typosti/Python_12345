# -*- coding: utf-8 -*-
"""Лабораторная работа №4. Вариант 15.
Основа репозитория для хранения лабораторных работ.
Демонстрационная программа: шифр Цезаря для русского алфавита (32 буквы, без "ё").
"""

ALPHABET = "абвгдежзийклмнопрстуфхцчшщъыьэюя"


def shift_char(ch: str, shift: int) -> str:
    """Сдвигает один символ по алфавиту на shift позиций (по кругу)."""
    lower = ch.lower()
    if lower in ALPHABET:
        idx = (ALPHABET.index(lower) + shift) % len(ALPHABET)
        new = ALPHABET[idx]
        return new.upper() if ch.isupper() else new
    return ch  # пробелы, знаки препинания и цифры не меняются


def encrypt(text: str, shift: int) -> str:
    """Шифрует текст алгоритмом Цезаря со сдвигом вправо на shift символов."""
    return "".join(shift_char(ch, shift) for ch in text)


def decrypt(text: str, shift: int) -> str:
    """Расшифровывает текст: сдвиг влево на shift символов."""
    return encrypt(text, -shift)


def main() -> None:
    message = "Скупой теряет все, желая все достать"
    shift = 7

    encrypted = encrypt(message, shift)
    decrypted = decrypt(encrypted, shift)

    print("Исходное сообщение :", message)
    print("Зашифрованное      :", encrypted)
    print("Расшифрованное     :", decrypted)
    assert decrypted == message, "Ошибка: расшифровка не совпала с исходным текстом!"


if __name__ == "__main__":
    main()
