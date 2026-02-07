# Installation Guide

Complete setup instructions for the Model Character Generation System on RunPod with 24GB GPU.

## Prerequisites

- RunPod account with credits
- Basic knowledge of ComfyUI
- 50-100GB storage space

## Step 1: Deploy RunPod Instance

### Recommended Template

1. Go to RunPod Console
2. Click "Deploy"
3. Select "ComfyUI" template (PyTorch 2.1 + CUDA 12.1)
4. **GPU**: NVIDIA RTX 4090 (24GB VRAM)
5. **Storage**: 100GB Container Disk
6. **Network Volume**: Optional but recommended for persistence

### Alternative: Use Custom Template

If ComfyUI template not available:
1. Select "PyTorch" template
2. Install ComfyUI manually (see Step 2)

## Step 2: Install ComfyUI

### SSH into your RunPod instance

```bash
# Connect via SSH (copy command from RunPod console)
ssh root@your-runpod-ip
```

### Install ComfyUI

```bash
# Navigate to workspace
cd /workspace

# Clone ComfyUI
git clone https://github.com/comfyanonymous/ComfyUI.git
cd ComfyUI

# Install dependencies
pip install -r requirements.txt

# Verify installation
python main.py --help
```

### Install ComfyUI Manager

```bash
cd custom_nodes
git clone https://github.com/ltdrdata/ComfyUI-Manager.git
cd ComfyUI-Manager
pip install -r requirements.txt
```

## Step 3: Install Required Custom Nodes

### Method 1: Using ComfyUI Manager (Recommended)

1. Start ComfyUI: `python main.py --listen 0.0.0.0`
2. Open browser: `http://your-runpod-ip:8188`
3. Click "Manager" button
4. Click "Install Custom Nodes"
5. Search and install each:

**Required Nodes:**
```
ComfyUI_IPAdapter_plus
ComfyUI-InstantID
ComfyUI-Impact-Pack
ComfyUI-ControlNet-Aux
ComfyUI-Manager
ComfyUI-Custom-Scripts
```

### Method 2: Manual Installation

```bash
cd /workspace/ComfyUI/custom_nodes

# IPAdapter Plus
git clone https://github.com/cubiq/ComfyUI_IPAdapter_plus.git

# InstantID
git clone https://github.com/cubiq/ComfyUI_InstantID.git

# Impact Pack (FaceDetailer)
git clone https://github.com/ltdrdata/ComfyUI-Impact-Pack.git
cd ComfyUI-Impact-Pack
pip install -r requirements.txt
cd ..

# ControlNet Aux
git clone https://github.com/Fannovel16/comfyui_controlnet_aux.git
cd comfyui_controlnet_aux
pip install -r requirements.txt
cd ..
```

## Step 4: Download Required Models

### Create Model Directories

```bash
cd /workspace/ComfyUI/models

mkdir -p checkpoints
mkdir -p clip
mkdir -p clip_vision
mkdir -p controlnet
mkdir -p ipadapter
mkdir -p instantid
mkdir -p upscale_models
mkdir -p ultralytics/bbox
mkdir -p sams
```

### Download Models

Use the provided download script:

```bash
cd /workspace/ComfyUI

# Create download script
cat > download_models.sh << 'EOF'
#!/bin/bash

# Z-Image Base Model
wget -P models/checkpoints/ "https://huggingface.co/Comfy-Org/z_image_Base/resolve/main/z_image_base.safetensors"

# Z-Image Turbo Model  
wget -P models/checkpoints/ "https://huggingface.co/Comfy-Org/z_image_Turbo/resolve/main/z_image_turbo.safetensors"

# CLIP Models
wget -P models/clip/ "https://huggingface.co/CASIA-LM/Chinese-CLIP/resolve/main/text_encoder/pytorch_model.bin"

# CLIP Vision (for IPAdapter)
wget -P models/clip_vision/ "https://huggingface.co/h94/IP-Adapter/resolve/main/models/image_encoder/model.safetensors" -O "CLIP-ViT-H-14-laion2B-s32B-b79K.safetensors"

# IPAdapter Models
wget -P models/ipadapter/ "https://huggingface.co/h94/IP-Adapter/resolve/main/models/ip-adapter-plus_sd15.bin"
wget -P models/ipadapter/ "https://huggingface.co/h94/IP-Adapter/resolve/main/models/ip-adapter-plus_sdxl_vit-h.bin"

# InstantID Models
wget -P models/instantid/ "https://huggingface.co/InstantX/InstantID/resolve/main/ip-adapter.bin"
wget -P models/controlnet/ "https://huggingface.co/InstantX/InstantID/resolve/main/ControlNetModel/diffusion_pytorch_model.safetensors"

# ControlNet Models
wget -P models/controlnet/ "https://huggingface.co/lllyasviel/ControlNet-v1-1/resolve/main/control_v11p_sd15_openpose.pth"

# Upscale Model
wget -P models/upscale_models/ "https://huggingface.co/uwg/upscaler/resolve/main/ESRGAN/4x-ClearRealityV1.pth"

# Face Detection (YOLO)
wget -P models/ultralytics/bbox/ "https://huggingface.co/Bingsu/adetailer/resolve/main/face_yolov8m.pt"

# SAM Model
wget -P models/sams/ "https://huggingface.co/daswerth/sd-webui-segment-anything/resolve/main/sam_vit_b_01ec64.pth"

echo "Model downloads complete!"
EOF

chmod +x download_models.sh
./download_models.sh
```

### Alternative: Use Hugging Face CLI

```bash
# Install huggingface-cli
pip install huggingface-hub

# Login (optional, for gated models)
huggingface-cli login

# Download with CLI
huggingface-cli download Comfy-Org/z_image_Base --local-dir models/checkpoints/
```

## Step 5: Upload Workflow System

### Method 1: Direct Upload

1. Open RunPod JupyterLab (Port 8888)
2. Navigate to `/workspace/ComfyUI/`
3. Create folder: `## Super Factory - Open Code ##`
4. Upload all workflow files via drag & drop

### Method 2: Git Clone

```bash
cd /workspace/ComfyUI

# If you have a git repo
git clone <your-repo-url> "## Super Factory - Open Code ##"

# Or manually create structure
mkdir -p "## Super Factory - Open Code ##"
cd "## Super Factory - Open Code ##"
mkdir -p workflows scripts templates docs input/personas input/reference_images output
```

### Method 3: SCP/SFTP

```bash
# From local machine
scp -r "C:\## Super Factory - Open Code ##"/* root@your-runpod-ip:/workspace/ComfyUI/\#\#\ Super\ Factory\ -\ Open\ Code\ \#\#/
```

## Step 6: Verify Installation

### Test ComfyUI

```bash
cd /workspace/ComfyUI

# Start ComfyUI
python main.py --listen 0.0.0.0 --port 8188

# Check logs for errors
```

### Load Test Workflow

1. Open browser: `http://your-runpod-ip:8188`
2. Click "Load" button
3. Select: `workflows/master_character_generation_workflow.json`
4. Check for red/missing nodes
5. Install any missing custom nodes via Manager

### Test Image Generation

1. Load a simple test image as reference
2. Enter basic prompt: "beautiful woman, portrait, professional photography"
3. Click "Queue Prompt"
4. Verify image generates successfully

## Step 7: Setup Automation

### Install Python Dependencies

```bash
cd /workspace/ComfyUI

pip install requests websocket-client

# Verify
python -c "import requests; import websocket; print('OK')"
```

### Test Automation Script

```bash
cd "## Super Factory - Open Code ##"

# Create test persona
cp templates/persona_template.json input/personas/test_char.json

# Edit test_char.json with basic info
nano input/personas/test_char.json

# Test connection (ComfyUI must be running)
python scripts/batch_generator.py --persona input/personas/test_char.json --lane sfw --count 1
```

## Step 8: Production Setup

### Create Start Script

```bash
cat > /workspace/start_comfyui.sh << 'EOF'
#!/bin/bash
cd /workspace/ComfyUI
python main.py --listen 0.0.0.0 --port 8188 --highvram
EOF

chmod +x /workspace/start_comfyui.sh
```

### Persistent Storage (Optional)

If using Network Volume:

```bash
# Create symlinks for models to persist
ln -s /workspace/network-volume/models /workspace/ComfyUI/models
ln -s /workspace/network-volume/output /workspace/ComfyUI/\#\#\ Super\ Factory\ -\ Open\ Code\ \#\#/output
```

## Troubleshooting

### Issue: Models Not Found

```bash
# Check model paths
ls -la /workspace/ComfyUI/models/checkpoints/
ls -la /workspace/ComfyUI/models/ipadapter/

# Verify file sizes (should be GBs, not bytes)
du -sh /workspace/ComfyUI/models/checkpoints/*
```

### Issue: CUDA Out of Memory

```bash
# Monitor GPU
nvidia-smi

# Reduce batch size in workflow
# Or use Turbo pipeline instead of Base
```

### Issue: Custom Nodes Not Loading

```bash
# Check for import errors
cd /workspace/ComfyUI
grep -r "ImportError" custom_nodes/*.log

# Reinstall problematic nodes
cd custom_nodes/<node-name>
pip install -r requirements.txt
```

### Issue: Port Not Accessible

```bash
# Check firewall
ufw status

# Open port 8188
ufw allow 8188

# Check ComfyUI is listening
netstat -tlnp | grep 8188
```

## Quick Reference

### Start ComfyUI
```bash
/workspace/start_comfyui.sh
```

### Stop ComfyUI
```bash
# Ctrl+C in terminal
# Or kill process
pkill -f "python main.py"
```

### Check GPU Usage
```bash
nvidia-smi
watch -n 1 nvidia-smi
```

### Check Disk Space
```bash
df -h
du -sh /workspace/ComfyUI/*
```

## Next Steps

1. See `docs/USAGE.md` for generation workflow
2. Create your first character persona
3. Generate test batch
4. Scale to full production

## Support

- ComfyUI Issues: https://github.com/comfyanonymous/ComfyUI/issues
- RunPod Docs: https://docs.runpod.io/
- Custom Nodes: Check individual GitHub repos