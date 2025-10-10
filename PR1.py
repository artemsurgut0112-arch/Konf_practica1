import zipfile
import base64
import os
import tkinter as tk
from tkinter import scrolledtext, messagebox
import argparse
import json
from io import BytesIO
from collections import deque


class VFSNode:
    """Узел виртуальной файловой системы"""

    def __init__(self, name, is_file=False, content=None):
        self.name = name
        self.is_file = is_file
        self.content = content
        self.children = {} if not is_file else None
        self.parent = None

    def add_child(self, node):
        """Добавляет дочерний узел"""
        if not self.is_file:
            node.parent = self
            self.children[node.name] = node

    def get_path(self):
        """Возвращает полный путь к узлу"""
        path_parts = []
        current = self
        while current:
            if current.name:
                path_parts.append(current.name)
            current = current.parent
        return '/' + '/'.join(reversed(path_parts)) if path_parts else '/'


class VirtualFileSystem:
    """Виртуальная файловая система в памяти"""

    def __init__(self):
        self.root = VFSNode("", is_file=False)
        self.current_dir = self.root

    def load_from_zip(self, zip_path):
        """Загружает VFS из ZIP-архива"""
        try:
            with zipfile.ZipFile(zip_path, 'r') as zip_file:
                for file_info in zip_file.filelist:
                    if not file_info.is_dir():
                        self._create_path(file_info.filename, zip_file)
            return True
        except Exception as e:
            print(f"Ошибка загрузки VFS: {e}")
            return False

    def _create_path(self, path, zip_file):
        """Создает путь в VFS"""
        parts = [p for p in path.split('/') if p]
        current = self.root

        for part in parts[:-1]:
            if part not in current.children:
                dir_node = VFSNode(part, is_file=False)
                current.add_child(dir_node)
            current = current.children[part]

        if parts:
            file_content = zip_file.read(path)
            try:
                if file_content.startswith(b'base64:'):
                    file_content = base64.b64decode(file_content[7:])
            except:
                pass

            file_node = VFSNode(parts[-1], is_file=True, content=file_content)
            current.add_child(file_node)

    def list_directory(self, path=None):
        """Список содержимого директории"""
        if path is None:
            target_dir = self.current_dir
        else:
            target_dir = self._resolve_path(path)

        if target_dir and not target_dir.is_file:
            items = []
            for node in target_dir.children.values():
                if node.is_file:
                    items.append(node.name)
                else:
                    items.append(node.name + '/')
            return sorted(items)
        return None

    def change_directory(self, path):
        """Смена текущей директории"""
        if path == "..":
            if self.current_dir.parent:
                self.current_dir = self.current_dir.parent
            return True
        elif path == "/":
            self.current_dir = self.root
            return True

        target_dir = self._resolve_path(path)
        if target_dir and not target_dir.is_file:
            self.current_dir = target_dir
            return True
        return False

    def get_current_path(self):
        """Возвращает текущий путь"""
        return self.current_dir.get_path()

    def read_file(self, path):
        """Чтение файла"""
        target_file = self._resolve_path(path)
        if target_file and target_file.is_file:
            return target_file.content
        return None

    def get_file_lines(self, path):
        """Возвращает строки файла"""
        content = self.read_file(path)
        if content:
            try:
                text = content.decode('utf-8')
                return text.splitlines()
            except UnicodeDecodeError:
                return None
        return None

    def _resolve_path(self, path):
        """Разрешает путь к узлу VFS"""
        if path.startswith('/'):
            current = self.root
            path = path[1:]
        else:
            current = self.current_dir

        if not path or path == ".":
            return current

        parts = [p for p in path.split('/') if p and p != "."]
        for part in parts:
            if part == "..":
                if current.parent:
                    current = current.parent
                continue
            if part in current.children:
                current = current.children[part]
            else:
                return None
        return current


class VFSEmulator:
    def __init__(self, root):
        self.root = root
        self.root.title("VFS Emulator")

        # Виртуальная файловая система
        self.vfs = VirtualFileSystem()
        self.vfs_path = None
        self.startup_script = None

        # История команд (новое для Этапа 4)
        self.command_history = deque(maxlen=100)
        self.history_index = -1

        # Создание интерфейса
        self.create_widgets()

        # Парсинг аргументов командной строки
        self.parse_arguments()

        # Загрузка VFS
        self.load_vfs()

        # Отладочный вывод конфигурации
        self.debug_output_config()

        # Выполнение стартового скрипта
        self.execute_startup_script()

    def create_widgets(self):
        """Создание элементов интерфейса"""
        # Поле вывода
        self.output = scrolledtext.ScrolledText(self.root, wrap=tk.WORD, width=80, height=25)
        self.output.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
        self.output.insert(tk.END, "Welcome to VFS Emulator!\n")
        self.output.config(state=tk.DISABLED)

        # Фрейм для ввода команды
        input_frame = tk.Frame(self.root)
        input_frame.pack(fill=tk.X, padx=10, pady=5)

        # Метка текущего пути
        self.path_label = tk.Label(input_frame, text="/", font=("Arial", 10, "bold"))
        self.path_label.pack(side=tk.LEFT)

        # Поле ввода
        self.entry = tk.Entry(input_frame, width=60)
        self.entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        self.entry.focus()

        # Привязка Enter к обработчику
        self.entry.bind("<Return>", self.execute_command)
        # Привязка стрелок для истории команд
        self.entry.bind("<Up>", self.history_previous)
        self.entry.bind("<Down>", self.history_next)

    def parse_arguments(self):
        """Парсинг параметров командной строки"""
        parser = argparse.ArgumentParser(description='VFS Emulator with GUI')
        parser.add_argument('--vfs', type=str, help='Path to VFS file')
        parser.add_argument('--script', type=str, help='Path to startup script')

        args, _ = parser.parse_known_args()

        self.vfs_path = args.vfs
        self.startup_script = args.script

    def load_vfs(self):
        """Загрузка VFS из указанного источника"""
        if self.vfs_path:
            if self.vfs_path.endswith('.zip'):
                if self.vfs.load_from_zip(self.vfs_path):
                    self.print_output(f"✅ VFS loaded from: {self.vfs_path}")
                else:
                    self.print_output(f"❌ Error loading VFS from: {self.vfs_path}")
            else:
                self.print_output(f"⚠️  Unsupported VFS format: {self.vfs_path}")
        else:
            self.create_default_vfs()
            self.print_output("✅ Default VFS loaded")

        self.update_path_label()

    def create_default_vfs(self):
        """Создает VFS по умолчанию с тестовыми файлами для head/tail"""
        home_dir = VFSNode("home", is_file=False)
        user_dir = VFSNode("user", is_file=False)
        docs_dir = VFSNode("documents", is_file=False)
        etc_dir = VFSNode("etc", is_file=False)
        log_dir = VFSNode("log", is_file=False)

        # Файлы с многострочным содержимым для тестирования head/tail
        multi_line_content = """Line 1: This is the first line
Line 2: Second line with some text
Line 3: Third line continues here
Line 4: Fourth line of the file
Line 5: Fifth line for testing
Line 6: Sixth line with content
Line 7: Seventh line here
Line 8: Eighth line of text
Line 9: Ninth line almost there
Line 10: Tenth and final line""".encode('utf-8')

        config_content = """# Server configuration
host=localhost
port=8080
debug=true
log_level=info
max_connections=100
timeout=30
cache_size=256
enable_ssl=false
cert_path=/etc/ssl/cert.pem
key_path=/etc/ssl/key.pem""".encode('utf-8')

        log_content = """2024-01-01 10:00:00 INFO: System started
2024-01-01 10:00:01 DEBUG: Initializing modules
2024-01-01 10:00:02 INFO: Database connected
2024-01-01 10:00:03 WARNING: Cache is empty
2024-01-01 10:00:04 INFO: Web server listening on port 8080
2024-01-01 10:00:05 ERROR: Failed to connect to external service
2024-01-01 10:00:06 INFO: Retrying connection
2024-01-01 10:00:07 INFO: Connection established
2024-01-01 10:00:08 DEBUG: Processing request
2024-01-01 10:00:09 INFO: Request completed successfully""".encode('utf-8')

        # Создаем файлы
        readme_file = VFSNode("readme.txt", is_file=True, content="Welcome to VFS!".encode('utf-8'))
        multi_file = VFSNode("multiline.txt", is_file=True, content=multi_line_content)
        config_file = VFSNode("server.conf", is_file=True, content=config_content)
        log_file = VFSNode("app.log", is_file=True, content=log_content)
        short_file = VFSNode("short.txt", is_file=True, content="Only one line here".encode('utf-8'))

        # Строим структуру
        self.vfs.root.add_child(home_dir)
        self.vfs.root.add_child(etc_dir)
        self.vfs.root.add_child(log_dir)
        home_dir.add_child(user_dir)
        user_dir.add_child(docs_dir)
        docs_dir.add_child(readme_file)
        docs_dir.add_child(multi_file)
        docs_dir.add_child(short_file)
        etc_dir.add_child(config_file)
        log_dir.add_child(log_file)

    def debug_output_config(self):
        """Отладочный вывод всех заданных параметров"""
        self.print_output("=== EMULATOR CONFIGURATION ===")
        self.print_output(f"VFS path: {self.vfs_path}")
        self.print_output(f"Startup script: {self.startup_script}")
        self.print_output("================================\n")

    def execute_startup_script(self):
        """Выполнение стартового скрипта"""
        if not self.startup_script:
            return

        if not os.path.exists(self.startup_script):
            self.print_output(f"ERROR: Startup script '{self.startup_script}' not found\n")
            return

        try:
            with open(self.startup_script, 'r', encoding='utf-8') as f:
                lines = f.readlines()

            for line_num, line in enumerate(lines, 1):
                line = line.strip()
                if not line or line.startswith('#'):
                    continue

                self.print_output(f"[SCRIPT:{line_num}] $ {line}")
                success = self.process_command(line)

                if not success:
                    self.print_output(f"ERROR: Execution error on line {line_num}\n")
                    continue

                self.print_output("")

            self.print_output("Startup script executed\n")

        except Exception as e:
            self.print_output(f"ERROR executing startup script: {e}\n")

    def print_output(self, text):
        """Вывод текста в поле вывода"""
        self.output.config(state=tk.NORMAL)
        self.output.insert(tk.END, text + "\n")
        self.output.config(state=tk.DISABLED)
        self.output.see(tk.END)

    def update_path_label(self):
        """Обновляет метку текущего пути"""
        current_path = self.vfs.get_current_path()
        self.path_label.config(text=current_path + " $")

    def parse_command(self, command_line):
        """Парсер команд"""
        parts = command_line.strip().split()
        if not parts:
            return None, []
        cmd = parts[0]
        args = parts[1:]
        return cmd, args

    # Новые методы для истории команд (Этап 4)
    def history_previous(self, event=None):
        """Показывает предыдущую команду из истории"""
        if self.command_history:
            if self.history_index < len(self.command_history) - 1:
                self.history_index += 1
            self.entry.delete(0, tk.END)
            self.entry.insert(0, self.command_history[self.history_index])
        return "break"

    def history_next(self, event=None):
        """Показывает следующую команду из истории"""
        if self.command_history:
            if self.history_index > 0:
                self.history_index -= 1
                self.entry.delete(0, tk.END)
                self.entry.insert(0, self.command_history[self.history_index])
            elif self.history_index == 0:
                self.history_index = -1
                self.entry.delete(0, tk.END)
        return "break"

    def add_to_history(self, command):
        """Добавляет команду в историю"""
        if command.strip() and (not self.command_history or command != self.command_history[0]):
            self.command_history.appendleft(command)
        self.history_index = -1

    def execute_command(self, event=None):
        """Обработчик команд из интерфейса"""
        command_line = self.entry.get()
        self.entry.delete(0, tk.END)

        if command_line.strip():
            self.add_to_history(command_line)
            self.print_output(f"$ {command_line}")
            success = self.process_command(command_line)
            if success:
                self.update_path_label()

    def process_command(self, command_line):
        """Обработка команд с поддержкой VFS и новых команд Этапа 4"""
        cmd, args = self.parse_command(command_line)
        if not cmd:
            return True

        try:
            if cmd == "ls":
                # Улучшенная логика ls (Этап 4)
                path = args[0] if args else None
                items = self.vfs.list_directory(path)
                if items is not None:
                    if args and '-l' in args:
                        # Простая имитация ls -l
                        for item in items:
                            if item.endswith('/'):
                                self.print_output(f"drwxr-xr-x 1 user user    0 Jan  1 00:00 {item}")
                            else:
                                file_content = self.vfs.read_file(item if path is None else f"{path}/{item}")
                                size = len(file_content) if file_content else 0
                                self.print_output(f"-rw-r--r-- 1 user user {size:>4} Jan  1 00:00 {item}")
                    else:
                        self.print_output("\n".join(items))
                else:
                    self.print_output(f"ls: cannot access '{path}': No such file or directory")
                    return False

            elif cmd == "cd":
                # Улучшенная логика cd (Этап 4)
                if args:
                    path = args[0]
                else:
                    path = "/"

                if self.vfs.change_directory(path):
                    self.print_output(f"Current directory: {self.vfs.get_current_path()}")
                else:
                    self.print_output(f"cd: {path}: No such file or directory")
                    return False

            elif cmd == "pwd":
                self.print_output(self.vfs.get_current_path())

            elif cmd == "cat":
                if args:
                    content = self.vfs.read_file(args[0])
                    if content is not None:
                        try:
                            self.print_output(content.decode('utf-8'))
                        except UnicodeDecodeError:
                            self.print_output("[Binary file]")
                    else:
                        self.print_output(f"cat: {args[0]}: No such file or directory")
                        return False
                else:
                    self.print_output("cat: missing file operand")
                    return False

            # НОВЫЕ КОМАНДЫ ЭТАПА 4
            elif cmd == "head":
                self._head_command(args)

            elif cmd == "tail":
                self._tail_command(args)

            elif cmd == "history":
                self._history_command(args)

            elif cmd == "find":
                if args:
                    self._find_in_vfs(args[0])
                else:
                    self.print_output("find: missing search pattern")
                    return False

            elif cmd == "tree":
                self._show_vfs_tree()

            elif cmd == "vfs-info":
                self._show_vfs_info()

            elif cmd == "exit":
                self.print_output("Exiting VFS...")
                self.root.after(1000, self.root.destroy)
                return True

            else:
                self.print_output(f"{cmd}: command not found")
                return False

            return True

        except Exception as e:
            self.print_output(f"{cmd}: error: {e}")
            return False

    # НОВЫЕ МЕТОДЫ ДЛЯ КОМАНД ЭТАПА 4
    def _head_command(self, args):
        """Реализация команды head - показывает первые строки файла"""
        if not args:
            self.print_output("head: missing file operand")
            return False

        filename = args[0]
        lines_count = 10  # По умолчанию 10 строк

        # Обработка опции -n
        if len(args) >= 2 and args[0] == '-n':
            try:
                lines_count = int(args[1])
                filename = args[2] if len(args) > 2 else None
            except (ValueError, IndexError):
                self.print_output("head: invalid number of lines")
                return False

        if not filename:
            self.print_output("head: missing file operand")
            return False

        file_lines = self.vfs.get_file_lines(filename)
        if file_lines is None:
            self.print_output(f"head: {filename}: No such file or directory")
            return False

        if file_lines == []:
            self.print_output(f"head: {filename}: Is a directory")
            return False

        # Выводим первые N строк
        for line in file_lines[:lines_count]:
            self.print_output(line)

        return True

    def _tail_command(self, args):
        """Реализация команды tail - показывает последние строки файла"""
        if not args:
            self.print_output("tail: missing file operand")
            return False

        filename = args[0]
        lines_count = 10  # По умолчанию 10 строк

        # Обработка опции -n
        if len(args) >= 2 and args[0] == '-n':
            try:
                lines_count = int(args[1])
                filename = args[2] if len(args) > 2 else None
            except (ValueError, IndexError):
                self.print_output("tail: invalid number of lines")
                return False

        if not filename:
            self.print_output("tail: missing file operand")
            return False

        file_lines = self.vfs.get_file_lines(filename)
        if file_lines is None:
            self.print_output(f"tail: {filename}: No such file or directory")
            return False

        if file_lines == []:
            self.print_output(f"tail: {filename}: Is a directory")
            return False

        # Выводим последние N строк
        for line in file_lines[-lines_count:]:
            self.print_output(line)

        return True

    def _history_command(self, args):
        """Реализация команды history - показывает историю команд"""
        limit = len(self.command_history)

        # Обработка опции -n
        if args and args[0] == '-n' and len(args) > 1:
            try:
                limit = min(int(args[1]), len(self.command_history))
            except ValueError:
                self.print_output("history: invalid number")
                return False

        # Выводим историю
        for i, command in enumerate(list(self.command_history)[:limit]):
            self.print_output(f"{i + 1:4}  {command}")

        return True

    def _find_in_vfs(self, pattern):
        """Поиск файлов в VFS"""
        found = []

        def search(node, current_path):
            if node.is_file and pattern in node.name:
                found.append(current_path + node.name)
            elif not node.is_file:
                for child in node.children.values():
                    search(child, current_path + node.name + "/")

        search(self.vfs.root, "/")
        self.print_output("\n".join(found) if found else "No files found")

    def _show_vfs_tree(self):
        """Показывает дерево VFS"""

        def build_tree(node, prefix=""):
            result = []
            if node.name:
                result.append(prefix + node.name + ("/" if not node.is_file else ""))

            if not node.is_file:
                children = sorted(node.children.values(), key=lambda x: (x.is_file, x.name))
                for i, child in enumerate(children):
                    is_last = i == len(children) - 1
                    connector = "└── " if is_last else "├── "
                    new_prefix = prefix + ("    " if is_last else "│   ")
                    result.extend(build_tree(child, new_prefix))
            return result

        tree_lines = build_tree(self.vfs.root)
        self.print_output("\n".join(tree_lines) if tree_lines else "/")

    def _show_vfs_info(self):
        """Показывает информацию о VFS"""
        info = []
        info.append("=== VFS INFORMATION ===")
        info.append(f"Source: {self.vfs_path or 'default'}")
        info.append(f"Current path: {self.vfs.get_current_path()}")

        file_count = 0
        dir_count = 0

        def count_nodes(node):
            nonlocal file_count, dir_count
            if node.is_file:
                file_count += 1
            else:
                if node.name:
                    dir_count += 1
                for child in node.children.values():
                    count_nodes(child)

        count_nodes(self.vfs.root)
        info.append(f"Files: {file_count}")
        info.append(f"Directories: {dir_count}")
        info.append("=======================")

        self.print_output("\n".join(info))


def create_test_vfs_archives():
    """Создает тестовые VFS архивы с файлами для head/tail"""

    # Файлы с многострочным содержимым
    multiline_content = """Line 1: First line for head/tail testing
Line 2: Second line continues here
Line 3: Third line of the file
Line 4: Fourth line with content
Line 5: Fifth line for head command
Line 6: Sixth line here
Line 7: Seventh line of text
Line 8: Eighth line continues
Line 9: Ninth line almost done
Line 10: Tenth line for head
Line 11: Eleventh line for tail
Line 12: Twelfth line here
Line 13: Thirteenth line continues
Line 14: Fourteenth line text
Line 15: Fifteenth and final line""".encode('utf-8')

    log_content = """2024-01-01 00:00:01 INFO: Application started
2024-01-01 00:00:02 DEBUG: Loading configuration
2024-01-01 00:00:03 INFO: Database connected
2024-01-01 00:00:04 WARNING: Low memory detected
2024-01-01 00:00:05 ERROR: Failed to connect to API
2024-01-01 00:00:06 INFO: Retrying connection
2024-01-01 00:00:07 INFO: Connection established
2024-01-01 00:00:08 DEBUG: Processing request 1
2024-01-01 00:00:09 INFO: Request 1 completed
2024-01-01 00:00:10 DEBUG: Processing request 2
2024-01-01 00:00:11 INFO: Request 2 completed
2024-01-01 00:00:12 ERROR: Timeout occurred
2024-01-01 00:00:13 INFO: Recovering from error
2024-01-01 00:00:14 INFO: Application running normally""".encode('utf-8')

    # 1. Минимальная VFS
    with zipfile.ZipFile('minimal_vfs.zip', 'w') as zipf:
        zipf.writestr('readme.txt', 'base64:' + base64.b64encode(b'Minimal VFS for testing').decode())
        zipf.writestr('home/user/documents/welcome.txt', 'base64:' + base64.b64encode(b'Welcome!').decode())

    # 2. VFS с файлами для head/tail
    with zipfile.ZipFile('multi_file_vfs.zip', 'w') as zipf:
        zipf.writestr('multiline.txt', 'base64:' + base64.b64encode(multiline_content).decode())
        zipf.writestr('app.log', 'base64:' + base64.b64encode(log_content).decode())
        zipf.writestr('short.txt', 'base64:' + base64.b64encode(b'Single line file').decode())
        zipf.writestr('config/settings.conf',
                      'base64:' + base64.b64encode(b'key1=value1\nkey2=value2\nkey3=value3').decode())
        zipf.writestr('empty.txt', 'base64:' + base64.b64encode(b'').decode())


def create_test_scripts():
    """Создает тестовые скрипты для Этапа 4"""

    scripts = {
        "test_stage4_commands.sh": """#!/bin/bash
# Комплексный тест команд Этапа 4
echo "=== ТЕСТ КОМАНД ЭТАПА 4 ==="

echo "--- 1. Тест команды ls ---"
ls
ls -l
ls /home
ls /nonexistent

echo "--- 2. Тест команды cd ---"
pwd
cd home
pwd
cd user/documents
pwd
cd ../..
pwd
cd /etc
pwd
cd /invalid_path

echo "--- 3. Тест команды head ---"
head multiline.txt
head -n 5 multiline.txt
head -n 3 app.log
head short.txt
head empty.txt
head nonexistent.txt

echo "--- 4. Тест команды tail ---"
tail multiline.txt
tail -n 5 multiline.txt
tail -n 3 app.log
tail short.txt
tail empty.txt
tail nonexistent.txt

echo "--- 5. Тест команды history ---"
history
history -n 5
ls
cd /
pwd
history
history -n 3

echo "--- 6. Комбинированный тест ---"
cd /home/user/documents
pwd
ls
head -n 2 multiline.txt
tail -n 2 multiline.txt
history -n 5

echo "=== ТЕСТИРОВАНИЕ ЗАВЕРШЕНО ==="
""",

        "test_head_tail_comprehensive.sh": """#!/bin/bash
# Детальный тест head и tail
echo "=== ДЕТАЛЬНЫЙ ТЕСТ HEAD И TAIL ==="

echo "1. Head с разным количеством строк:"
echo "--- head multiline.txt ---"
head multiline.txt
echo "--- head -n 3 multiline.txt ---"
head -n 3 multiline.txt
echo "--- head -n 1 multiline.txt ---"
head -n 1 multiline.txt
echo "--- head -n 20 multiline.txt ---"
head -n 20 multiline.txt

echo "2. Tail с разным количеством строк:"
echo "--- tail multiline.txt ---"
tail multiline.txt
echo "--- tail -n 3 multiline.txt ---"
tail -n 3 multiline.txt
echo "--- tail -n 1 multiline.txt ---"
tail -n 1 multiline.txt
echo "--- tail -n 20 multiline.txt ---"
tail -n 20 multiline.txt

echo "3. Тест с короткими файлами:"
echo "--- head short.txt ---"
head short.txt
echo "--- tail short.txt ---"
tail short.txt
echo "--- head empty.txt ---"
head empty.txt
echo "--- tail empty.txt ---"
tail empty.txt

echo "4. Тест обработки ошибок:"
echo "--- head nonexistent.txt ---"
head nonexistent.txt
echo "--- tail invalid_file.txt ---"
tail invalid_file.txt
echo "--- head -n invalid multiline.txt ---"
head -n invalid multiline.txt

echo "=== ТЕСТ HEAD/TAIL ЗАВЕРШЕН ==="
""",

        "test_history_navigation.sh": """#!/bin/bash
# Тест истории команд и навигации
echo "=== ТЕСТ ИСТОРИИ КОМАНД ==="

echo "Изначальная история:"
history

echo "Выполняем несколько команд:"
ls
pwd
cd home
ls -l
cd user/documents
head multiline.txt
tail app.log

echo "История после выполнения команд:"
history
echo "Последние 3 команды:"
history -n 3

echo "Проверяем навигацию (стрелками в GUI):"
echo "Команды должны быть доступны через стрелки вверх/вниз"

echo "=== ТЕСТ ИСТОРИИ ЗАВЕРШЕН ==="
""",

        "comprehensive_stage4_test.sh": """#!/bin/bash
# Исчерпывающий тест Этапа 4
echo "=== ИСЧЕРПЫВАЮЩИЙ ТЕСТ ЭТАПА 4 ==="

python emulator.py --vfs multi_file_vfs.zip << EOF
echo "=== ТЕСТ ВСЕХ НОВЫХ КОМАНД ==="

echo "--- Базовые команды ls/cd ---"
ls
ls -l
cd home/user/documents
pwd
ls
cd /
pwd

echo "--- Команда head ---"
head multiline.txt
head -n 5 multiline.txt
head -n 1 short.txt
head nonexistent_file.txt

echo "--- Команда tail ---"
tail multiline.txt
tail -n 5 multiline.txt
tail -n 1 short.txt
tail invalid_file.txt

echo "--- Команда history ---"
history
ls
cd /etc
pwd
history
history -n 3

echo "--- Комбинированный сценарий ---"
cd /home/user/documents
pwd
echo "Первые 3 строки:"
head -n 3 multiline.txt
echo "Последние 3 строки:"
tail -n 3 multiline.txt
echo "История команд:"
history -n 5

echo "--- Тест обработки ошибок ---"
ls /invalid_directory
cd /nonexistent/path
head invalid_file.txt
tail missing_file.txt
history -n invalid_number

echo "=== ТЕСТИРОВАНИЕ ЗАВЕРШЕНО ==="
EOF

echo "=== ВСЕ ТЕСТЫ ВЫПОЛНЕНЫ ==="
"""
    }

    for filename, content in scripts.items():
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Created script: {filename}")


def main():
    """Основная функция"""
    print("Creating test VFS archives...")
    create_test_vfs_archives()

    print("Creating test scripts for Stage 4...")
    create_test_scripts()

    root = tk.Tk()
    app = VFSEmulator(root)
    root.mainloop()


if __name__ == "__main__":
    main()