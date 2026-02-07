#!/bin/bash
# Setup Script for RunPod-Slim with RTX 5090
# Minimal environment setup for Super Factory

set -e

echo "======================================"
echo "Super Factory Setup for RunPod-Slim"
echo "RTX 5090 / Blackwell Edition"
echo "======================================"
echo ""

PROJECT_DIR="/workspace/super-factory-open-code"
COMFYUI_DIR="/workspace/ComfyUI"

echo "[1/10] Checking GPU and CUDA..."
nvidia-smi --query-gpu=name --format=csv,noheader
echo ""

# Check if we're in runpod-slim
if [ -f "/etc/os-release" ]; then
    cat /etc/os-release | grep -i "ubuntu\|debian" || echo "Warning: Unknown OS"
fi

echo "[2/10] Updating system packages..."
apt-get update -qq
apt-get install -y -qq git wget curl python3-pip python3-venv nano

echo "[3/10] Setting up Python environment..."
python3 -m pip install --upgrade pip setuptools wheel

echo "[4/10] Checking PyTorch installation..."
python3 -c "import torch; print(f'PyTorch: {torch.__version__}'); print(f'CUDA: {torch.version.cuda}')" || {
    echo "PyTorch not found or CUDA not configured. Installing..."
    python3 -m pip install --pre torch torchvision torchaudio --index-url https://download.pytorch.org/whl/nightly/cu128
}

echo "[5/10] Creating directories..."
mkdir -p /workspace
mkdir -p "$COMFYUI_DIR"
mkdir -p "$PROJECT_DIR"

echo "[6/10] Installing ComfyUI..."
if [ ! -d "$COMFYUI_DIR/.git" ]; then
    cd /workspace
    rm -rf "$COMFYUI_DIR"  # Remove if exists but not a git repo
    git clone https://github.com/comfyanonymous/ComfyUI.git "$COMFYUI_DIR"
fi
cd "$COMFYUI_DIR"
git pull
python3 -m pip install -r requirements.txt

echo "[7/10] Installing custom nodes..."
mkdir -p "$COMFYUI_DIR/custom_nodes"
cd "$COMFYUI_DIR/custom_nodes"

# WAS Node Suite
if [ ! -d "was-node-suite-comfyui" ]; then
    echo "Installing WAS Node Suite..."
    git clone https://github.com/WASasquatch/was-node-suite-comfyui.git
    cd was-node-suite-comfyui
    python3 -m pip install -r requirements.txt
    cd ..
fi

# ComfyUI-Manager
if [ ! -d "ComfyUI-Manager" ]; then
    echo "Installing ComfyUI-Manager..."
    git clone https://github.com/ltdrdata/ComfyUI-Manager.git
fi

echo "[8/10] Installing additional dependencies..."
python3 -m pip install -q pillow numpy opencv-python

echo "[9/10] Creating launch script..."
cat > "$COMFYUI_DIR/start_rtx5090.sh" << 'EOF'
#!/bin/bash
cd "$(dirname "$0")"
echo "Starting ComfyUI on RTX 5090..."
export CUDA_VISIBLE_DEVICES=0
export PYTORCH_CUDA_ALLOC_CONF="max_split_size_mb:512"
python3 main.py \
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

echo "[10/10] Setup complete!"
echo ""
echo "======================================"
echo "NEXT STEPS:"
echo "======================================"
echo ""
echo "1. Clone your Super Factory repository:"
echo "   git clone https://github.com/yourusername/super-factory-open-code.git $PROJECT_DIR"
echo ""
echo "2. Generate prompts:"
echo "   cd $PROJECT_DIR && python3 scripts/generate_premium_prompts.py"
echo ""
echo "3. Download FLUX model:"
echo "   cd $COMFYUI_DIR/models/checkpoints"
echo "   wget -c 'https://huggingface.co/Kijai/flux-fp8/resolve/main/flux1-dev-fp8.safetensors'"
echo ""
echo "4. Start ComfyUI:"
echo "   cd $COMFYUI_DIR && ./start_rtx5090.sh"
echo ""
echo "======================================"
