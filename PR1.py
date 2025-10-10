import zipfile
import base64
import os
import tkinter as tk
from tkinter import scrolledtext, messagebox
import argparse
import json
from io import BytesIO


class VFSNode:
    """Узел виртуальной файловой системы"""

    def __init__(self, name, is_file=False, content=None):
        self.name = name
        self.is_file = is_file
        self.content = content  # Для файлов - содержимое, для папок - дочерние узлы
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
            if current.name:  # Пропускаем корневой узел без имени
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
                # Создаем корневую структуру
                for file_info in zip_file.filelist:
                    if not file_info.is_dir():
                        self._create_path(file_info.filename, zip_file)
            return True
        except Exception as e:
            print(f"Ошибка загрузки VFS: {e}")
            return False

    def _create_path(self, path, zip_file):
        """Создает путь в VFS"""
        parts = [p for p in path.split('/') if p]  # Убираем пустые части
        current = self.root

        # Создаем директории
        for part in parts[:-1]:
            if part not in current.children:
                dir_node = VFSNode(part, is_file=False)
                current.add_child(dir_node)
            current = current.children[part]

        # Создаем файл
        if parts:
            file_content = zip_file.read(path)
            # Декодируем base64 если нужно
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
            # Создаем минимальную VFS по умолчанию
            self.create_default_vfs()
            self.print_output("✅ Default VFS loaded")

        # Обновляем метку пути
        self.update_path_label()

    def create_default_vfs(self):
        """Создает минимальную VFS по умолчанию"""
        # Создаем базовую структуру
        home_dir = VFSNode("home", is_file=False)
        user_dir = VFSNode("user", is_file=False)
        docs_dir = VFSNode("documents", is_file=False)
        etc_dir = VFSNode("etc", is_file=False)

        # Создаем файлы - используем encode() для преобразования строк в байты
        readme_file = VFSNode("readme.txt", is_file=True, content="Welcome to VFS!".encode('utf-8'))
        note_file = VFSNode("note.txt", is_file=True, content="This is a test file".encode('utf-8'))
        config_file = VFSNode("config.conf", is_file=True, content="debug=true\nlog_level=info".encode('utf-8'))

        # Строим структуру
        self.vfs.root.add_child(home_dir)
        self.vfs.root.add_child(etc_dir)
        home_dir.add_child(user_dir)
        user_dir.add_child(docs_dir)
        docs_dir.add_child(readme_file)
        user_dir.add_child(note_file)
        etc_dir.add_child(config_file)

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
                # Пропускаем пустые строки и комментарии (начинающиеся с #)
                if not line or line.startswith('#'):
                    continue

                # Имитация диалога - показываем ввод
                self.print_output(f"[SCRIPT:{line_num}] $ {line}")

                # Выполняем команду
                success = self.process_command(line)

                if not success:
                    self.print_output(f"ERROR: Execution error on line {line_num}\n")
                    continue

                self.print_output("")  # Пустая строка для разделения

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
        """Парсер команд (простой, разделяет по пробелам)"""
        parts = command_line.strip().split()
        if not parts:
            return None, []
        cmd = parts[0]
        args = parts[1:]
        return cmd, args

    def execute_command(self, event=None):
        """Обработчик команд из интерфейса"""
        command_line = self.entry.get()
        self.entry.delete(0, tk.END)

        if command_line.strip():
            self.print_output(f"$ {command_line}")
            success = self.process_command(command_line)
            if success:
                self.update_path_label()

    def process_command(self, command_line):
        """Обработка команд с поддержкой VFS"""
        cmd, args = self.parse_command(command_line)
        if not cmd:
            return True

        try:
            if cmd == "ls":
                path = args[0] if args else None
                items = self.vfs.list_directory(path)
                if items is not None:
                    self.print_output("\n".join(items))
                else:
                    self.print_output(f"ls: cannot access '{path}'")
                    return False

            elif cmd == "cd":
                if args:
                    path = args[0]
                else:
                    path = "/"

                if self.vfs.change_directory(path):
                    self.print_output(f"Current directory: {self.vfs.get_current_path()}")
                else:
                    self.print_output(f"cd: no such directory: {path}")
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
                        self.print_output(f"cat: no such file: {args[0]}")
                        return False
                else:
                    self.print_output("cat: no file specified")
                    return False

            elif cmd == "find":
                if args:
                    self._find_in_vfs(args[0])
                else:
                    self.print_output("find: no pattern specified")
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
                self.print_output(f"Unknown command: {cmd}")
                return False

            return True

        except Exception as e:
            self.print_output(f"Execution error: {e}")
            return False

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
            if node.name:  # Пропускаем корневой узел без имени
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

        # Статистика
        file_count = 0
        dir_count = 0

        def count_nodes(node):
            nonlocal file_count, dir_count
            if node.is_file:
                file_count += 1
            else:
                if node.name:  # Не считаем корневую папку
                    dir_count += 1
                for child in node.children.values():
                    count_nodes(child)

        count_nodes(self.vfs.root)
        info.append(f"Files: {file_count}")
        info.append(f"Directories: {dir_count}")
        info.append("=======================")

        self.print_output("\n".join(info))


def create_test_vfs_archives():
    """Создает тестовые VFS архивы"""

    # 1. Минимальная VFS
    with zipfile.ZipFile('minimal_vfs.zip', 'w') as zipf:
        zipf.writestr('readme.txt', 'base64:' + base64.b64encode(b'Minimal VFS for testing').decode())
        zipf.writestr('home/user/documents/welcome.txt', 'base64:' + base64.b64encode(b'Welcome!').decode())

    # 2. VFS с несколькими файлами
    with zipfile.ZipFile('multi_file_vfs.zip', 'w') as zipf:
        zipf.writestr('file1.txt', 'base64:' + base64.b64encode(b'First file').decode())
        zipf.writestr('file2.txt', 'base64:' + base64.b64encode(b'Second file').decode())
        zipf.writestr('file3.log', 'base64:' + base64.b64encode(b'Log file').decode())
        zipf.writestr('projects/project1.py', 'base64:' + base64.b64encode(b'print("Project 1")').decode())
        zipf.writestr('projects/project2.py', 'base64:' + base64.b64encode(b'print("Project 2")').decode())
        zipf.writestr('config/settings.conf', 'base64:' + base64.b64encode(b'debug=true\nport=8080').decode())

    # 3. VFS с глубокой структурой (3+ уровня)
    with zipfile.ZipFile('deep_structure_vfs.zip', 'w') as zipf:
        zipf.writestr('level1/level2/level3/deep_file.txt',
                      'base64:' + base64.b64encode(b'File at level 3').decode())
        zipf.writestr('usr/local/bin/script.sh',
                      'base64:' + base64.b64encode(b'#!/bin/bash\necho "Hello VFS"').decode())
        zipf.writestr('var/log/system.log',
                      'base64:' + base64.b64encode(b'2024-01-01: System started').decode())
        zipf.writestr('home/user/documents/work/project/src/main.py',
                      'base64:' + base64.b64encode(
                          b'def main():\n    print("Hello")\n\nif __name__ == "__main__":\n    main()').decode())
        zipf.writestr('home/user/documents/personal/notes/note1.txt',
                      'base64:' + base64.b64encode(b'Personal note 1').decode())
        zipf.writestr('etc/nginx/conf.d/default.conf',
                      'base64:' + base64.b64encode(b'server {\n    listen 80;\n    server_name localhost;\n}').decode())


def create_test_scripts():
    """Создает тестовые скрипты для VFS"""

    scripts = {
        "test_vfs_basic.sh": """#!/bin/bash
# Testing basic commands with VFS
echo "=== BASIC COMMANDS TEST ==="
pwd
ls
cd home
ls
cd user/documents
pwd
cat welcome.txt
cd /
pwd
vfs-info
""",

        "test_vfs_navigation.sh": """#!/bin/bash
# Testing VFS navigation
echo "=== NAVIGATION TEST ==="
pwd
ls -la
cd projects
ls
cat project1.py
cd ../config
ls
cat settings.conf
cd /
tree
""",

        "test_vfs_deep.sh": """#!/bin/bash
# Testing deep structure VFS
echo "=== DEEP STRUCTURE TEST ==="
pwd
cd level1/level2/level3
pwd
ls
cat deep_file.txt
cd /usr/local/bin
pwd
ls
cat script.sh
cd /home/user/documents/work/project/src
pwd
ls
cat main.py
cd /etc/nginx/conf.d
pwd
ls
cat default.conf
cd /
vfs-info
""",

        "test_vfs_errors.sh": """#!/bin/bash
# Testing error handling in VFS
echo "=== ERROR HANDLING TEST ==="
ls /nonexistent_directory
cd /invalid/path
cat unknown_file.txt
find .txt
cd /home
find conf
echo "Test completed (should continue after errors)"
""",

        "test_all_vfs.sh": """#!/bin/bash
# Comprehensive testing of all VFS
echo "=== COMPREHENSIVE VFS TESTING ==="

echo "1. Minimal VFS:"
python emulator.py --vfs minimal_vfs.zip --script test_vfs_basic.sh

echo ""
echo "2. Multi-file VFS:"
python emulator.py --vfs multi_file_vfs.zip --script test_vfs_navigation.sh

echo ""
echo "3. Deep structure VFS:"
python emulator.py --vfs deep_structure_vfs.zip --script test_vfs_deep.sh

echo ""
echo "4. Error test:"
python emulator.py --vfs minimal_vfs.zip --script test_vfs_errors.sh

echo "=== ALL TESTS COMPLETED ==="
""",

        "comprehensive_test.sh": """#!/bin/bash
# Comprehensive emulator testing
echo "=== COMPREHENSIVE EMULATOR TEST ==="

echo "--- Test 1: Basic commands ---"
python emulator.py --vfs minimal_vfs.zip << EOF
pwd
ls
cd home
ls
cd user/documents
cat welcome.txt
cd /
vfs-info
tree
find welcome
EOF

echo ""
echo "--- Test 2: Navigation and files ---"
python emulator.py --vfs multi_file_vfs.zip << EOF
ls
cd projects
ls
cat project1.py
cd ../config
cat settings.conf
cd /
find .py
tree
EOF

echo ""
echo "--- Test 3: Deep structure ---"
python emulator.py --vfs deep_structure_vfs.zip << EOF
cd level1/level2/level3
pwd
cat deep_file.txt
cd /home/user/documents/work/project/src
cat main.py
cd /etc/nginx/conf.d
cat default.conf
cd /
vfs-info
tree
EOF

echo ""
echo "--- Test 4: Error handling ---"
python emulator.py --vfs minimal_vfs.zip << EOF
echo "Starting error test"
ls /invalid
cd /nonexistent/path
cat unknown_file
cd home
echo "Commands after errors should work"
pwd
ls
EOF

echo "=== TESTING COMPLETED ==="
"""
    }

    # Создаем все скрипты
    for filename, content in scripts.items():
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Created script: {filename}")


def main():
    """Основная функция"""
    # Создание тестовых VFS архивов и скриптов
    print("Creating test VFS archives...")
    create_test_vfs_archives()

    print("Creating test scripts...")
    create_test_scripts()

    # Создание и запуск GUI
    root = tk.Tk()
    app = VFSEmulator(root)
    root.mainloop()


if __name__ == "__main__":
    main()