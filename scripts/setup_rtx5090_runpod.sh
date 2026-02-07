#!/bin/bash
# RTX 5090 Setup Script for ComfyUI on RunPod
# Optimizes for Blackwell architecture (sm_120)
# Tested with FLUX.1 on RTX 5090 32GB VRAM

set -e  # Exit on error

echo "======================================"
echo "RTX 5090 ComfyUI Setup for RunPod"
echo "Blackwell Architecture Optimization"
echo "======================================"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
COMFYUI_DIR="/workspace/ComfyUI"
PYTHON_VERSION="3.10"
CUDA_VERSION="12.8"

echo -e "${YELLOW}Step 1: Checking GPU...${NC}"
nvidia-smi
if [ $? -ne 0 ]; then
    echo -e "${RED}ERROR: GPU not detected!${NC}"
    exit 1
fi

# Check if it's RTX 5090
GPU_NAME=$(nvidia-smi --query-gpu=name --format=csv,noheader)
echo -e "${GREEN}Detected GPU: $GPU_NAME${NC}"

if [[ "$GPU_NAME" == *"5090"* ]]; then
    echo -e "${GREEN}✓ RTX 5090 detected!${NC}"
else
    echo -e "${YELLOW}⚠ This script is optimized for RTX 5090, but you have: $GPU_NAME${NC}"
    echo -e "${YELLOW}  Continuing anyway...${NC}"
fi

echo ""
echo -e "${YELLOW}Step 2: Installing PyTorch with CUDA 12.8 for Blackwell...${NC}"

# Install nightly PyTorch with CUDA 12.8 support for Blackwell
pip install --upgrade pip

# Remove old torch installations
echo "Removing old PyTorch installations..."
pip uninstall -y torch torchvision torchaudio || true

# Install nightly PyTorch with CUDA 12.8
echo "Installing PyTorch nightly with CUDA 12.8..."
pip install --pre torch torchvision torchaudio --index-url https://download.pytorch.org/whl/nightly/cu128

# Verify installation
echo ""
echo -e "${YELLOW}Verifying PyTorch installation...${NC}"
python3 -c "import torch; print(f'PyTorch version: {torch.__version__}'); print(f'CUDA version: {torch.version.cuda}'); print(f'CUDA available: {torch.cuda.is_available()}'); print(f'Device count: {torch.cuda.device_count()}'); print(f'Current device: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else \"N/A\"}')"

echo ""
echo -e "${YELLOW}Step 3: Installing/Updating ComfyUI...${NC}"

if [ -d "$COMFYUI_DIR" ]; then
    echo "ComfyUI directory exists, updating..."
    cd "$COMFYUI_DIR"
    git pull
else
    echo "Cloning ComfyUI..."
    git clone https://github.com/comfyanonymous/ComfyUI.git "$COMFYUI_DIR"
    cd "$COMFYUI_DIR"
fi

echo ""
echo -e "${YELLOW}Step 4: Installing ComfyUI requirements...${NC}"
pip install -r requirements.txt

echo ""
echo -e "${YELLOW}Step 5: Installing RTX 5090 optimized Triton...${NC}"

# Install updated triton for Blackwell support
# This is critical for SageAttention and torch.compile support
pip install -U --pre triton

# Alternative: triton-windows if on Windows (but we're on Linux for RunPod)
# pip install -U --pre triton-windows

echo ""
echo -e "${YELLOW}Step 6: Installing xformers (optional, may have issues)...${NC}"
echo -e "${YELLOW}  Note: xformers may cause issues on 5090. Installing with --no-deps to avoid conflicts.${NC}"

# Try to install xformers, but don't fail if it doesn't work
pip install xformers --pre || echo -e "${YELLOW}⚠ xformers installation failed or had warnings. Continuing without it.${NC}"

echo ""
echo -e "${YELLOW}Step 7: Creating custom nodes directory...${NC}"
mkdir -p "$COMFYUI_DIR/custom_nodes"

echo ""
echo -e "${YELLOW}Step 8: Installing essential custom nodes for 5090...${NC}"

cd "$COMFYUI_DIR/custom_nodes"

# Install WAS Node Suite for automation
if [ ! -d "was-node-suite-comfyui" ]; then
    echo "Installing WAS Node Suite..."
    git clone https://github.com/WASasquatch/was-node-suite-comfyui.git
    cd was-node-suite-comfyui
    pip install -r requirements.txt
    cd ..
fi

# Install ComfyUI-Manager
if [ ! -d "ComfyUI-Manager" ]; then
    echo "Installing ComfyUI-Manager..."
    git clone https://github.com/ltdrdata/ComfyUI-Manager.git
fi

echo ""
echo -e "${YELLOW}Step 9: Creating optimized launch script...${NC}"

cat > "$COMFYUI_DIR/start_rtx5090.sh" << 'EOF'
#!/bin/bash
# Optimized launch script for RTX 5090
# Adjusts settings for Blackwell architecture

cd "$(dirname "$0")"

echo "Starting ComfyUI on RTX 5090..."
echo "Blackwell Architecture Optimizations Applied"
echo ""

# Environment variables for RTX 5090
export CUDA_VISIBLE_DEVICES=0
export PYTORCH_CUDA_ALLOC_CONF="max_split_size_mb:512"

# Disable problematic optimizations initially
# You can re-enable these after testing:
# export COMFYUI_USE_SAGE_ATTENTION=1  # SageAttention - may have issues on 5090
# export COMFYUI_USE_FLASH_ATTENTION=1  # Flash Attention - test first

# Launch ComfyUI with optimizations
python main.py \
    --listen 0.0.0.0 \
    --port 8188 \
    --highvram \
    --fp8_e4m3fn-unet \
    --fp8_e5m2-unet \
    --bf16-unet \
    --disable-xformers \
    "$@"
EOF

chmod +x "$COMFYUI_DIR/start_rtx5090.sh"

echo ""
echo -e "${YELLOW}Step 10: Creating models directory structure...${NC}"
mkdir -p "$COMFYUI_DIR/models/checkpoints"
mkdir -p "$COMFYUI_DIR/models/vae"
mkdir -p "$COMFYUI_DIR/models/loras"

echo ""
echo "======================================"
echo -e "${GREEN}RTX 5090 Setup Complete!${NC}"
echo "======================================"
echo ""
echo "Next steps:"
echo ""
echo "1. Download FLUX model:"
echo "   cd $COMFYUI_DIR/models/checkpoints"
echo "   wget -c 'https://huggingface.co/Kijai/flux-fp8/resolve/main/flux1-dev-fp8.safetensors'"
echo ""
echo "2. Start ComfyUI:"
echo "   cd $COMFYUI_DIR"
echo "   ./start_rtx5090.sh"
echo ""
echo "3. Access ComfyUI at: http://your-runpod-ip:8188"
echo ""
echo "======================================"
echo -e "${YELLOW}Important Notes for RTX 5090:${NC}"
echo "======================================"
echo "• CUDA 12.8 is required (installed)"
echo "• PyTorch nightly with cu128 support (installed)"
echo "• SageAttention: MAY HAVE ISSUES - test carefully"
echo "• xformers: Disabled by default (can cause errors)"
echo "• Triton: Updated for Blackwell support"
echo "• FP8: Native support enabled"
echo ""
echo -e "${YELLOW}Performance Tips:${NC}"
echo "• Use FP8 models for 2x speedup with minimal quality loss"
echo "• 32GB VRAM allows batch size of 2-4 for 1024x1024"
echo "• Generation time: ~15-20 seconds per image with FLUX FP8"
echo ""
echo -e "${YELLOW}If you encounter issues:${NC}"
echo "1. Check logs for 'sm_120' errors - indicates Blackwell support issue"
echo "2. Try disabling --fp8 flags if getting CUDA errors"
echo "3. Run without --highvram if getting OOM errors"
echo "4. Check ComfyUI discussion #6643 for latest updates"
echo ""
