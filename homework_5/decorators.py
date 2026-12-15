import sys
from datetime import datetime
from functools import wraps


original_write = sys.stdout.write


def my_write(string_text):
    """Печатает текст с текущей меткой времени"""
    if string_text == '\n':
        return original_write(string_text)
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    return original_write(f'[{timestamp}]: {string_text}')


def timed_output(function):
    """Добавляет метку времени ко всему выводу функции"""
    @wraps(function)
    def wrapper(*args, **kwargs):
        sys.stdout.write = my_write
        try:
            return function(*args, **kwargs)
        finally:
            sys.stdout.write = original_write
    return wrapper


def redirect_output(filepath):
    """Записывает весь вывод функции в файл"""
    def decorator(function):
        @wraps(function)
        def wrapper(*args, **kwargs):
            original_stdout = sys.stdout
            with open(filepath, 'w') as file:
                sys.stdout = file
                try:
                    return function(*args, **kwargs)
                finally:
                    sys.stdout = original_stdout
        return wrapper
    return decorator


@timed_output
def print_greeting(name):
    print(f'Hello, {name}!')


@redirect_output('./function_output.txt')
def calculate():
    for power in range(1, 5):
        for num in range(1, 20):
            print(num ** power, end=' ')
        print()


if __name__ == '__main__':
    sys.stdout.write = my_write
    print('1, 2, 3')
    sys.stdout.write = original_write

    print_greeting('Sasha')

    calculate()
    with open('./function_output.txt') as file:
        print(file.read())
