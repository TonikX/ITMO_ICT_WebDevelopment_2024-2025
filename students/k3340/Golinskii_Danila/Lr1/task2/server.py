"""TCP-сервер для четырёх вариантов математического задания."""

import socket
from decimal import Decimal, DecimalException


HOST = "127.0.0.1"
PORT = 8002
ARGUMENT_COUNTS = {"1": 2, "2": 3, "3": 3, "4": 2}


def display(number):
    """Убираем лишние нули и округляем длинные результаты для вывода."""
    if not number:
        return "0"
    value = format(number, ".12g")
    mantissa, separator, exponent = value.partition("e")
    if "." in mantissa:
        mantissa = mantissa.rstrip("0").rstrip(".")
    return mantissa + separator + exponent


def solve_quadratic(a, b, c):
    if a == 0:
        if b != 0:
            return f"Линейное уравнение, x = {display(-c / b)}"
        return "Бесконечно много решений" if c == 0 else "Нет решений"
    discriminant = b * b - 4 * a * c
    if discriminant < 0:
        return "Действительных корней нет"
    if discriminant == 0:
        return f"x = {display(-b / (2 * a))}"
    # Вычисляем второй корень по теореме Виета, избегая вычитания близких чисел.
    q = -(b + discriminant.sqrt().copy_sign(b)) / 2
    first, second = sorted((q / a, c / q))
    return f"x1 = {display(first)}, x2 = {display(second)}"


def calculate(request):
    fields = request.split()
    if not fields or fields[0] not in ARGUMENT_COUNTS:
        raise ValueError("Укажите вариант от 1 до 4")
    variant, *arguments = fields
    if len(arguments) != ARGUMENT_COUNTS[variant]:
        raise ValueError("Неверное количество параметров")
    values = [Decimal(value.replace(",", ".")) for value in arguments]
    if any(not value.is_finite() for value in values):
        raise ValueError("Параметры должны быть конечными числами")
    if variant == "2":
        return solve_quadratic(*values)
    if any(value <= 0 for value in values):
        raise ValueError("Длины должны быть положительными")
    if variant == "1":
        a, b = values
        return f"Гипотенуза = {display((a * a + b * b).sqrt())}"
    if variant == "3":
        a, b, height = values
        return f"Площадь трапеции = {display((a + b) * height / 2)}"
    base, height = values
    return f"Площадь параллелограмма = {display(base * height)}"


def handle(connection):
    with connection.makefile("rb") as stream:
        line = stream.readline(4097)
    try:
        if len(line) > 4096 or not line.endswith(b"\n"):
            raise ValueError("Ожидается строка до 4096 байт с переводом строки")
        result = calculate(line.decode("utf-8"))
    except (UnicodeError, DecimalException):
        result = "Ошибка: введите числа в допустимом диапазоне"
    except ValueError as error:
        result = f"Ошибка: {error}"
    connection.sendall((result + "\n").encode("utf-8"))


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.bind((HOST, PORT))
        server.listen()
        print(f"TCP-калькулятор слушает {HOST}:{PORT}", flush=True)
        while True:
            connection, _ = server.accept()
            with connection:
                connection.settimeout(5)
                try:
                    handle(connection)
                except OSError:
                    continue


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
