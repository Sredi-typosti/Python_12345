"""Лабораторная работа №5. Вариант 15 — «Зоны безопасности».

ООП-модель зон безопасности и контроллера, оконное приложение на Tkinter.

Запуск приложения:        python lab_05_variant15.py
Проверка модели без GUI:  python lab_05_variant15.py --test
"""

import sys

# Модель предметной области не зависит от tkinter;
# библиотека нужна только для окна приложения.
try:
    import tkinter as tk
    from tkinter import ttk, messagebox
    TK_OK = True
except ImportError:          # среда без Tkinter (например, сервер без GUI)
    TK_OK = False


# ------------------------------------------------------------------
# Модель предметной области (классы модели не импортируют tkinter)
# ------------------------------------------------------------------

class Zone:
    """Прямоугольная зона с уровнем опасности (базовый класс иерархии).

    Инкапсуляция: координаты и уровень опасности доступны только
    через свойства с проверкой корректности значений.
    """

    def __init__(self, name, x1, y1, x2, y2, level):
        self.name = name
        self.bounds = (x1, y1, x2, y2)  # вызовется property-setter с проверкой
        self.level = level              # вызовется property-setter с проверкой

    # --- инкапсуляция: свойства с проверкой значений ------------------
    @property
    def bounds(self):
        """Границы зоны (x1, y1, x2, y2)."""
        return self._bounds

    @bounds.setter
    def bounds(self, value):
        x1, y1, x2, y2 = value
        if x1 >= x2 or y1 >= y2:
            raise ValueError("Неверные границы зоны: требуется x1 < x2 и y1 < y2")
        self._bounds = (float(x1), float(y1), float(x2), float(y2))

    @property
    def level(self):
        """Уровень опасности, 0…100."""
        return self._level

    @level.setter
    def level(self, value):
        if not 0 <= value <= 100:
            raise ValueError("Уровень опасности должен быть в диапазоне 0…100")
        self._level = float(value)

    # --- поведение ----------------------------------------------------
    def contains(self, x, y):
        """True, если точка (x, y) лежит внутри зоны (границы включаются)."""
        x1, y1, x2, y2 = self._bounds
        return x1 <= x <= x2 and y1 <= y <= y2

    def __str__(self):
        x1, y1, x2, y2 = self._bounds
        return (f"Зона «{self.name}»: [{x1:g}, {y1:g}] – [{x2:g}, {y2:g}], "
                f"уровень опасности {self._level:g}")


class WarningZone(Zone):
    """Зона предупреждения: движение разрешено, нарушение фиксируется."""

    def reaction(self):
        """Код реакции контроллера (полиморфный метод)."""
        return "warning"

    def message(self):
        """Сообщение для журнала."""
        return f"Предупреждение: робот в зоне «{self.name}»"


class StopZone(Zone):
    """Запретная зона: перемещение внутрь блокируется контроллером."""

    def reaction(self):
        return "stop"

    def message(self):
        return f"АВАРИЯ: вход в запретную зону «{self.name}» заблокирован"


class SafetyController:
    """Контроллер безопасности: хранит зоны и положение робота,
    проверяет состояние и ведёт журнал событий."""

    def __init__(self, zones, start_x, start_y, step=10.0):
        self.zones = list(zones)
        self.start = (float(start_x), float(start_y))
        self.step = step
        self.x = float(start_x)     # текущие координаты робота
        self.y = float(start_y)
        self.status = "normal"      # normal | warning | stop
        self.violations = 0         # число зафиксированных нарушений
        self.events = []            # журнал событий модели

    def _log(self, text):
        self.events.append(text)

    def check(self):
        """Возвращает (код_реакции, зона) для текущего положения робота.

        Полиморфизм: конкретная реакция определяется методом reaction()
        того класса зоны, в которой находится робот.
        """
        for zone in self.zones:
            if zone.contains(self.x, self.y):
                return zone.reaction(), zone
        return "normal", None

    def move_to(self, nx, ny):
        """Пытается переместить робота в точку (nx, ny).

        Вход в StopZone блокируется: робот остаётся на месте,
        состояние становится 'stop', попытка фиксируется в журнале.
        Возвращает True, если перемещение состоялось.
        """
        for zone in self.zones:
            if zone.contains(nx, ny) and zone.reaction() == "stop":
                self.status = "stop"
                self._log(zone.message())
                return False
        self.x, self.y = float(nx), float(ny)
        reaction, zone = self.check()
        self.status = reaction
        if zone is not None:
            self.violations += 1
        self._log(zone.message() if zone is not None
                  else f"Робот перемещён в точку ({self.x:g}, {self.y:g})")
        return True

    def move(self, dx, dy):
        """Относительное перемещение на (dx, dy) с проверкой зон."""
        return self.move_to(self.x + dx, self.y + dy)

    def reset(self):
        """Сброс состояния робота, статуса и журнала."""
        self.x, self.y = self.start
        self.status = "normal"
        self.violations = 0
        self.events = []

    def __str__(self):
        return f"Робот в точке ({self.x:g}, {self.y:g}), состояние: {self.status}"


def _self_test():
    """Проверка работы модели без графического интерфейса."""
    zones = [
        WarningZone("Тестовая зона", 0, 0, 100, 100, 40),
        StopZone("Запретная зона", 150, 150, 250, 250, 100),
    ]
    ctrl = SafetyController(zones, start_x=300, start_y=300)
    print("Печать объектов модели (__str__):")
    for z in zones:
        print(" ", z)

    ctrl.move(-120, -120)      # попытка входа в запретную зону
    print("\nПосле блокировки:", ctrl, "| нарушений:", ctrl.violations)

    ctrl.move(-200, -200)      # вход в зону предупреждения
    print("После входа в WarningZone:", ctrl, "| нарушений:", ctrl.violations)

    ctrl.move(-50, 150)        # выход из зон
    print("После выхода из зон:", ctrl)

    # Проверка инкапсуляции: некорректные значения отклоняются
    for factory in (lambda: WarningZone("Bad", 10, 10, 5, 20, 50),
                    lambda: WarningZone("Bad", 0, 0, 10, 10, 150)):
        try:
            factory()
        except ValueError as err:
            print("Отклонено свойством:", err)

    print("\nЖурнал событий:")
    print("\n".join(ctrl.events))


if TK_OK:

    class SafetyApp(tk.Tk):
        """Главное окно приложения (наследник tk.Tk).

        Содержит только интерфейс: не выполняет расчётов модели,
        а передаёт команды объекту SafetyController и отображает его состояние.
        """

        FIELD_W, FIELD_H = 500, 400      # размер холста, пикселей
        R = 10                           # радиус робота, пикселей

        STATUS_TEXT = {"normal": "Состояние: норма",
                       "warning": "Состояние: предупреждение",
                       "stop": "Состояние: АВАРИЯ"}
        STATUS_COLOR = {"normal": "#c8f7c5",
                        "warning": "#ffe97a",
                        "stop": "#ff9d9d"}

        def __init__(self, controller):
            super().__init__()
            self.title("ЛР №5, вариант 15 — Зоны безопасности")
            self.resizable(False, False)
            self.controller = controller
            self.status_var = tk.StringVar(value=self.STATUS_TEXT["normal"])
            self._build_widgets()
            # управление роботом стрелками клавиатуры
            for key in ("<Left>", "<Right>", "<Up>", "<Down>"):
                self.bind(key, self._on_key)
            self._refresh()

        # ----- построение интерфейса ----------------------------------
        def _build_widgets(self):
            self.canvas = tk.Canvas(self, width=self.FIELD_W,
                                    height=self.FIELD_H, bg="white")
            self.canvas.grid(row=0, column=0, padx=5, pady=5)
            self.canvas.bind("<B1-Motion>", self._on_drag)

            panel = ttk.LabelFrame(self, text="Управление")
            panel.grid(row=0, column=1, sticky="n", padx=5, pady=5)

            # индикатор состояния: зелёный / жёлтый / красный
            self.status_label = tk.Label(panel, textvariable=self.status_var,
                                         width=26, anchor="w")
            self.status_label.pack(fill="x", pady=4)

            ttk.Label(panel,
                      text="Перемещение (кнопки, стрелки или мышь):").pack(anchor="w")
            for text, dx, dy in (("◄ Влево", -1, 0), ("► Вправо", 1, 0),
                                 ("▲ Вверх", 0, -1), ("▼ Вниз", 0, 1)):
                ttk.Button(panel, text=text,
                           command=lambda dx=dx, dy=dy: self._try_move(dx, dy)
                           ).pack(fill="x", pady=2)

            ttk.Button(panel, text="Сброс", command=self._reset
                       ).pack(fill="x", pady=(10, 2))

            ttk.Label(panel, text="Журнал событий:").pack(anchor="w", pady=(8, 2))
            self.log = tk.Text(panel, width=32, height=12, state="disabled")
            self.log.pack()

        # ----- обработчики событий ------------------------------------
        def _try_move(self, dx, dy):
            """Перемещение робота на один шаг; при блокировке — предупреждение."""
            if not self.controller.move(dx * self.controller.step,
                                        dy * self.controller.step):
                messagebox.showwarning("Авария", self.controller.events[-1])
            self._refresh()

        def _on_key(self, event):
            steps = {"Left": (-1, 0), "Right": (1, 0),
                     "Up": (0, -1), "Down": (0, 1)}
            dx, dy = steps[event.keysym]
            self._try_move(dx, dy)

        def _on_drag(self, event):
            """Перемещение робота мышью (с зажатой левой кнопкой)."""
            if not self.controller.move_to(event.x, event.y):
                messagebox.showwarning("Авария", self.controller.events[-1])
            self._refresh()

        def _reset(self):
            self.controller.reset()
            self._refresh()

        # ----- отрисовка ----------------------------------------------
        def _refresh(self):
            cv, c = self.canvas, self.controller
            cv.delete("all")

            # зоны: полиморфизм — цвет и подпись зависят от класса зоны
            for z in c.zones:
                x1, y1, x2, y2 = z.bounds
                if z.reaction() == "stop":
                    fill, outline, label = "#ffb3b3", "darkred", "ЗАПРЕТ"
                else:
                    fill, outline, label = "#ffe97a", "darkorange", "ВНИМАНИЕ"
                cv.create_rectangle(x1, y1, x2, y2, fill=fill,
                                    outline=outline, width=2)
                cv.create_text((x1 + x2) / 2, (y1 + y2) / 2, text=label,
                               font=("Arial", 9, "bold"))

            # робот
            cv.create_oval(c.x - self.R, c.y - self.R,
                           c.x + self.R, c.y + self.R,
                           fill="#2f88ff", outline="black")

            # индикатор состояния и счётчик нарушений
            self.status_label.configure(bg=self.STATUS_COLOR[c.status])
            self.status_var.set(f"{self.STATUS_TEXT[c.status]}"
                                f"   нарушений: {c.violations}")

            # журнал (показываем последние 200 строк)
            self.log.configure(state="normal")
            self.log.delete("1.0", "end")
            self.log.insert("1.0", "\n".join(c.events[-200:]))
            self.log.see("end")
            self.log.configure(state="disabled")


def main():
    """Создание модели и запуск приложения."""
    zones = [
        WarningZone("Коридор склада", 60, 60, 190, 160, 40),
        WarningZone("Погрузочная зона", 300, 250, 440, 340, 60),
        StopZone("Работающий станок", 220, 120, 330, 230, 100),
    ]
    controller = SafetyController(zones, start_x=460, start_y=50, step=10)
    app = SafetyApp(controller)
    app.mainloop()


if __name__ == "__main__":
    if "--test" in sys.argv:
        _self_test()
    elif TK_OK:
        main()
    else:
        print("Tkinter недоступен: используйте режим проверки модели (--test).")
