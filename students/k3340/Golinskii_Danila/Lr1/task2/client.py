"""Клиент выбирает вариант по номеру студента и отправляет параметры серверу."""

import socket


ADDRESS = ("127.0.0.1", 8002)
VARIANTS = (
    ("Теорема Пифагора", ("Первый катет", "Второй катет")),
    ("Квадратное уравнение ax² + bx + c = 0", ("a", "b", "c")),
    ("Площадь трапеции", ("Первое основание", "Второе основание", "Высота")),
    ("Площадь параллелограмма", ("Основание", "Высота к этому основанию")),
)


def main():
    while True:
        try:
            number = int(input("Ваш номер в журнале: "))
            if number > 0:
                break
        except ValueError:
            pass
        print("Введите целое положительное число.")

    variant = (number - 1) % len(VARIANTS)
    title, labels = VARIANTS[variant]
    print(f"Вариант {variant + 1}. {title}")
    values = [input(f"{label}: ").strip() for label in labels]
    request = " ".join([str(variant + 1), *values]) + "\n"
    with socket.create_connection(ADDRESS, timeout=5) as connection:
        connection.sendall(request.encode("utf-8"))
        with connection.makefile("rb") as stream:
            response = stream.readline()
    if response:
        print(response.decode("utf-8").rstrip())
    else:
        print("Сервер закрыл соединение до отправки ответа.")


if __name__ == "__main__":
    try:
        main()
    except OSError as error:
        raise SystemExit(f"Ошибка связи с сервером: {error}") from None
    except (EOFError, KeyboardInterrupt):
        print()
