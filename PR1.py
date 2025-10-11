import zipfile
import base64
import os
import tkinter as tk
from tkinter import scrolledtext
import argparse
from collections import deque

class VFSNode:
    def __init__(self, name, is_file=False, content=None):
        self.name = name
        self.is_file = is_file
        self.content = content
        self.children = {} if not is_file else None
        self.parent = None

    def add_child(self, child):
        """Добавление дочернего узла"""
        if not self.is_file:
            child.parent = self
            self.children[child.name] = child

class VirtualFileSystem:
    def __init__(self):
        self.root = VFSNode("", is_file=False)
        self.current_dir = self.root
        self.create_default_vfs()

    def create_default_vfs(self):
        """Создает простую тестовую VFS"""
        home = VFSNode("home", is_file=False)
        user = VFSNode("user", is_file=False)
        docs = VFSNode("documents", is_file=False)

        # Файлы для тестирования head/tail
        multiline_content = """Line 1: First line
Line 2: Second line  
Line 3: Third line
Line 4: Fourth line
Line 5: Fifth line
Line 6: Sixth line
Line 7: Seventh line
Line 8: Eighth line
Line 9: Ninth line
Line 10: Tenth line""".encode('utf-8')

        self.root.add_child(home)
        home.add_child(user)
        user.add_child(docs)

        docs.add_child(VFSNode("multiline.txt", is_file=True, content=multiline_content))
        docs.add_child(VFSNode("short.txt", is_file=True, content=b"Single line file"))
        user.add_child(VFSNode("config.conf", is_file=True, content=b"host=localhost\nport=8080"))

    def list_directory(self, path=None):
        """ls - список содержимого"""
        target = self._resolve_path(path) if path else self.current_dir
        if target and not target.is_file:
            items = [name + '/' for name, node in target.children.items() if not node.is_file]
            items += [name for name, node in target.children.items() if node.is_file]
            return sorted(items)
        return None

    def change_directory(self, path):
        """cd - смена директории"""
        if path == "/":
            self.current_dir = self.root
            return True
        elif path == "..":
            if self.current_dir.parent:
                self.current_dir = self.current_dir.parent
                return True
            return False

        target = self._resolve_path(path)
        if target and not target.is_file:
            self.current_dir = target
            return True
        return False

    def get_current_path(self):
        """pwd - текущий путь"""
        path = []
        current = self.current_dir
        while current and current.name:
            path.append(current.name)
            current = current.parent
        return '/' + '/'.join(reversed(path)) if path else '/'

    def read_file_lines(self, path):
        """Чтение файла как списка строк"""
        target = self._resolve_path(path)
        if target and target.is_file and target.content:
            try:
                return target.content.decode('utf-8').splitlines()
            except:
                return None
        return None

    def _resolve_path(self, path):
        """Разрешение пути"""
        if not path:
            return self.current_dir

        if path.startswith('/'):
            current = self.root
            path = path[1:]
        else:
            current = self.current_dir

        parts = [p for p in path.split('/') if p]
        for part in parts:
            if part == "..":
                if current.parent:
                    current = current.parent
            elif part in current.children:
                current = current.children[part]
            else:
                return None
        return current

class VFSEmulator:
    def __init__(self, root):
        self.root = root
        self.root.title("VFS Emulator")

        self.vfs = VirtualFileSystem()
        self.command_history = deque(maxlen=50)
        self.history_index = -1

        self.create_widgets()
        self.print_output("VFS Emulator ready. Type 'help' for commands.")

    def create_widgets(self):
        """Создание GUI"""
        self.output = scrolledtext.ScrolledText(self.root, width=80, height=20)
        self.output.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
        self.output.config(state=tk.DISABLED)

        input_frame = tk.Frame(self.root)
        input_frame.pack(fill=tk.X, padx=10, pady=5)

        self.path_label = tk.Label(input_frame, text="/", font=("Arial", 10, "bold"))
        self.path_label.pack(side=tk.LEFT)

        self.entry = tk.Entry(input_frame, width=60)
        self.entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        self.entry.focus()

        self.entry.bind("<Return>", self.execute_command)
        self.entry.bind("<Up>", self.history_previous)
        self.entry.bind("<Down>", self.history_next)

    def print_output(self, text):
        """Вывод текста"""
        self.output.config(state=tk.NORMAL)
        self.output.insert(tk.END, text + "\n")
        self.output.config(state=tk.DISABLED)
        self.output.see(tk.END)

    def update_path_label(self):
        """Обновление отображения пути"""
        self.path_label.config(text=self.vfs.get_current_path() + " $")

    def execute_command(self, event=None):
        """Обработка команды"""
        cmd = self.entry.get().strip()
        self.entry.delete(0, tk.END)

        if cmd:
            self.command_history.appendleft(cmd)
            self.history_index = -1
            self.print_output(f"$ {cmd}")
            self.process_command(cmd)
            self.update_path_label()

    def history_previous(self, event=None):
        """История: предыдущая команда"""
        if self.command_history and self.history_index < len(self.command_history) - 1:
            self.history_index += 1
            self.entry.delete(0, tk.END)
            self.entry.insert(0, self.command_history[self.history_index])
        return "break"

    def history_next(self, event=None):
        """История: следующая команда"""
        if self.command_history and self.history_index > 0:
            self.history_index -= 1
            self.entry.delete(0, tk.END)
            self.entry.insert(0, self.command_history[self.history_index])
        return "break"

    def process_command(self, command_line):
        """Обработка всех команд"""
        parts = command_line.strip().split()
        if not parts:
            return

        cmd, args = parts[0], parts[1:]

        try:
            if cmd == "ls":
                items = self.vfs.list_directory(args[0] if args else None)
                if items is not None:
                    self.print_output("\n".join(items))
                else:
                    self.print_output("ls: directory not found")

            elif cmd == "cd":
                path = args[0] if args else "/"
                if self.vfs.change_directory(path):
                    self.print_output(f"Changed to: {self.vfs.get_current_path()}")
                else:
                    self.print_output(f"cd: {path}: No such directory")

            elif cmd == "pwd":
                self.print_output(self.vfs.get_current_path())

            elif cmd == "cat":
                if args:
                    lines = self.vfs.read_file_lines(args[0])
                    if lines:
                        self.print_output("\n".join(lines))
                    else:
                        self.print_output(f"cat: {args[0]}: No such file")
                else:
                    self.print_output("cat: missing filename")

            elif cmd == "head":
                self._head_command(args)

            elif cmd == "tail":
                self._tail_command(args)

            elif cmd == "history":
                self._history_command(args)

            elif cmd == "help":
                self.print_output("Available commands: ls, cd, pwd, cat, head, tail, history, exit")

            elif cmd == "exit":
                self.root.quit()

            else:
                self.print_output(f"{cmd}: command not found")

        except Exception as e:
            self.print_output(f"Error: {e}")

    def _head_command(self, args):
        """head - первые строки файла"""
        if not args:
            self.print_output("head: missing filename")
            return

        n = 10
        filename = args[0]

        # Обработка head -n 5 filename
        if len(args) >= 3 and args[0] == '-n':
            try:
                n = int(args[1])
                filename = args[2]
            except:
                self.print_output("head: invalid number")
                return

        lines = self.vfs.read_file_lines(filename)
        if lines:
            for line in lines[:n]:
                self.print_output(line)
        else:
            self.print_output(f"head: {filename}: No such file")

    def _tail_command(self, args):
        """tail - последние строки файла"""
        if not args:
            self.print_output("tail: missing filename")
            return

        n = 10
        filename = args[0]

        # Обработка tail -n 5 filename
        if len(args) >= 3 and args[0] == '-n':
            try:
                n = int(args[1])
                filename = args[2]
            except:
                self.print_output("tail: invalid number")
                return

        lines = self.vfs.read_file_lines(filename)
        if lines:
            for line in lines[-n:]:
                self.print_output(line)
        else:
            self.print_output(f"tail: {filename}: No such file")

    def _history_command(self, args):
        """history - история команд"""
        n = len(self.command_history)
        if args and args[0] == '-n' and len(args) > 1:
            try:
                n = min(int(args[1]), len(self.command_history))
            except:
                self.print_output("history: invalid number")
                return

        for i, cmd in enumerate(list(self.command_history)[:n]):
            self.print_output(f"{i+1:4}  {cmd}")

def create_test_script():
    """Создает тестовый скрипт для Этапа 4"""
    script = """#!/bin/bash
echo "=== Testing Stage 4 Commands ==="

echo "1. Basic navigation:"
pwd
ls
cd home
ls
cd user/documents
pwd
ls
cd ../..
pwd

echo "2. File operations:"
cat multiline.txt
cat short.txt

echo "3. Head command:"
head multiline.txt
head -n 3 multiline.txt
head short.txt

echo "4. Tail command:"
tail multiline.txt
tail -n 3 multiline.txt
tail short.txt

echo "5. History command:"
history
ls
pwd
history -n 3

echo "6. Error handling:"
cd /invalid
head missing.txt
tail nofile.txt

echo "=== Test completed ==="
"""

    with open('test_stage4.sh', 'w') as f:
        f.write(script)
    print("Test script created: test_stage4.sh")

def main():
    create_test_script()
    root = tk.Tk()
    app = VFSEmulator(root)
    root.mainloop()

if __name__ == "__main__":
    main()