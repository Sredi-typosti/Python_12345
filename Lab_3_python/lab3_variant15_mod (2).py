# lab3_variant15_mod.py
"""Модуль анализа переходных характеристик систем автоматического управления (САУ).

Содержит функции прореживания временного ряда, определения времени
регулирования и формирования сводного словаря показателей качества
переходного процесса. Вариант 15 (ЛР №3).
"""


def extract_subsample(time_series, step=2):
    """Прореживает временной ряд с помощью среза [::step].

    Args:
        time_series: список значений сигнала (или моментов времени).
        step: шаг прореживания (каждый step-й элемент).

    Returns:
        Новый список из каждого step-го элемента исходного ряда.
    """
    return time_series[::step]


def find_settling_time(time_series, target_val=1.0, tol=0.05):
    """Определяет индекс первого вхождения сигнала в зону допуска.

    Зона допуска задается как target_val * (1 +- tol), т.е. 5%-я зона
    вокруг установившегося значения.

    Args:
        time_series: список отсчетов сигнала.
        target_val: установившееся (заданное) значение сигнала.
        tol: относительная ширина зоны допуска (по умолчанию 5%).

    Returns:
        Индекс первого отсчета внутри зоны допуска или -1,
        если сигнал ни разу не вошел в зону.
    """
    lower = target_val * (1 - tol)
    upper = target_val * (1 + tol)
    for idx, val in enumerate(time_series):
        if lower <= val <= upper:
            return idx
    return -1


def build_summary_dict(time_list, signal_list):
    """Формирует сводный словарь показателей качества переходного процесса.

    Показатели:
        overshoot_percent — максимальное перерегулирование, %;
        settling_time     — время регулирования (первый вход в 5%-ю зону);
        max_value         — максимальное значение сигнала;
        target_value      — установившееся значение.

    Args:
        time_list: список моментов времени отсчетов.
        signal_list: список значений сигнала.

    Returns:
        Словарь показателей качества управления.
    """
    target_val = signal_list[-1]
    max_val = max(signal_list)
    overshoot = (max_val - target_val) / target_val * 100
    settle_idx = find_settling_time(signal_list, target_val=target_val)
    settling_time = time_list[settle_idx] if settle_idx >= 0 else None
    return {
        'overshoot_percent': round(overshoot, 2),
        'settling_time': settling_time,
        'settling_index': settle_idx,
        'max_value': max_val,
        'target_value': target_val,
    }


if __name__ == '__main__':
    # Блок автономной проверки модуля
    test_signal = [0.0, 0.6, 1.1, 1.4, 1.2, 1.03, 0.98, 1.0, 1.01]
    print('[Автотест модуля] Прореженный ряд:', extract_subsample(test_signal, 2))
    print('[Автотест модуля] Индекс входа в зону 5%:',
          find_settling_time(test_signal, 1.0))
    print('[Автотест модуля] Сводка:',
          build_summary_dict([i * 0.5 for i in range(len(test_signal))], test_signal))
