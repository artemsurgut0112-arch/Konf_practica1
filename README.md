# 🗂️ Virtual File System (VFS) Emulator

A Python-based virtual file system emulator with a graphical user interface that simulates a Unix-like file system environment. The project supports loading file systems from ZIP archives and executing startup scripts.

## ✨ Features

### Core Functionality
- **Virtual File System**: Complete in-memory file system simulation
- **ZIP Archive Support**: Load entire file systems from ZIP files
- **Graphical Interface**: Tkinter-based GUI with command input and output display
- **Startup Scripts**: Automate commands with script files
- **Cross-Platform**: Works on Windows, macOS, and Linux

### Supported Commands
- `ls` - List directory contents
- `cd` - Change directory
- `pwd` - Print working directory
- `cat` - Display file contents
- `touch` - Create empty files
- `exit` - Close the application

### Advanced Features
- **Base64 Encoding**: Automatic decoding of base64-encoded file content
- **Path Resolution**: Supports both absolute and relative paths
- **Directory Navigation**: Full `..` and `/` path support
- **Error Handling**: Comprehensive error messages and validation

## 🏗️ Architecture

### Core Classes

#### `VFSNode`
Represents a node in the virtual file system tree:
- **Properties**: `name`, `is_file`, `content`, `children`, `parent`
- **Methods**: `add_child()` for building the file system hierarchy

#### `VirtualFileSystem`
Main file system controller:
  - `load_from_zip()` - Load VFS from ZIP archive
  - `create_default_vfs()` - Initialize with default structure
  - `list_directory()` - List directory contents
  - `change_directory()` - Navigate through directories
  - `read_file()` - Read file content
  - `touch()` - Create new empty files

#### `VFSEmulator`
GUI application and command processor:
- **Features**:
  - Argument parsing for VFS and script files
  - Interactive command line interface
  - Real-time output display
  - Startup script execution

## 🚀 Quick Start

### Basic Usage

python vfs_emulator.py
Advanced Usage
bash
# Load custom VFS from ZIP
python vfs_emulator.py --vfs my_vfs.zip

# Execute with startup script
python vfs_emulator.py --script startup.sh

# Combine both
python vfs_emulator.py --vfs my_vfs.zip --script config.sh

📁 File Structure
/
└── home/
    └── user/
        └── documents/
            └── readme.txt
Test Files Generation
The application automatically creates test files:

VFS Archives: minimal.zip, multi.zip, deep.zip

Test Scripts: test_touch.sh, test_all_commands.sh
🛠️ Installation & Requirements
Requirements
Python 3.6+

Tkinter (usually included with Python)

No external dependencies

Running from Source
Clone or download the script

Ensure Python is installed

Run: python vfs_emulator.py
💻 Usage Examples
$ pwd
/
$ ls
home/
$ cd home/user/documents
$ pwd
/home/user/documents
$ ls
readme.txt
$ cat readme.txt
Default VFS
$ touch newfile.txt
$ ls
newfile.txt
readme.txt
ZIP Archive Format
# File content will be automatically decoded
'base64:' + base64.b64encode(b'File content').decode()
🔧 API Reference
VirtualFileSystem Methods
load_from_zip(zip_path)
Loads a virtual file system from a ZIP archive.

Parameters:

zip_path (str): Path to the ZIP file

Returns: True on success, False on failure

touch(filename)
Creates an empty file in the current directory.

Parameters:

filename (str): Name of the file to create

Returns: Tuple (success, message)

change_directory(path)
Changes the current working directory.

Parameters:

path (str): Target directory path

Returns: True on success, False on failure
🧪 Testing
The project includes comprehensive test utilities:

Test Scripts
test_touch.sh - Tests file creation functionality

test_all_commands.sh - Comprehensive command testing

Test VFS Archives
minimal.zip - Simple single-file VFS

multi.zip - Multiple files and directories

deep.zip - Deeply nested directory structure

Troubleshooting
Common Issues
ZIP files not loading:

Ensure files are base64 encoded with base64: prefix

Check file permissions

Script execution errors:

Verify script file exists and is readable

Check script syntax

GUI not starting:

Verify Tkinter is installed: python -m tkinter

📝 License
This project is open source and available under the MIT License.

🤝 Contributing
Contributions are welcome! Please feel free to submit pull requests or open issues for bugs and feature requests.
