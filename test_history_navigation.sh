#!/bin/bash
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
