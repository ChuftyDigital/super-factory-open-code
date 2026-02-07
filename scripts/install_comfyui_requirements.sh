#!/bin/bash
#
# ComfyUI Model and Node Installation Script
# Downloads all required models for the Character Generation System
#
# Usage: bash install_comfyui_requirements.sh [comfyui_path]
# Default path: /workspace/ComfyUI

set -e  # Exit on error

echo "=========================================="
echo "ComfyUI Model & Node Installer"
echo "Character Generation System"
echo "=========================================="

# Configuration
COMFYUI_PATH="${1:-/workspace/ComfyUI}"
MODELS_DIR="$COMFYUI_PATH/models"
CUSTOM_NODES_DIR="$COMFYUI_PATH/custom_nodes"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print status
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if ComfyUI directory exists
check_comfyui() {
    if [ ! -d "$COMFYUI_PATH" ]; then
        print_error "ComfyUI directory not found: $COMFYUI_PATH"
        echo "Please specify the correct path:"
        echo "  bash install_comfyui_requirements.sh /path/to/ComfyUI"
        exit 1
    fi
    print_status "ComfyUI found at: $COMFYUI_PATH"
}

# Create directory structure
create_directories() {
    print_status "Creating directory structure..."
    
    mkdir -p "$MODELS_DIR"/checkpoints
    mkdir -p "$MODELS_DIR"/clip
    mkdir -p "$MODELS_DIR"/clip_vision
    mkdir -p "$MODELS_DIR"/controlnet
    mkdir -p "$MODELS_DIR"/ipadapter
    mkdir -p "$MODELS_DIR"/instantid
    mkdir -p "$MODELS_DIR"/upscale_models
    mkdir -p "$MODELS_DIR"/ultralytics/bbox
    mkdir -p "$MODELS_DIR"/sams
    
    print_status "Directory structure created"
}

# Download with progress bar and retry
download_file() {
    local url=$1
    local output=$2
    local max_retries=3
    local retry=0
    
    while [ $retry -lt $max_retries ]; do
        if wget --progress=bar:force -O "$output" "$url" 2>&1 | tail -20; then
            return 0
        fi
        
        retry=$((retry + 1))
        print_warning "Download failed, retrying ($retry/$max_retries)..."
        sleep 5
    done
    
    return 1
}

# Download core diffusion models
download_core_models() {
    print_status "Downloading core diffusion models (this will take several minutes)..."
    
    # Z-Image Base Model (~6GB)
    if [ ! -f "$MODELS_DIR/checkpoints/z_image_base.safetensors" ]; then
        print_status "Downloading Z-Image Base Model (~6GB)..."
        download_file \
            "https://huggingface.co/Comfy-Org/z_image_Base/resolve/main/z_image_base.safetensors" \
            "$MODELS_DIR/checkpoints/z_image_base.safetensors" \
            || print_error "Failed to download Z-Image Base"
    else
        print_status "Z-Image Base already exists, skipping"
    fi
    
    # Z-Image Turbo Model (~6GB)
    if [ ! -f "$MODELS_DIR/checkpoints/z_image_turbo.safetensors" ]; then
        print_status "Downloading Z-Image Turbo Model (~6GB)..."
        download_file \
            "https://huggingface.co/Comfy-Org/z_image_Turbo/resolve/main/z_image_turbo.safetensors" \
            "$MODELS_DIR/checkpoints/z_image_turbo.safetensors" \
            || print_error "Failed to download Z-Image Turbo"
    else
        print_status "Z-Image Turbo already exists, skipping"
    fi
}

# Download CLIP models
download_clip_models() {
    print_status "Downloading CLIP models..."
    
    # CLIP Vision for IPAdapter
    if [ ! -f "$MODELS_DIR/clip_vision/CLIP-ViT-H-14-laion2B-s32B-b79K.safetensors" ]; then
        print_status "Downloading CLIP Vision model (~2GB)..."
        download_file \
            "https://huggingface.co/h94/IP-Adapter/resolve/main/models/image_encoder/model.safetensors" \
            "$MODELS_DIR/clip_vision/CLIP-ViT-H-14-laion2B-s32B-b79K.safetensors" \
            || print_error "Failed to download CLIP Vision"
    else
        print_status "CLIP Vision already exists, skipping"
    fi
}

# Download IPAdapter models
download_ipadapter_models() {
    print_status "Downloading IPAdapter models..."
    
    # IPAdapter Plus SD1.5
    if [ ! -f "$MODELS_DIR/ipadapter/ip-adapter-plus_sd15.bin" ]; then
        print_status "Downloading IPAdapter Plus SD1.5 (~400MB)..."
        download_file \
            "https://huggingface.co/h94/IP-Adapter/resolve/main/models/ip-adapter-plus_sd15.bin" \
            "$MODELS_DIR/ipadapter/ip-adapter-plus_sd15.bin" \
            || print_error "Failed to download IPAdapter Plus SD1.5"
    else
        print_status "IPAdapter Plus SD1.5 already exists, skipping"
    fi
    
    # IPAdapter Plus SDXL
    if [ ! -f "$MODELS_DIR/ipadapter/ip-adapter-plus_sdxl_vit-h.bin" ]; then
        print_status "Downloading IPAdapter Plus SDXL (~700MB)..."
        download_file \
            "https://huggingface.co/h94/IP-Adapter/resolve/main/models/ip-adapter-plus_sdxl_vit-h.bin" \
            "$MODELS_DIR/ipadapter/ip-adapter-plus_sdxl_vit-h.bin" \
            || print_error "Failed to download IPAdapter Plus SDXL"
    else
        print_status "IPAdapter Plus SDXL already exists, skipping"
    fi
}

# Download InstantID models
download_instantid_models() {
    print_status "Downloading InstantID models..."
    
    # InstantID Adapter
    if [ ! -f "$MODELS_DIR/instantid/ip-adapter.bin" ]; then
        print_status "Downloading InstantID Adapter (~400MB)..."
        download_file \
            "https://huggingface.co/InstantX/InstantID/resolve/main/ip-adapter.bin" \
            "$MODELS_DIR/instantid/ip-adapter.bin" \
            || print_error "Failed to download InstantID Adapter"
    else
        print_status "InstantID Adapter already exists, skipping"
    fi
    
    # InstantID ControlNet
    if [ ! -f "$MODELS_DIR/controlnet/diffusion_pytorch_model.safetensors" ]; then
        print_status "Downloading InstantID ControlNet (~1.2GB)..."
        download_file \
            "https://huggingface.co/InstantX/InstantID/resolve/main/ControlNetModel/diffusion_pytorch_model.safetensors" \
            "$MODELS_DIR/controlnet/diffusion_pytorch_model.safetensors" \
            || print_error "Failed to download InstantID ControlNet"
    else
        print_status "InstantID ControlNet already exists, skipping"
    fi
}

# Download ControlNet models
download_controlnet_models() {
    print_status "Downloading ControlNet models..."
    
    # OpenPose ControlNet
    if [ ! -f "$MODELS_DIR/controlnet/control_v11p_sd15_openpose.pth" ]; then
        print_status "Downloading OpenPose ControlNet (~1.2GB)..."
        download_file \
            "https://huggingface.co/lllyasviel/ControlNet-v1-1/resolve/main/control_v11p_sd15_openpose.pth" \
            "$MODELS_DIR/controlnet/control_v11p_sd15_openpose.pth" \
            || print_error "Failed to download OpenPose ControlNet"
    else
        print_status "OpenPose ControlNet already exists, skipping"
    fi
}

# Download upscale models
download_upscale_models() {
    print_status "Downloading upscale models..."
    
    # 4x ClearReality
    if [ ! -f "$MODELS_DIR/upscale_models/4x-ClearRealityV1.pth" ]; then
        print_status "Downloading 4x ClearReality (~60MB)..."
        download_file \
            "https://huggingface.co/uwg/upscaler/resolve/main/ESRGAN/4x-ClearRealityV1.pth" \
            "$MODELS_DIR/upscale_models/4x-ClearRealityV1.pth" \
            || print_error "Failed to download 4x ClearReality"
    else
        print_status "4x ClearReality already exists, skipping"
    fi
}

# Download face detection models
download_face_models() {
    print_status "Downloading face detection models..."
    
    # YOLO Face Detection
    if [ ! -f "$MODELS_DIR/ultralytics/bbox/face_yolov8m.pt" ]; then
        print_status "Downloading YOLO Face Detection (~50MB)..."
        download_file \
            "https://huggingface.co/Bingsu/adetailer/resolve/main/face_yolov8m.pt" \
            "$MODELS_DIR/ultralytics/bbox/face_yolov8m.pt" \
            || print_error "Failed to download YOLO Face Detection"
    else
        print_status "YOLO Face Detection already exists, skipping"
    fi
    
    # SAM Model
    if [ ! -f "$MODELS_DIR/sams/sam_vit_b_01ec64.pth" ]; then
        print_status "Downloading SAM Model (~375MB)..."
        download_file \
            "https://huggingface.co/daswerth/sd-webui-segment-anything/resolve/main/sam_vit_b_01ec64.pth" \
            "$MODELS_DIR/sams/sam_vit_b_01ec64.pth" \
            || print_error "Failed to download SAM Model"
    else
        print_status "SAM Model already exists, skipping"
    fi
}

# Install custom nodes via git
install_custom_nodes() {
    print_status "Installing custom nodes..."
    
    cd "$CUSTOM_NODES_DIR"
    
    # ComfyUI-Manager
    if [ ! -d "ComfyUI-Manager" ]; then
        print_status "Installing ComfyUI-Manager..."
        git clone https://github.com/ltdrdata/ComfyUI-Manager.git
        cd ComfyUI-Manager
        pip install -r requirements.txt
        cd ..
    else
        print_status "ComfyUI-Manager already installed, updating..."
        cd ComfyUI-Manager
        git pull
        cd ..
    fi
    
    # IPAdapter Plus
    if [ ! -d "ComfyUI_IPAdapter_plus" ]; then
        print_status "Installing IPAdapter Plus..."
        git clone https://github.com/cubiq/ComfyUI_IPAdapter_plus.git
    else
        print_status "IPAdapter Plus already installed, updating..."
        cd ComfyUI_IPAdapter_plus
        git pull
        cd ..
    fi
    
    # InstantID
    if [ ! -d "ComfyUI_InstantID" ]; then
        print_status "Installing InstantID..."
        git clone https://github.com/cubiq/ComfyUI_InstantID.git
    else
        print_status "InstantID already installed, updating..."
        cd ComfyUI_InstantID
        git pull
        cd ..
    fi
    
    # Impact Pack (FaceDetailer)
    if [ ! -d "ComfyUI-Impact-Pack" ]; then
        print_status "Installing Impact Pack..."
        git clone https://github.com/ltdrdata/ComfyUI-Impact-Pack.git
        cd ComfyUI-Impact-Pack
        pip install -r requirements.txt
        cd ..
    else
        print_status "Impact Pack already installed, updating..."
        cd ComfyUI-Impact-Pack
        git pull
        pip install -r requirements.txt
        cd ..
    fi
    
    # ControlNet Aux
    if [ ! -d "comfyui_controlnet_aux" ]; then
        print_status "Installing ControlNet Aux..."
        git clone https://github.com/Fannovel16/comfyui_controlnet_aux.git
        cd comfyui_controlnet_aux
        pip install -r requirements.txt
        cd ..
    else
        print_status "ControlNet Aux already installed, updating..."
        cd comfyui_controlnet_aux
        git pull
        pip install -r requirements.txt
        cd ..
    fi
    
    # WAS Node Suite (useful utilities)
    if [ ! -d "was-node-suite-comfyui" ]; then
        print_status "Installing WAS Node Suite..."
        git clone https://github.com/WASasquatch/was-node-suite-comfyui.git
        cd was-node-suite-comfyui
        pip install -r requirements.txt
        cd ..
    else
        print_status "WAS Node Suite already installed, updating..."
        cd was-node-suite-comfyui
        git pull
        cd ..
    fi
    
    print_status "Custom nodes installed/updated"
}

# Verify installation
verify_installation() {
    print_status "Verifying installation..."
    
    local missing=()
    
    # Check core models
    [ ! -f "$MODELS_DIR/checkpoints/z_image_base.safetensors" ] && missing+=("Z-Image Base")
    [ ! -f "$MODELS_DIR/checkpoints/z_image_turbo.safetensors" ] && missing+=("Z-Image Turbo")
    
    # Check CLIP
    [ ! -f "$MODELS_DIR/clip_vision/CLIP-ViT-H-14-laion2B-s32B-b79K.safetensors" ] && missing+=("CLIP Vision")
    
    # Check IPAdapter
    [ ! -f "$MODELS_DIR/ipadapter/ip-adapter-plus_sd15.bin" ] && missing+=("IPAdapter SD1.5")
    [ ! -f "$MODELS_DIR/ipadapter/ip-adapter-plus_sdxl_vit-h.bin" ] && missing+=("IPAdapter SDXL")
    
    # Check InstantID
    [ ! -f "$MODELS_DIR/instantid/ip-adapter.bin" ] && missing+=("InstantID")
    [ ! -f "$MODELS_DIR/controlnet/diffusion_pytorch_model.safetensors" ] && missing+=("InstantID ControlNet")
    
    # Check ControlNet
    [ ! -f "$MODELS_DIR/controlnet/control_v11p_sd15_openpose.pth" ] && missing+=("OpenPose ControlNet")
    
    # Check upscale
    [ ! -f "$MODELS_DIR/upscale_models/4x-ClearRealityV1.pth" ] && missing+=("4x ClearReality")
    
    # Check face detection
    [ ! -f "$MODELS_DIR/ultralytics/bbox/face_yolov8m.pt" ] && missing+=("YOLO Face")
    [ ! -f "$MODELS_DIR/sams/sam_vit_b_01ec64.pth" ] && missing+=("SAM")
    
    # Check nodes
    [ ! -d "$CUSTOM_NODES_DIR/ComfyUI-Manager" ] && missing+=("ComfyUI-Manager")
    [ ! -d "$CUSTOM_NODES_DIR/ComfyUI_IPAdapter_plus" ] && missing+=("IPAdapter Plus")
    [ ! -d "$CUSTOM_NODES_DIR/ComfyUI_InstantID" ] && missing+=("InstantID")
    [ ! -d "$CUSTOM_NODES_DIR/ComfyUI-Impact-Pack" ] && missing+=("Impact Pack")
    
    if [ ${#missing[@]} -eq 0 ]; then
        print_status "✓ All models and nodes installed successfully!"
        return 0
    else
        print_error "Missing components:"
        for item in "${missing[@]}"; do
            echo "  - $item"
        done
        return 1
    fi
}

# Print disk usage
print_disk_usage() {
    print_status "Disk usage:"
    du -sh "$MODELS_DIR"/* 2>/dev/null | sort -h
}

# Main installation process
main() {
    echo ""
    echo "This script will download approximately 18GB of models"
    echo "and install 5 custom node packages."
    echo ""
    read -p "Continue? (y/n) " -n 1 -r
    echo
    
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Installation cancelled"
        exit 0
    fi
    
    # Run installation steps
    check_comfyui
    create_directories
    
    # Download models
    download_core_models
    download_clip_models
    download_ipadapter_models
    download_instantid_models
    download_controlnet_models
    download_upscale_models
    download_face_models
    
    # Install nodes
    install_custom_nodes
    
    # Verify and report
    echo ""
    echo "=========================================="
    if verify_installation; then
        echo "INSTALLATION COMPLETE!"
        echo "=========================================="
        print_disk_usage
        echo ""
        echo "Next steps:"
        echo "1. Start ComfyUI: python $COMFYUI_PATH/main.py"
        echo "2. Load the workflow from: workflows/master_character_generation_workflow.json"
        echo "3. Run: python scripts/organize_reference_images.py"
        echo "4. Add your 63 reference images"
        echo "5. Start batch generation!"
    else
        echo "INSTALLATION INCOMPLETE"
        echo "=========================================="
        echo "Some components failed to download."
        echo "Check the error messages above and retry."
        exit 1
    fi
}

# Run main function
main