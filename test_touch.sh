#!/bin/bash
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
