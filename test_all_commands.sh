#!/bin/bash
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
