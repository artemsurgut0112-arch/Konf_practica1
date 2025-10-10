#!/bin/bash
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
