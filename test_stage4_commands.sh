#!/bin/bash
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
