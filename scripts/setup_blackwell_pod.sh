#!/bin/bash
# Post-Startup Script for RunPod "ComfyUI - Blackwell Edition (5090 / B200)"
# This runs AFTER the pod starts with the Blackwell template
# Assumes ComfyUI is already installed and CUDA 12.8 is configured

set -e

echo "======================================"
echo "Super Factory Setup for Blackwell Pod"
echo "RTX 5090 / B200 Edition"
echo "======================================"
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

# Configuration
PROJECT_DIR="/workspace/super-factory-open-code"
COMFYUI_DIR="/workspace/ComfyUI"

echo -e "${YELLOW}[1/8] Checking environment...${NC}"

# Check if ComfyUI exists
if [ ! -d "$COMFYUI_DIR" ]; then
    echo -e "${RED}ERROR: ComfyUI not found at $COMFYUI_DIR${NC}"
    echo "This script expects the 'ComfyUI - Blackwell Edition' template."
    exit 1
fi

# Check GPU
echo -e "${YELLOW}Detecting GPU...${NC}"
nvidia-smi --query-gpu=name --format=csv,noheader | head -1
echo ""

# Check CUDA/PyTorch
echo -e "${YELLOW}Checking PyTorch & CUDA...${NC}"
python3 -c "import torch; print(f'PyTorch: {torch.__version__}'); print(f'CUDA: {torch.version.cuda}'); print(f'Device: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else \"N/A\"}')" || {
    echo -e "${RED}ERROR: PyTorch not properly installed${NC}"
    exit 1
}
echo ""

echo -e "${GREEN}✓ Environment check passed${NC}"
echo ""

echo -e "${YELLOW}[2/8] Cloning Super Factory repository...${NC}"
if [ ! -d "$PROJECT_DIR" ]; then
    cd /workspace
    git clone https://github.com/yourusername/super-factory-open-code.git "$PROJECT_DIR" 2>/dev/null || {
        echo -e "${YELLOW}⚠ Git clone failed. Trying alternative method...${NC}"
        echo "Please manually clone your repository to: $PROJECT_DIR"
        mkdir -p "$PROJECT_DIR"
    }
else
    echo "Repository already exists, updating..."
    cd "$PROJECT_DIR"
    git pull 2>/dev/null || echo "Could not update repository"
fi
echo -e "${GREEN}✓ Repository ready${NC}"
echo ""

echo -e "${YELLOW}[3/8] Installing WAS Node Suite...${NC}"
if [ ! -d "$COMFYUI_DIR/custom_nodes/was-node-suite-comfyui" ]; then
    cd "$COMFYUI_DIR/custom_nodes"
    git clone https://github.com/WASasquatch/was-node-suite-comfyui.git
    cd was-node-suite-comfyui
    pip install -r requirements.txt
    echo -e "${GREEN}✓ WAS Node Suite installed${NC}"
else
    echo -e "${GREEN}✓ WAS Node Suite already installed${NC}"
fi
echo ""

echo -e "${YELLOW}[4/8] Installing/Updating ComfyUI-Manager...${NC}"
if [ ! -d "$COMFYUI_DIR/custom_nodes/ComfyUI-Manager" ]; then
    cd "$COMFYUI_DIR/custom_nodes"
    git clone https://github.com/ltdrdata/ComfyUI-Manager.git
    echo -e "${GREEN}✓ ComfyUI-Manager installed${NC}"
else
    echo -e "${GREEN}✓ ComfyUI-Manager already installed${NC}"
fi
echo ""

echo -e "${YELLOW}[5/8] Generating premium prompts...${NC}"
if [ -d "$PROJECT_DIR" ] && [ -f "$PROJECT_DIR/scripts/generate_premium_prompts.py" ]; then
    cd "$PROJECT_DIR"
    python3 scripts/generate_premium_prompts.py
    echo -e "${GREEN}✓ Premium prompts generated${NC}"
else
    echo -e "${YELLOW}⚠ Could not generate prompts. Repository may not be properly cloned.${NC}"
    echo "Prompts will need to be generated manually after fixing repository."
fi
echo ""

echo -e "${YELLOW}[6/8] Creating optimized launch script...${NC}"
cat > "$COMFYUI_DIR/start_super_factory.sh" << 'EOF'
#!/bin/bash
# Optimized launch script for Super Factory on RTX 5090/B200

cd "$(dirname "$0")"

echo "=========================================="
echo "Starting ComfyUI - Super Factory Edition"
echo "RTX 5090 / B200 Optimized"
echo "=========================================="
echo ""

# Environment setup for Blackwell
export CUDA_VISIBLE_DEVICES=0
export PYTORCH_CUDA_ALLOC_CONF="max_split_size_mb:512"

# Launch ComfyUI with RTX 5090 optimizations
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

chmod +x "$COMFYUI_DIR/start_super_factory.sh"
echo -e "${GREEN}✓ Launch script created${NC}"
echo ""

echo -e "${YELLOW}[7/8] Creating workflow symlink...${NC}"
# Create symlink or copy workflow to ComfyUI user directory
mkdir -p "$COMFYUI_DIR/user/workflows"
if [ -f "$PROJECT_DIR/workflows/rtx5090_flux_premium_automated.json" ]; then
    cp "$PROJECT_DIR/workflows/rtx5090_flux_premium_automated.json" "$COMFYUI_DIR/user/workflows/"
    echo -e "${GREEN}✓ Workflow copied to ComfyUI${NC}"
else
    echo -e "${YELLOW}⚠ Workflow file not found. Will need to load manually.${NC}"
fi
echo ""

echo -e "${YELLOW}[8/8] Checking FLUX model...${NC}"
FLUX_MODEL="$COMFYUI_DIR/models/checkpoints/flux1-dev-fp8.safetensors"
if [ -f "$FLUX_MODEL" ]; then
    echo -e "${GREEN}✓ FLUX model found ($(du -h "$FLUX_MODEL" | cut -f1))${NC}"
    echo ""
    echo -e "${GREEN}========================================${NC}"
    echo -e "${GREEN}SETUP COMPLETE!${NC}"
    echo -e "${GREEN}========================================${NC}"
    echo ""
    echo "To start ComfyUI:"
    echo "  cd $COMFYUI_DIR"
    echo "  ./start_super_factory.sh"
    echo ""
    echo "Then:"
    echo "  1. Access ComfyUI at your pod's URL (port 8188)"
    echo "  2. Load workflow: rtx5090_flux_premium_automated.json"
    echo "  3. Set Character Selector to 1-21"
    echo "  4. Click Queue Prompt"
    echo ""
else
    echo -e "${YELLOW}⚠ FLUX model NOT found${NC}"
    echo ""
    echo "Download it with:"
    echo "  cd $COMFYUI_DIR/models/checkpoints"
    echo "  wget -c 'https://huggingface.co/Kijai/flux-fp8/resolve/main/flux1-dev-fp8.safetensors'"
    echo ""
    echo -e "${GREEN}========================================${NC}"
    echo -e "${GREEN}SETUP PARTIALLY COMPLETE${NC}"
    echo -e "${GREEN}========================================${NC}"
    echo ""
    echo "Next steps:"
    echo "  1. Download FLUX model (see command above)"
    echo "  2. Start ComfyUI: cd $COMFYUI_DIR && ./start_super_factory.sh"
    echo "  3. Load workflow and generate!"
    echo ""
fi

echo "Important file locations:"
echo "  Project:    $PROJECT_DIR"
echo "  ComfyUI:    $COMFYUI_DIR"
echo "  Models:     $COMFYUI_DIR/models/checkpoints/"
echo "  Output:     $COMFYUI_DIR/output/"
echo "  Prompts:    $PROJECT_DIR/input/"
echo ""
echo "========================================"
