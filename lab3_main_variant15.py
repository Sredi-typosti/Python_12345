# lab3_main_variant15.py
"""Главный скрипт: анализ переходного процесса САУ (вариант 15, ЛР №3)."""

import sys

from lab3_variant15_mod import extract_subsample, build_summary_dict, find_settling_time


def main():
    # Шаг прореживания читаем из аргументов командной строки (sys.argv),
    # при отсутствии аргумента используется значение по умолчанию 2.
    step = int(sys.argv[1]) if len(sys.argv) > 1 else 2

    # Дискретизированная переходная характеристика САУ (тестовый сигнал).
    signal = [0.0, 0.4, 0.9, 1.25, 1.1, 0.98, 1.02, 1.0, 1.01]
    # Моменты времени отсчетов, с (шаг дискретизации 0.5 с).
    time_list = [i * 0.5 for i in range(len(signal))]

    # Прореживание временного ряда срезом [::step].
    subsample = extract_subsample(signal, step)
    # Показатели качества переходного процесса.
    summary = build_summary_dict(time_list, signal)
    # Первый вход сигнала в 5%-ю зону допуска.
    settle_idx = find_settling_time(signal, target_val=1.0, tol=0.05)

    print('=== АНАЛИЗ ПЕРЕХОДНОГО ПРОЦЕССА САУ ===')
    print(f'Исходный ряд ({len(signal)} отсчетов): {signal}')
    print(f'Шаг прореживания (sys.argv): {step}')
    print(f'Прореженный ряд (срез [::{step}]): {subsample}')
    print(f'Установившееся значение: {summary["target_value"]}')
    print(f'Максимальное значение сигнала: {summary["max_value"]}')
    print(f'Максимальное перерегулирование: {summary["overshoot_percent"]} %')
    print(f'Время регулирования (5%-й коридор): {summary["settling_time"]} с '
          f'(индекс отсчета {settle_idx})')


if __name__ == '__main__':
    main()
