"""Три функции от A, B и C. Запуск без дополнительных библиотек."""
from itertools import product


def boolean(a, b, c):
    return (
        int(not (a and b) or not (a or c)),
        int((a and b) or (not b and c)),
        int((a and b) or not c),
    )


def bitwise(a, b, c):
    # Для чисел 0 и 1 у результата инверсии нужен только младший бит.
    return (
        (~(a & b) | ~(a | c)) & 1,
        (a & b) | ((~b & 1) & c),
        (a & b) | (~c & 1),
    )


def reduced(a, b, c):
    return 1 - a * b, (a if b else c), (a * b if c else 1)


def main():
    print("A B C | F1 F2 F3")
    for inputs in product(range(2), repeat=3):
        logical = boolean(*inputs)
        bits = bitwise(*inputs)
        short = reduced(*inputs)
        if not logical == bits == short:
            raise ValueError(f"{inputs}: {logical}, {bits}, {short}")
        print(*inputs, "|", *logical)


if __name__ == "__main__":
    main()
