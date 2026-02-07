#!/bin/bash
# Alternative: Deploy Script for RunPod
# Use this if you prefer command-line deployment

echo "======================================"
echo "RunPod RTX 5090 Deployment Script"
echo "======================================"
echo ""

# Configuration
TEMPLATE_NAME="super-factory-flux-rtx5090"
GPU_TYPE="RTX 5090"
IMAGE="nvcr.io/nvidia/pytorch:25.01-py3"

echo "This script will deploy a RunPod instance with:"
echo "  - GPU: $GPU_TYPE"
echo "  - Image: $IMAGE"
echo "  - CUDA: 12.8"
echo "  - PyTorch: Nightly with cu128"
echo ""

# Check if runpodctl is installed
if ! command -v runpodctl &> /dev/null; then
    echo "Installing runpodctl..."
    wget -qO- https://runpod.io/install-runpodctl.sh | bash
fi

echo "Deploying pod..."
echo "Note: Make sure you're logged in with 'runpodctl config'"
echo ""

# Create pod using runpodctl
runpodctl create pod \
  --name "$TEMPLATE_NAME" \
  --gpu-type "$GPU_TYPE" \
  --image "$IMAGE" \
  --ports "8188:8188,22:22" \
  --volume-size 100 \
  --container-disk-size 50 \
  --env "CUDA_VERSION=12.8" \
  --env "PYTORCH_VERSION=nightly-cu128" \
  --env "PYTHON_VERSION=3.10" \
  --env "PYTORCH_CUDA_ALLOC_CONF=max_split_size_mb:512" \
  --cloud-type SECURE \
  --template-id community \
  --network-volume "super-factory-storage" \
  --start-script "$(cat << 'STARTUP'
#!/bin/bash
set -e

echo "========================================"
echo "Super Factory - RTX 5090 Auto-Setup"
echo "========================================"

PROJECT_DIR="/workspace/super-factory-open-code"
COMFYUI_DIR="/workspace/ComfyUI"

# Install PyTorch with CUDA 12.8
echo "[1/6] Installing PyTorch nightly with CUDA 12.8..."
python3 -m pip install --upgrade pip
python3 -m pip uninstall -y torch torchvision torchaudio 2>/dev/null || true
python3 -m pip install --pre torch torchvision torchaudio --index-url https://download.pytorch.org/whl/nightly/cu128

# Verify
echo "[2/6] Verifying installation..."
python3 -c "import torch; print(f'PyTorch: {torch.__version__}'); print(f'CUDA: {torch.version.cuda}'); print(f'Device: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else \"N/A\"}')"

# Clone repository
echo "[3/6] Setting up project..."
if [ ! -d "$PROJECT_DIR" ]; then
  cd /workspace
  git clone https://github.com/yourusername/super-factory-open-code.git "$PROJECT_DIR" 2>/dev/null || echo "Please clone repository manually"
fi

# Install ComfyUI
echo "[4/6] Installing ComfyUI..."
if [ ! -d "$COMFYUI_DIR" ]; then
  git clone https://github.com/comfyanonymous/ComfyUI.git "$COMFYUI_DIR"
fi
cd "$COMFYUI_DIR"
git pull
python3 -m pip install -r requirements.txt

# Install custom nodes
echo "[5/6] Installing custom nodes..."
mkdir -p "$COMFYUI_DIR/custom_nodes"
cd "$COMFYUI_DIR/custom_nodes"

if [ ! -d "was-node-suite-comfyui" ]; then
  git clone https://github.com/WASasquatch/was-node-suite-comfyui.git
  cd was-node-suite-comfyui && python3 -m pip install -r requirements.txt && cd ..
fi

if [ ! -d "ComfyUI-Manager" ]; then
  git clone https://github.com/ltdrdata/ComfyUI-Manager.git
fi

# Install Triton
echo "[6/6] Installing Triton..."
python3 -m pip install -U --pre triton

# Create launch script
cat > "$COMFYUI_DIR/start_rtx5090.sh" << 'EOF'
#!/bin/bash
cd "$(dirname "$0")"
echo "Starting ComfyUI on RTX 5090..."
export CUDA_VISIBLE_DEVICES=0
export PYTORCH_CUDA_ALLOC_CONF="max_split_size_mb:512"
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

echo "========================================"
echo "SETUP COMPLETE!"
echo "========================================"
echo ""
echo "Next steps:"
echo "1. Download FLUX: cd $COMFYUI_DIR/models/checkpoints && wget -c 'https://huggingface.co/Kijai/flux-fp8/resolve/main/flux1-dev-fp8.safetensors'"
echo "2. Generate prompts: cd $PROJECT_DIR && python3 scripts/generate_premium_prompts.py"
echo "3. Start ComfyUI: cd $COMFYUI_DIR && ./start_rtx5090.sh"
echo "========================================"
STARTUP
)"

echo ""
echo "Pod deployed successfully!"
echo "Check your RunPod dashboard for connection details."
