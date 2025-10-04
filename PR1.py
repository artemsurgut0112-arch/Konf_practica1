import tkinter as tk
from tkinter import scrolledtext
import os

# Создание одного главного окна
root = tk.Tk()
root.title("VFS")  # Заголовок окна

# Поле вывода
output = scrolledtext.ScrolledText(root, wrap=tk.WORD, width=80, height=20)
output.pack(padx=10, pady=10)
output.insert(tk.END, "Добро пожаловать в VFS!\n")

# Поле ввода
entry = tk.Entry(root, width=80)
entry.pack(padx=10, pady=5)
entry.focus()

# Текущая директория
current_dir = os.getcwd()

# Парсер команд
def parse_command(command_line):
    parts = command_line.strip().split()
    if not parts:
        return None, []
    cmd = parts[0]
    args = parts[1:]
    return cmd, args

# Обработчик команд
def execute_command(event=None):
    global current_dir

    command_line = entry.get()
    entry.delete(0, tk.END)

    cmd, args = parse_command(command_line)
    if not cmd:
        return

    output.insert(tk.END, f"> {command_line}\n")

    try:
        if cmd == "ls":
            path = args[0] if args else current_dir
            if not os.path.isabs(path):
                path = os.path.join(current_dir, path)
            if os.path.exists(path) and os.path.isdir(path):
                files = os.listdir(path)
                output.insert(tk.END, "\n".join(files) + "\n")
            else:
                output.insert(tk.END, f"ls: нет такого каталога: {args[0]}\n")
        elif cmd == "cd":
            if args:
                path = args[0]
                if not os.path.isabs(path):
                    path = os.path.join(current_dir, path)
                if os.path.exists(path) and os.path.isdir(path):
                    current_dir = os.path.abspath(path)
                    output.insert(tk.END, f"Текущая директория: {current_dir}\n")
                else:
                    output.insert(tk.END, f"cd: нет такого каталога: {args[0]}\n")
            else:
                current_dir = os.path.expanduser("~")
                output.insert(tk.END, f"Текущая директория: {current_dir}\n")
        elif cmd == "exit":
            output.insert(tk.END, "Выход из VFS...\n")
            root.destroy()
        else:
            output.insert(tk.END, f"Неизвестная команда: {cmd}\n")
    except Exception as e:
        output.insert(tk.END, f"Ошибка: {e}\n")

    output.see(tk.END)

# Привязка Enter к обработчику
entry.bind("<Return>", execute_command)

# Запуск GUI
root.mainloop()