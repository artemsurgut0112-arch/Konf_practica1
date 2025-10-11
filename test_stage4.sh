#!/bin/bash
echo "=== Testing Stage 4 Commands ==="

echo "1. Basic navigation:"
pwd
ls
cd home
ls
cd user/documents
pwd
ls
cd ../..
pwd

echo "2. File operations:"
cat multiline.txt
cat short.txt

echo "3. Head command:"
head multiline.txt
head -n 3 multiline.txt
head short.txt

echo "4. Tail command:"
tail multiline.txt
tail -n 3 multiline.txt
tail short.txt

echo "5. History command:"
history
ls
pwd
history -n 3

echo "6. Error handling:"
cd /invalid
head missing.txt
tail nofile.txt

echo "=== Test completed ==="
