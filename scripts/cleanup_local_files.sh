#!/bin/bash
# Cleanup script for local image files
# Files are backed up in Object Storage, so these can be safely removed
# Run when project size gets too large: bash scripts/cleanup_local_files.sh

echo "Cleaning up local image folders..."
rm -rf uploads/* generated/* exports/*
echo "Done! Freed up disk space. Files are still available in Object Storage."
