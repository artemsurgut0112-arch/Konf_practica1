#!/bin/bash
# Testing VFS navigation
echo "=== NAVIGATION TEST ==="
pwd
ls -la
cd projects
ls
cat project1.py
cd ../config
ls
cat settings.conf
cd /
tree
