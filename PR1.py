import zipfile
import base64
import os
import tkinter as tk
from tkinter import scrolledtext
import argparse


class VFSNode:
    def __init__(self, name, is_file=False, content=None):
        self.name = name
        self.is_file = is_file
        self.content = content
        self.children = {} if not is_file else None
        self.parent = None

    def add_child(self, child):
        if not self.is_file:
            child.parent = self
            self.children[child.name] = child


class VirtualFileSystem:
    def __init__(self):
        self.root = VFSNode("", is_file=False)
        self.current_dir = self.root

    def load_from_zip(self, zip_path):
        try:
            with zipfile.ZipFile(zip_path, 'r') as zip_file:
                for file_info in zip_file.filelist:
                    if not file_info.is_dir():
                        self._create_path(file_info.filename, zip_file)
            return True
        except:
            return False

    def _create_path(self, path, zip_file):
        parts = [p for p in path.split('/') if p]
        current = self.root

        for part in parts[:-1]:
            if part not in current.children:
                current.add_child(VFSNode(part, is_file=False))
            current = current.children[part]

        if parts:
            content = zip_file.read(path)
            if content.startswith(b'base64:'):
                content = base64.b64decode(content[7:])
            current.add_child(VFSNode(parts[-1], is_file=True, content=content))

    def create_default_vfs(self):
        home = VFSNode("home", is_file=False)
        user = VFSNode("user", is_file=False)
        docs = VFSNode("documents", is_file=False)

        self.root.add_child(home)
        home.add_child(user)
        user.add_child(docs)
        docs.add_child(VFSNode("readme.txt", is_file=True, content=b"Default VFS"))

    def list_directory(self, path=None):
        target = self._resolve_path(path) if path else self.current_dir
        if target and not target.is_file:
            items = []
            for name, node in target.children.items():
                items.append(name + ('/' if not node.is_file else ''))
            return sorted(items)
        return None

    def change_directory(self, path):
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
        path = []
        current = self.current_dir
        while current and current.name:
            path.append(current.name)
            current = current.parent
        return '/' + '/'.join(reversed(path)) if path else '/'

    def read_file(self, path):
        target = self._resolve_path(path)
        if target and target.is_file and target.content:
            try:
                return target.content.decode('utf-8')
            except:
                return None
        return None

    def touch(self, filename):
        """Создает пустой файл в текущей директории"""
        if not filename:
            return False, "touch: missing file name"

        # Проверяем, не существует ли уже файл/папка с таким именем
        if filename in self.current_dir.children:
            return False, f"touch: {filename}: File exists"

        # Создаем новый пустой файл
        new_file = VFSNode(filename, is_file=True, content=b"")
        self.current_dir.add_child(new_file)
        return True, f"Created file: {filename}"

    def _resolve_path(self, path):
        if not path:
            return self.current_dir

        if path.startswith('/'):
            current = self.root
            path = path[1:]
        else:
            current = self.current_dir

        for part in [p for p in path.split('/') if p]:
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
        self.vfs_path = None
        self.startup_script = None

        self.parse_arguments()
        self.create_widgets()
        self.load_vfs()
        self.execute_startup_script()

    def parse_arguments(self):
        parser = argparse.ArgumentParser()
        parser.add_argument('--vfs', type=str)
        parser.add_argument('--script', type=str)

        args, _ = parser.parse_known_args()
        self.vfs_path = args.vfs
        self.startup_script = args.script

    def create_widgets(self):
        self.output = scrolledtext.ScrolledText(self.root, width=80, height=20)
        self.output.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
        self.output.config(state=tk.DISABLED)

        input_frame = tk.Frame(self.root)
        input_frame.pack(fill=tk.X, padx=10, pady=5)

        self.path_label = tk.Label(input_frame, text="/")
        self.path_label.pack(side=tk.LEFT)

        self.entry = tk.Entry(input_frame, width=60)
        self.entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        self.entry.focus()
        self.entry.bind("<Return>", self.execute_command)

    def load_vfs(self):
        if self.vfs_path and self.vfs_path.endswith('.zip'):
            if self.vfs.load_from_zip(self.vfs_path):
                self.print_output(f"VFS loaded: {self.vfs_path}")
            else:
                self.vfs.create_default_vfs()
                self.print_output("Default VFS loaded")
        else:
            self.vfs.create_default_vfs()
            self.print_output("Default VFS loaded")

    def execute_startup_script(self):
        if not self.startup_script or not os.path.exists(self.startup_script):
            return

        try:
            with open(self.startup_script, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        self.print_output(f"$ {line}")
                        self.process_command(line)
        except Exception as e:
            self.print_output(f"Script error: {e}")

    def print_output(self, text):
        self.output.config(state=tk.NORMAL)
        self.output.insert(tk.END, text + "\n")
        self.output.config(state=tk.DISABLED)
        self.output.see(tk.END)

    def update_path_label(self):
        self.path_label.config(text=self.vfs.get_current_path() + " $")

    def execute_command(self, event=None):
        cmd = self.entry.get().strip()
        self.entry.delete(0, tk.END)

        if cmd:
            self.print_output(f"$ {cmd}")
            self.process_command(cmd)
            self.update_path_label()

    def process_command(self, command_line):
        parts = command_line.strip().split()
        if not parts:
            return

        cmd, args = parts[0], parts[1:]

        try:
            if cmd == "ls":
                items = self.vfs.list_directory(args[0] if args else None)
                self.print_output("\n".join(items) if items else "Not found")

            elif cmd == "cd":
                path = args[0] if args else "/"
                if self.vfs.change_directory(path):
                    self.print_output(self.vfs.get_current_path())
                else:
                    self.print_output(f"cd: {path}: No such directory")

            elif cmd == "pwd":
                self.print_output(self.vfs.get_current_path())

            elif cmd == "cat":
                if args:
                    content = self.vfs.read_file(args[0])
                    self.print_output(content if content else "File not found")
                else:
                    self.print_output("cat: missing filename")
            elif cmd == "touch":
                if args:
                    success, message = self.vfs.touch(args[0])
                    self.print_output(message)
                    if not success:
                        return False
                else:
                    self.print_output("touch: missing file name")
                    return False

            elif cmd == "exit":
                self.root.quit()

            else:
                self.print_output(f"{cmd}: command not found")

        except Exception as e:
            self.print_output(f"Error: {e}")


def create_test_vfs():
    """Создает тестовые VFS архивы"""
    # Минимальная VFS
    with zipfile.ZipFile('minimal.zip', 'w') as zipf:
        zipf.writestr('file.txt', 'base64:' + base64.b64encode(b'Minimal').decode())

    # VFS с несколькими файлами
    with zipfile.ZipFile('multi.zip', 'w') as zipf:
        zipf.writestr('file1.txt', 'base64:' + base64.b64encode(b'File 1').decode())
        zipf.writestr('file2.txt', 'base64:' + base64.b64encode(b'File 2').decode())
        zipf.writestr('dir/file3.txt', 'base64:' + base64.b64encode(b'File 3').decode())

    # VFS с 3+ уровнями
    with zipfile.ZipFile('deep.zip', 'w') as zipf:
        zipf.writestr('a/b/c/file.txt', 'base64:' + base64.b64encode(b'Deep file').decode())


def create_test_scripts():
    """Создает тестовые скрипты для Этапа 5"""
    scripts = {
        "test_touch.sh": """#!/bin/bash
echo "=== Testing touch command ==="

echo "1. Basic touch operations:"
pwd
ls
touch newfile1.txt
ls
touch newfile2.txt
ls

echo "2. Touch in different directories:"
cd home/user/documents
pwd
ls
touch document1.txt
touch document2.txt
ls

echo "3. Error handling:"
touch existing_file.txt
touch ""
touch readme.txt  # Попытка создать файл с существующим именем
cd /nonexistent
touch file.txt    # В несуществующей директории

echo "4. Verify files were created:"
cd /
find . -name "*.txt"

echo "=== Touch test completed ==="
""",

        "test_all_commands.sh": """#!/bin/bash
echo "=== COMPREHENSIVE TEST ALL COMMANDS ==="

echo "--- Navigation ---"
pwd
ls
cd home/user/documents
pwd
ls
cd ../..
pwd

echo "--- File operations ---"
cat readme.txt
touch test1.txt
touch test2.txt
ls
cat test1.txt  # Пустой файл

echo "--- Error handling ---"
cd /invalid
touch file.txt
cat missing.txt
touch "" 

echo "--- Final state ---"
cd /
ls -R
echo "=== ALL TESTS COMPLETED ==="
"""
    }

    for filename, content in scripts.items():
        with open(filename, 'w') as f:
            f.write(content)
        print(f"Created: {filename}")


def main():
    create_test_vfs()
    create_test_scripts()

    root = tk.Tk()
    app = VFSEmulator(root)
    root.mainloop()


if __name__ == "__main__":
    main()