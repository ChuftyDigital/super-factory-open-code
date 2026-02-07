#!/bin/bash
# Install WAS Node Suite for ComfyUI Automation
# This enables loading prompts from files and batch processing

cd /workspace/runpod-slim/ComfyUI/custom_nodes

echo "Installing WAS Node Suite..."
git clone https://github.com/WASasquatch/was-node-suite-comfyui.git

cd was-node-suite-comfyui
pip install -r requirements.txt

echo "✓ WAS Node Suite installed!"
echo ""
echo "Key features for automation:"
echo "- Text Load From File node (load prompts from .txt files)"
echo "- Text Concatenate node (combine strings)"
echo "- Text Random Line node (cycle through prompts)"
echo "- Save Text node (save filenames)"
echo "- Number Counter node (for batch processing)"
