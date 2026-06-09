#!/usr/bin/env python3
"""
Примеры использования библиотеки colorama
Демонстрирует все основные возможности для цветного вывода в консоли
"""

import sys

from colorama import AnsiToWin32, Back, Fore, Style, init

# ============================================================
# 1. ИНИЦИАЛИЗАЦИЯ
# ============================================================

# Базовая инициализация (обязательна для Windows)

# С autoreset=True стили автоматически сбрасываются после каждого print
init(autoreset=True)


# ============================================================
# 2. ОСНОВНЫЕ КОМПОНЕНТЫ
# ============================================================


def demo_basic_colors():
    """Демонстрация основных цветов текста (Fore)"""
    print('\n' + '=' * 50)
    print('ОСНОВНЫЕ ЦВЕТА ТЕКСТА')
    print('=' * 50)

    print(Fore.BLACK + 'Черный текст' + Style.RESET_ALL)
    print(Fore.RED + 'Красный текст' + Style.RESET_ALL)
    print(Fore.GREEN + 'Зеленый текст' + Style.RESET_ALL)
    print(Fore.YELLOW + 'Желтый текст' + Style.RESET_ALL)
    print(Fore.BLUE + 'Синий текст' + Style.RESET_ALL)
    print(Fore.MAGENTA + 'Фиолетовый текст' + Style.RESET_ALL)
    print(Fore.CYAN + 'Голубой текст' + Style.RESET_ALL)
    print(Fore.WHITE + 'Белый текст' + Style.RESET_ALL)


def demo_bright_colors():
    """Демонстрация ярких цветов текста"""
    print('\n' + '=' * 50)
    print('ЯРКИЕ ЦВЕТА ТЕКСТА')
    print('=' * 50)

    print(Fore.LIGHTBLACK_EX + 'Светло-черный (серый)' + Style.RESET_ALL)
    print(Fore.LIGHTRED_EX + 'Светло-красный' + Style.RESET_ALL)
    print(Fore.LIGHTGREEN_EX + 'Светло-зеленый' + Style.RESET_ALL)
    print(Fore.LIGHTYELLOW_EX + 'Светло-желтый' + Style.RESET_ALL)
    print(Fore.LIGHTBLUE_EX + 'Светло-синий' + Style.RESET_ALL)
    print(Fore.LIGHTMAGENTA_EX + 'Светло-фиолетовый' + Style.RESET_ALL)
    print(Fore.LIGHTCYAN_EX + 'Светло-голубой' + Style.RESET_ALL)
    print(Fore.LIGHTWHITE_EX + 'Ярко-белый' + Style.RESET_ALL)


def demo_background_colors():
    """Демонстрация цветов фона"""
    print('\n' + '=' * 50)
    print('ЦВЕТА ФОНА')
    print('=' * 50)

    print(Back.BLACK + 'Черный фон' + Style.RESET_ALL)
    print(Back.RED + 'Красный фон' + Style.RESET_ALL)
    print(Back.GREEN + 'Зеленый фон' + Style.RESET_ALL)
    print(Back.YELLOW + 'Желтый фон' + Style.RESET_ALL)
    print(Back.BLUE + 'Синий фон' + Style.RESET_ALL)
    print(Back.MAGENTA + 'Фиолетовый фон' + Style.RESET_ALL)
    print(Back.CYAN + 'Голубой фон' + Style.RESET_ALL)
    print(Back.WHITE + 'Белый фон' + Style.RESET_ALL)


def demo_text_styles():
    """Демонстрация стилей текста"""
    print('\n' + '=' * 50)
    print('СТИЛИ ТЕКСТА')
    print('=' * 50)

    print(Style.BRIGHT + 'Яркий (жирный) текст' + Style.RESET_ALL)
    print(Style.DIM + 'Тусклый текст' + Style.RESET_ALL)
    print(Style.NORMAL + 'Обычный текст' + Style.RESET_ALL)


# ============================================================
# 3. КОМБИНАЦИИ
# ============================================================


def demo_combinations():
    """Демонстрация комбинаций цветов и стилей"""
    print('\n' + '=' * 50)
    print('КОМБИНАЦИИ СТИЛЕЙ И ЦВЕТОВ')
    print('=' * 50)

    # Цветной текст на цветном фоне
    print(
        Fore.YELLOW
        + Back.BLUE
        + 'Желтый текст на синем фоне'
        + Style.RESET_ALL
    )

    # Со стилями
    print(Style.BRIGHT + Fore.RED + 'Яркий красный текст' + Style.RESET_ALL)
    print(
        Style.BRIGHT
        + Back.CYAN
        + Fore.BLACK
        + 'Черный текст на ярком голубом фоне'
        + Style.RESET_ALL
    )

    # Вложенные комбинации
    print(
        Fore.GREEN
        + 'Зеленый текст '
        + Fore.YELLOW
        + 'и желтый '
        + Fore.RED
        + 'и красный'
        + Style.RESET_ALL
    )

    # Разные стили в одной строке
    print(
        Fore.RED
        + 'Красный'
        + Style.RESET_ALL
        + ' - обычный - '
        + Fore.BLUE
        + 'Синий'
    )


# ============================================================
# 4. ПРАКТИЧЕСКИЕ ПРИМЕРЫ
# ============================================================


class Logger:
    """Класс-логгер с цветным выводом для разных уровней сообщений"""

    @staticmethod
    def info(msg):
        print(f'{Fore.CYAN}ℹ️ INFO: {msg}{Style.RESET_ALL}')

    @staticmethod
    def success(msg):
        print(f'{Fore.GREEN}✅ SUCCESS: {msg}{Style.RESET_ALL}')

    @staticmethod
    def warning(msg):
        print(f'{Fore.YELLOW}⚠️ WARNING: {msg}{Style.RESET_ALL}')

    @staticmethod
    def error(msg):
        print(f'{Fore.RED}❌ ERROR: {msg}{Style.RESET_ALL}')

    @staticmethod
    def debug(msg):
        print(f'{Fore.MAGENTA}🐛 DEBUG: {msg}{Style.RESET_ALL}')

    @staticmethod
    def custom(msg, color=Fore.WHITE):
        print(f'{color}{msg}{Style.RESET_ALL}')


def demo_logger():
    """Демонстрация использования логгера"""
    print('\n' + '=' * 50)
    print('ПРИМЕР ЛОГГЕРА')
    print('=' * 50)

    Logger.info('Приложение запущено')
    Logger.success('Пользователь успешно создан')
    Logger.warning('Заканчивается место на диске')
    Logger.error('Не удалось подключиться к базе данных')
    Logger.debug('Переменная x = 42')
    Logger.custom('Пользовательское сообщение', Fore.YELLOW + Back.BLUE)


def demo_progress_bar():
    """Демонстрация цветной progress bar"""
    print('\n' + '=' * 50)
    print('ЦВЕТНОЙ PROGRESS BAR')
    print('=' * 50)

    import time

    total = 50
    for i in range(total + 1):
        percent = i / total
        filled = int(i)
        bar = '█' * filled + '░' * (total - filled)

        if percent < 0.3:
            color = Fore.RED
        elif percent < 0.7:
            color = Fore.YELLOW
        else:
            color = Fore.GREEN

        print(f'\r{color}{bar}{Style.RESET_ALL} {i}%', end='')
        time.sleep(0.05)

    print('\n' + Fore.GREEN + '✅ Загрузка завершена!' + Style.RESET_ALL)


def demo_user_prompt():
    """Демонстрация цветного приглашения ввода"""
    print('\n' + '=' * 50)
    print('ЦВЕТНОЙ ПРИГЛАШЕНИЕ К ВВОДУ')
    print('=' * 50)

    name = input(Fore.CYAN + 'Введите ваше имя: ' + Style.RESET_ALL)
    age = input(Fore.YELLOW + 'Введите ваш возраст: ' + Style.RESET_ALL)

    print(Fore.GREEN + f'\nПривет, {name}! Тебе {age} лет.' + Style.RESET_ALL)


def demo_table():
    """Демонстрация цветной таблицы"""
    print('\n' + '=' * 50)
    print('ЦВЕТНАЯ ТАБЛИЦА')
    print('=' * 50)

    headers = ['ID', 'Имя', 'Статус']
    data = [
        (1, 'Иванов', 'активен'),
        (2, 'Петров', 'заблокирован'),
        (3, 'Сидоров', 'активен'),
        (4, 'Кузнецов', 'удален'),
    ]

    # Заголовки
    print(
        Fore.CYAN
        + Style.BRIGHT
        + f'{headers[0]:<5} {headers[1]:<15} {headers[2]:<12}'
        + Style.RESET_ALL
    )
    print('-' * 35)

    # Данные
    for id_, name, status in data:
        if status == 'активен':
            status_color = Fore.GREEN
        elif status == 'заблокирован':
            status_color = Fore.YELLOW
        else:
            status_color = Fore.RED

        print(
            f'{id_:<5} {name:<15} {status_color}{status:<12}{Style.RESET_ALL}'
        )


# ============================================================
# 5. РАБОТА СО СТАНДАРТНЫМИ ПОТОКАМИ
# ============================================================


def demo_stderr():
    """Демонстрация вывода в stderr"""
    import sys

    print('\n' + '=' * 50)
    print('ВЫВОД В STDERR')
    print('=' * 50)

    # Вывод ошибки в stderr
    print(Fore.RED + 'Критическая ошибка!' + Style.RESET_ALL, file=sys.stderr)

    # Инициализация для stderr
    init(autoreset=True, autoreset_on_stderr=True)
    print(Fore.RED + 'Это тоже в stderr' + Style.RESET_ALL, file=sys.stderr)


def demo_wrapper():
    """Демонстрация обертки AnsiToWin32"""
    print('\n' + '=' * 50)
    print('ОБЕРТКА ANSITOWIN32')
    print('=' * 50)

    # Создаем обертку для stdout
    wrapper = AnsiToWin32(sys.stdout)

    # Вывод через обертку
    wrapper.write(Fore.GREEN + 'Текст через обертку' + Style.RESET_ALL + '\n')


# ============================================================
# 6. ОБРАБОТКА РАЗНЫХ СИТУАЦИЙ
# ============================================================


def demo_reset():
    """Демонстрация сброса стилей"""
    print('\n' + '=' * 50)
    print('СБРОС СТИЛЕЙ')
    print('=' * 50)

    # Без сброса
    print(Fore.RED + 'Красный текст')
    print('Этот текст тоже будет красным! (ошибка)')
    print(Style.RESET_ALL + 'А теперь обычный')

    # С autoreset
    init(autoreset=True)
    print(Fore.BLUE + 'Синий текст')
    print('Этот текст уже обычный (спасибо autoreset)')


def demo_color_support():
    """Проверка поддержки цветов в терминале"""
    print('\n' + '=' * 50)
    print('ПРОВЕРКА ПОДДЕРЖКИ ЦВЕТОВ')
    print('=' * 50)

    # Флаг, поддерживает ли терминал цвета
    if hasattr(sys.stdout, 'isatty') and sys.stdout.isatty():
        print(Fore.GREEN + '✅ Терминал поддерживает цвета' + Style.RESET_ALL)
    else:
        print(
            Fore.YELLOW + '⚠️ Терминал не поддерживает цвета' + Style.RESET_ALL
        )


# ============================================================
# 7. ПРОДВИНУТЫЕ ПРИМЕРЫ
# ============================================================


def demo_spinner():
    """Демонстрация цветного спиннера загрузки"""
    print('\n' + '=' * 50)
    print('ЦВЕТНОЙ СПИННЕР')
    print('=' * 50)

    import itertools
    import time

    spinner = itertools.cycle([
        '⠋',
        '⠙',
        '⠹',
        '⠸',
        '⠼',
        '⠴',
        '⠦',
        '⠧',
        '⠇',
        '⠏',
    ])

    for _ in range(50):
        sys.stdout.write(
            f'\r{Fore.CYAN}{next(spinner)}{Style.RESET_ALL} Загрузка...'
        )
        sys.stdout.flush()
        time.sleep(0.05)

    print(f'\r{Fore.GREEN}✅ Готово!{Style.RESET_ALL}' + ' ' * 20)


def demo_rainbow_text():
    """Демонстрация радужного текста"""
    print('\n' + '=' * 50)
    print('РАДУЖНЫЙ ТЕКСТ')
    print('=' * 50)

    text = 'РАДУЖНЫЙ ТЕКСТ'
    colors = [
        Fore.RED,
        Fore.YELLOW,
        Fore.GREEN,
        Fore.CYAN,
        Fore.BLUE,
        Fore.MAGENTA,
    ]

    result = ''
    for i, char in enumerate(text):
        result += colors[i % len(colors)] + char

    print(result + Style.RESET_ALL)


# ============================================================
# 8. MAIN - ЗАПУСК ВСЕХ ДЕМО
# ============================================================


def main():
    """Запуск всех демонстраций"""
    print('\n' + '=' * 60)
    print(' ' * 15 + 'COLORAMA - ПОЛНОЕ РУКОВОДСТВО')
    print('=' * 60)

    # Инициализация с autoreset
    init(autoreset=True)

    # Демонстрации
    demo_basic_colors()
    demo_bright_colors()
    demo_background_colors()
    demo_text_styles()
    demo_combinations()
    demo_logger()
    demo_progress_bar()
    demo_user_prompt()
    demo_table()
    demo_stderr()
    demo_wrapper()
    demo_reset()
    demo_color_support()
    demo_spinner()
    demo_rainbow_text()

    print('\n' + '=' * 60)
    print(Fore.GREEN + '✅ Все демонстрации завершены!' + Style.RESET_ALL)
    print('=' * 60 + '\n')


if __name__ == '__main__':
    main()
