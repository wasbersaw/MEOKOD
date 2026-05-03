import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import json
import os

class TrainingPlanner:
    def __init__(self, root):
        self.root = root
        self.root.title("Training Planner")
        self.root.geometry("800x600")
        # Файл для хранения данных
        self.data_file = "trainings.json"
        self.trainings = []
        # Создание интерфейса
        self.create_widgets()
        # Загрузка данных
        self.load_data()

    def create_widgets(self):
        # Фрейм для ввода данных
        input_frame = ttk.LabelFrame(self.root, text="Добавить тренировку", padding=10)
        input_frame.pack(fill=tk.X, padx=10, pady=5)

        # Поля ввода
        ttk.Label(input_frame, text="Дата (ДД.ММ.ГГГГ):").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.date_entry = ttk.Entry(input_frame, width=20)
        self.date_entry.grid(row=0, column=1, pady=5, padx=5)

        ttk.Label(input_frame, text="Тип тренировки:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.type_combobox = ttk.Combobox(input_frame, values=[
            "Бег", "Плавание", "Велосипед", "Силовая", "Йога", "Растяжка", "Бокс", "Другое"
        ], width=18)
        self.type_combobox.grid(row=1, column=1, pady=5, padx=5)
        self.type_combobox.set("Бег")

        ttk.Label(input_frame, text="Длительность (мин):").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.duration_entry = ttk.Entry(input_frame, width=20)
        self.duration_entry.grid(row=2, column=1, pady=5, padx=5)

        # Кнопка добавления
        add_button = ttk.Button(input_frame, text="Добавить тренировку", command=self.add_training)
        add_button.grid(row=3, column=0, columnspan=2, pady=10)

        # Фрейм для фильтрации
        filter_frame = ttk.LabelFrame(self.root, text="Фильтрация", padding=10)
        filter_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Label(filter_frame, text="По типу:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.filter_type = ttk.Combobox(filter_frame, values=[
            "Все", "Бег", "Плавание", "Велосипед", "Силовая", "Йога", "Растяжка", "Бокс", "Другое"
        ], width=18)
        self.filter_type.grid(row=0, column=1, pady=5, padx=5)
        self.filter_type.set("Все")
        self.filter_type.bind("<<ComboboxSelected>>", self.apply_filters)

        ttk.Label(filter_frame, text="По дате (ДД.ММ.ГГГГ):").grid(row=0, column=2, sticky=tk.W, pady=5, padx=10)
        self.filter_date = ttk.Entry(filter_frame, width=20)
        self.filter_date.grid(row=0, column=3, pady=5, padx=5)

        filter_button = ttk.Button(filter_frame, text="Применить", command=self.apply_filters)
        filter_button.grid(row=0, column=4, pady=5, padx=10)

        clear_filter_button = ttk.Button(filter_frame, text="Сбросить", command=self.clear_filters)
        clear_filter_button.grid(row=0, column=5, pady=5, padx=5)

        # Таблица для отображения данных
        table_frame = ttk.Frame(self.root)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Создаем Treeview
        columns = ("date", "type", "duration")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)

        # Определяем заголовки
        self.tree.heading("date", text="Дата")
        self.tree.heading("type", text="Тип тренировки")
        self.tree.heading("duration", text="Длительность (мин)")

        # Определяем ширину колонок
        self.tree.column("date", width=150)
        self.tree.column("type", width=200)
        self.tree.column("duration", width=150)

        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Кнопки управления
        button_frame = ttk.Frame(self.root)
        button_frame.pack(fill=tk.X, padx=10, pady=5)

        delete_button = ttk.Button(button_frame, text="Удалить", command=self.delete_training)
        delete_button.pack(side=tk.LEFT, padx=5)

        save_button = ttk.Button(button_frame, text="Сохранить", command=self.save_data)
        save_button.pack(side=tk.LEFT, padx=5)

    def validate_date(self, date_str):
        try:
            datetime.strptime(date_str, "%d.%m.%Y")
            return True
        except ValueError:
            return False

    def validate_duration(self, duration_str):
        try:
            duration = int(duration_str)
            return duration > 0
        except ValueError:
            return False

    def add_training(self):
        date = self.date_entry.get().strip()
        training_type = self.type_combobox.get().strip()
        duration = self.duration_entry.get().strip()

        # Валидация
        if not date or not training_type or not duration:
            messagebox.showerror("Ошибка", "Все поля должны быть заполнены!")
            return

        if not self.validate_date(date):
            messagebox.showerror("Ошибка", "Неверный формат даты! Используйте ДД.ММ.ГГГГ")
            return

        if not self.validate_duration(duration):
            messagebox.showerror("Ошибка", "Длительность должна быть положительным числом!")
            return

        # Добавление записи
        training = {
            "date": date,
            "type": training_type,
            "duration": int(duration)
        }

        self.trainings.append(training)
        self.save_data()
        self.refresh_table()

        # Очистка полей
        self.date_entry.delete(0, tk.END)
        self.duration_entry.delete(0, tk.END)

        messagebox.showinfo("Успех", "Тренировка добавлена!")

    def delete_training(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите тренировку для удаления!")
            return

        # Получаем индекс выбранной записи
        item = self.tree.item(selected[0])
        values = item['values']

        # Ищем и удаляем запись
        for i, training in enumerate(self.trainings):
            if (training["date"] == values[0] and
                    training["type"] == values[1] and
                    training["duration"] == int(values[2])):
                del self.trainings[i]
                break

        self.save_data()
        self.refresh_table()
        messagebox.showinfo("Успех", "Тренировка удалена!")

    def apply_filters(self, event=None):
        filter_type = self.filter_type.get()
        filter_date = self.filter_date.get().strip()
        filtered_trainings = self.trainings.copy()
        # Фильтрация по типу
        if filter_type != "Все":
            filtered_trainings = [t for t in filtered_trainings if t["type"] == filter_type]

        # Фильтрация по дате
        if filter_date:
            if not self.validate_date(filter_date):
                messagebox.showerror("Ошибка", "Неверный формат даты для фильтрации!")
                return
            filtered_trainings = [t for t in filtered_trainings if t["date"] == filter_date]

        self.update_table(filtered_trainings)

    def clear_filters(self):
        self.filter_type.set("Все")
        self.filter_date.delete(0, tk.END)
        self.refresh_table()

    def refresh_table(self):
        self.update_table(self.trainings)

    def update_table(self, trainings):
        # Очищаем таблицу
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Добавляем данные
        for training in sorted(trainings, key=lambda x: datetime.strptime(x["date"], "%d.%m.%Y"), reverse=True):
            self.tree.insert("", tk.END, values=(
                training["date"],
                training["type"],
                training["duration"]
            ))

    def save_data(self):
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.trainings, f, ensure_ascii=False, indent=4)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить данные: {str(e)}")

    def load_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    self.trainings = json.load(f)
                self.refresh_table()
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось загрузить данные: {str(e)}")
                self.trainings = []

if __name__ == "__main__":
    root = tk.Tk()
    app = TrainingPlanner(root)
    root.mainloop()