#!/bin/bash
# Testing error handling in VFS
echo "=== ERROR HANDLING TEST ==="
ls /nonexistent_directory
cd /invalid/path
cat unknown_file.txt
find .txt
cd /home
find conf
echo "Test completed (should continue after errors)"
