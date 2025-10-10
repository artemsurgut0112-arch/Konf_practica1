import tkinter as tk
from tkinter import scrolledtext, messagebox
import os
import sys
import argparse


class VFSEmulator:
    def __init__(self, root):
        self.root = root
        self.root.title("VFS")  # Заголовок окна содержит имя VFS

        # Параметры конфигурации
        self.vfs_path = None
        self.startup_script = None
        self.user_prompt = None

        # Текущая директория
        self.current_dir = os.getcwd()

        # Создание интерфейса
        self.create_widgets()

        # Парсинг аргументов командной строки
        self.parse_arguments()

        # Отладочный вывод конфигурации
        self.debug_output_config()

        # Выполнение стартового скрипта
        self.execute_startup_script()

    def create_widgets(self):
        """Создание элементов интерфейса"""
        # Поле вывода
        self.output = scrolledtext.ScrolledText(self.root, wrap=tk.WORD, width=80, height=20)
        self.output.pack(padx=10, pady=10)
        self.output.insert(tk.END, "Добро пожаловать в VFS!\n")
        self.output.config(state=tk.DISABLED)

        # Поле ввода
        self.entry = tk.Entry(self.root, width=80)
        self.entry.pack(padx=10, pady=5)
        self.entry.focus()

        # Привязка Enter к обработчику
        self.entry.bind("<Return>", self.execute_command)

    def parse_arguments(self):
        """Парсинг параметров командной строки"""
        parser = argparse.ArgumentParser(description='Эмулятор VFS с графическим интерфейсом')
        parser.add_argument('--vfs', type=str, help='Путь к физическому расположению VFS')
        parser.add_argument('--script', type=str, help='Путь к стартовому скрипту')

        # Используем только известные аргументы, чтобы избежать ошибок в GUI
        args, _ = parser.parse_known_args()

        self.vfs_path = args.vfs
        self.startup_script = args.script

    def debug_output_config(self):
        """Отладочный вывод всех заданных параметров"""
        self.print_output("=== КОНФИГУРАЦИЯ ЭМУЛЯТОРА ===")
        self.print_output(f"Путь к VFS: {self.vfs_path}")
        self.print_output(f"Путь к стартовому скрипту: {self.startup_script}")
        self.print_output("================================\n")

    def execute_startup_script(self):
        """Выполнение стартового скрипта"""
        if not self.startup_script:
            return

        if not os.path.exists(self.startup_script):
            self.print_output(f"ОШИБКА: Стартовый скрипт '{self.startup_script}' не найден\n")
            return

        try:
            with open(self.startup_script, 'r', encoding='utf-8') as f:
                lines = f.readlines()

            for line_num, line in enumerate(lines, 1):
                line = line.strip()
                # Пропускаем пустые строки и комментарии (начинающиеся с #)
                if not line or line.startswith('#'):
                    continue

                # Имитация диалога - показываем ввод
                self.print_output(f"[СКРИПТ:{line_num}] $ {line}")

                # Выполняем команду
                success = self.process_command(line)

                if not success:
                    self.print_output(f"ОШИБКА: Ошибка выполнения на строке {line_num}\n")
                    # Пропускаем ошибочные строки и продолжаем выполнение
                    continue

                self.print_output("")  # Пустая строка для разделения

            self.print_output("Стартовый скрипт выполнен\n")

        except Exception as e:
            self.print_output(f"ОШИБКА при выполнении стартового скрипта: {e}\n")

    def print_output(self, text):
        """Вывод текста в поле вывода"""
        self.output.config(state=tk.NORMAL)
        self.output.insert(tk.END, text + "\n")
        self.output.config(state=tk.DISABLED)
        self.output.see(tk.END)

    def parse_command(self, command_line):
        """Парсер команд (простой, разделяет по пробелам)"""
        parts = command_line.strip().split()
        if not parts:
            return None, []
        cmd = parts[0]
        args = parts[1:]
        return cmd, args

    def process_command(self, command_line):
        """Обработка одной команды"""
        cmd, args = self.parse_command(command_line)
        if not cmd:
            return True

        try:
            if cmd == "ls":
                path = args[0] if args else self.current_dir
                if not os.path.isabs(path):
                    path = os.path.join(self.current_dir, path)
                if os.path.exists(path) and os.path.isdir(path):
                    files = os.listdir(path)
                    self.print_output("\n".join(files))
                else:
                    self.print_output(f"ls: нет такого каталога: {args[0]}")
                    return False

            elif cmd == "cd":
                if args:
                    path = args[0]
                    if not os.path.isabs(path):
                        path = os.path.join(self.current_dir, path)
                    if os.path.exists(path) and os.path.isdir(path):
                        self.current_dir = os.path.abspath(path)
                        self.print_output(f"Текущая директория: {self.current_dir}")
                    else:
                        self.print_output(f"cd: нет такого каталога: {args[0]}")
                        return False
                else:
                    self.current_dir = os.path.expanduser("~")
                    self.print_output(f"Текущая директория: {self.current_dir}")

            elif cmd == "exit":
                self.print_output("Выход из VFS...")
                self.root.after(1000, self.root.destroy)  # Задержка для отображения сообщения
                return True

            else:
                self.print_output(f"Неизвестная команда: {cmd}")
                return False

            return True

        except Exception as e:
            self.print_output(f"Ошибка выполнения: {e}")
            return False

    def execute_command(self, event=None):
        """Обработчик команд из интерфейса"""
        command_line = self.entry.get()
        self.entry.delete(0, tk.END)

        if command_line.strip():
            self.print_output(f"> {command_line}")
            self.process_command(command_line)


def create_test_scripts():
    """Создание тестовых скриптов для демонстрации работы"""
    scripts = {
        "test_demo.sh": """#!/bin/bash
# Демонстрационный скрипт для тестирования эмулятора
echo "Начало выполнения демо-скрипта"
ls
cd /tmp
ls
echo "Завершение демо-скрипта"
""",

        "test_with_errors.sh": """#!/bin/bash
# Скрипт с ошибочными командами для тестирования обработки ошибок
echo "Скрипт с тестовыми ошибками"
ls
cd /nonexistent_directory  # Эта команда должна вызвать ошибку
ls /home  # Эта команда должна выполниться несмотря на предыдущую ошибку
echo "Скрипт завершен"
""",

        "test_comments.sh": """#!/bin/bash
# Скрипт с комментариями
echo "Проверка обработки комментариев"

# Этот комментарий должен быть пропущен
ls

# Еще один комментарий
cd /var

# Финальный комментарий
echo "Все комментарии обработаны корректно"
"""
    }

    for filename, content in scripts.items():
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"Создан тестовый скрипт: {filename}")
        except Exception as e:
            print(f"Ошибка создания скрипта {filename}: {e}")


def main():
    """Основная функция"""
    # Создание тестовых скриптов (для демонстрации)
    create_test_scripts()

    # Создание и запуск GUI
    root = tk.Tk()
    app = VFSEmulator(root)
    root.mainloop()


if __name__ == "__main__":
    main()