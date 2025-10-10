#!/bin/bash
# Comprehensive testing of all VFS
echo "=== COMPREHENSIVE VFS TESTING ==="

echo "1. Minimal VFS:"
python emulator.py --vfs minimal_vfs.zip --script test_vfs_basic.sh

echo ""
echo "2. Multi-file VFS:"
python emulator.py --vfs multi_file_vfs.zip --script test_vfs_navigation.sh

echo ""
echo "3. Deep structure VFS:"
python emulator.py --vfs deep_structure_vfs.zip --script test_vfs_deep.sh

echo ""
echo "4. Error test:"
python emulator.py --vfs minimal_vfs.zip --script test_vfs_errors.sh

echo "=== ALL TESTS COMPLETED ==="
