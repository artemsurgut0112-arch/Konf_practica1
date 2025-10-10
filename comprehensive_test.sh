#!/bin/bash
# Comprehensive emulator testing
echo "=== COMPREHENSIVE EMULATOR TEST ==="

echo "--- Test 1: Basic commands ---"
python emulator.py --vfs minimal_vfs.zip << EOF
pwd
ls
cd home
ls
cd user/documents
cat welcome.txt
cd /
vfs-info
tree
find welcome
EOF

echo ""
echo "--- Test 2: Navigation and files ---"
python emulator.py --vfs multi_file_vfs.zip << EOF
ls
cd projects
ls
cat project1.py
cd ../config
cat settings.conf
cd /
find .py
tree
EOF

echo ""
echo "--- Test 3: Deep structure ---"
python emulator.py --vfs deep_structure_vfs.zip << EOF
cd level1/level2/level3
pwd
cat deep_file.txt
cd /home/user/documents/work/project/src
cat main.py
cd /etc/nginx/conf.d
cat default.conf
cd /
vfs-info
tree
EOF

echo ""
echo "--- Test 4: Error handling ---"
python emulator.py --vfs minimal_vfs.zip << EOF
echo "Starting error test"
ls /invalid
cd /nonexistent/path
cat unknown_file
cd home
echo "Commands after errors should work"
pwd
ls
EOF

echo "=== TESTING COMPLETED ==="
