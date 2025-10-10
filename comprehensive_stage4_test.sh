#!/bin/bash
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
