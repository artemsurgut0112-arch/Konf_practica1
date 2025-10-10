#!/bin/bash
# Testing deep structure VFS
echo "=== DEEP STRUCTURE TEST ==="
pwd
cd level1/level2/level3
pwd
ls
cat deep_file.txt
cd /usr/local/bin
pwd
ls
cat script.sh
cd /home/user/documents/work/project/src
pwd
ls
cat main.py
cd /etc/nginx/conf.d
pwd
ls
cat default.conf
cd /
vfs-info
