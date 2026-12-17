"""Лабораторная работа №6. Вариант 15.
Моделирование разряда и оценки заряда (SoC) аккумулятора.

Численное интегрирование ОДУ состояния заряда (solve_ivp),
расчет напряжения на клеммах, поиск времени отсечки по порогу
U_min (события solve_ivp) и визуализация результатов (Matplotlib).

Запуск: python lab6_variant15.py
"""

import numpy as np
from scipy.integrate import solve_ivp
import matplotlib
matplotlib.use('Agg')  # сохранение графика в файл без окна
import matplotlib.pyplot as plt

# ------------------------------------------------------------------
# Параметры модели (вариант 15)
# ------------------------------------------------------------------
Q_NOM = 5.0       # номинальная емкость, А*ч
U0 = 3.2          # базовое напряжение, В
A_COEF = 0.8      # линейный коэффициент модели напряжения, В
B_COEF = 0.15     # логарифмический коэффициент, В
R_IN = 0.04       # внутреннее сопротивление, Ом
U_MIN = 3.0       # порог напряжения отсечки, В
T_MAIN = 4500.0   # основной интервал моделирования по заданию, с
T_EXT = 9000.0    # расширенный интервал (поиск момента отсечки), с


def load_current(t):
    """Ток нагрузки I(t), А: I(t) = 3.0 + 1.5*sin(0.005*t)."""
    return 3.0 + 1.5 * np.sin(0.005 * t)


def soc_rhs(t, soc):
    """Правая часть ОДУ: dSoC/dt = -I(t) / (3600*Q_nom)."""
    return [-load_current(t) / (3600.0 * Q_NOM)]


def voltage(t, soc):
    """Напряжение на клеммах U(t), В:
    U = U0 + A*SoC - B*ln(1.05 - SoC) - I(t)*R_in.
    """
    return (U0 + A_COEF * soc - B_COEF * np.log(1.05 - soc)
            - load_current(t) * R_IN)


def cutoff_event(t, soc):
    """Событие: напряжение достигает порога отсечки U_MIN."""
    return voltage(t, soc[0]) - U_MIN


cutoff_event.terminal = True   # остановка при срабатывании
cutoff_event.direction = -1    # пересечение сверху вниз


def run_model(t_end):
    """Интегрирует модель разряда на интервале [0, t_end].

    Возвращает (t, soc, u, t_cut): массивы времени, SoC, напряжения
    и момент отсечки t_cut (None, если порог не достигнут).
    """
    sol = solve_ivp(
        soc_rhs, (0.0, t_end), [1.0],
        method='RK45',           # метод Дормана-Принса 4(5) порядка
        max_step=1.0,            # мелкий шаг для точного события
        rtol=1e-9, atol=1e-12,   # высокая точность
        events=cutoff_event,
        dense_output=True,
    )
    t = sol.t
    soc = sol.y[0]
    u = voltage(t, soc)
    t_cut = float(sol.t_events[0][0]) if len(sol.t_events[0]) else None
    return t, soc, u, t_cut


def main():
    """Полный расчет по заданию и построение графиков."""
    print('=== МОДЕЛИРОВАНИЕ РАЗРЯДА АККУМУЛЯТОРА (ВАРИАНТ 15) ===')
    print(f'Параметры: Q_nom = {Q_NOM} А*ч, U0 = {U0} В, A = {A_COEF} В, '
          f'B = {B_COEF} В, R_in = {R_IN} Ом')
    print(f'Ток: I(t) = 3.0 + 1.5*sin(0.005*t) А, порог U_min = {U_MIN} В')
    print('-' * 60)

    # 1) Основной интервал из задания: t = 0..4500 с
    t1, soc1, u1, cut1 = run_model(T_MAIN)
    avg1 = float(np.mean(load_current(t1)))
    print(f'Основной интервал t = 0..{T_MAIN:g} с:')
    print(f'  SoC(0)     = {soc1[0] * 100:.2f} %')
    print(f'  SoC(конец) = {soc1[-1] * 100:.2f} %')
    print(f'  U(0)       = {u1[0]:.4f} В')
    print(f'  U(конец)   = {u1[-1]:.4f} В')
    print(f'  Средний ток за интервал: {avg1:.3f} А')
    if cut1 is None:
        print('  Порог U_min за интервал НЕ достигнут.')
    print('-' * 60)

    # 2) Расширенный прогон: интегрируем до события отсечки
    t2, soc2, u2, cut2 = run_model(T_EXT)
    if cut2 is not None:
        soc_cut = float(np.interp(cut2, t2, soc2))
        print('Расширенный интервал (интегрирование до отсечки):')
        print(f'  t_cutoff = {cut2:.1f} с ({cut2 / 60:.1f} мин, '
              f'{cut2 / 3600:.2f} ч)')
        print(f'  SoC в момент отсечки = {soc_cut * 100:.2f} %')
        print(f'  U в момент отсечки   = {voltage(cut2, soc_cut):.4f} В')
    else:
        print(f'Порог не достигнут даже за {T_EXT:g} с.')
    print('-' * 60)

    # 3) Графики: SoC(t) и U(t) с порогом отсечки
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9, 7), sharex=True)

    ax1.plot(t1, soc1 * 100, 'b-', linewidth=2, label='SoC(t)')
    ax1.axhline(20, color='gray', linestyle=':', linewidth=1,
                label='Уровень 20 %')
    ax1.set_ylabel('Заряд SoC, %')
    ax1.set_title('Разряд аккумулятора: SoC(t) и U(t), вариант 15')
    ax1.grid(True, linestyle='--', alpha=0.7)
    ax1.legend(loc='upper right', fontsize=9)

    ax2.plot(t1, u1, 'g-', linewidth=2, label='U(t)')
    ax2.axhline(U_MIN, color='r', linestyle='--', linewidth=1.5,
                label=f'Порог отсечки U_min = {U_MIN} В')
    if cut2 is not None:
        ax2.plot(t2, u2, 'g-', alpha=0.35,
                 label='U(t), продленный интервал')
        ax2.scatter([cut2], [U_MIN], color='red', zorder=5, s=60,
                    label=f't_cutoff = {cut2:.0f} с')
    ax2.set_xlabel('Время t, с')
    ax2.set_ylabel('Напряжение U, В')
    ax2.grid(True, linestyle='--', alpha=0.7)
    ax2.legend(loc='upper right', fontsize=9)

    plt.tight_layout()
    plt.savefig('lab6_variant15_graph.png', dpi=150)


if __name__ == '__main__':
    main()
