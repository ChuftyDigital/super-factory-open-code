# Model Requirements

Complete list of required models for the Character Generation System.

## Core Diffusion Models

### Required

| Model | Size | Purpose | Download URL |
|-------|------|---------|--------------|
| **z_image_base.safetensors** | ~6GB | Primary quality model | https://huggingface.co/Comfy-Org/z_image_Base |
| **z_image_turbo.safetensors** | ~6GB | Fast generation model | https://huggingface.co/Comfy-Org/z_image_Turbo |

### Alternative/Optional

| Model | Size | Purpose | Notes |
|-------|------|---------|-------|
| sd_xl_base_1.0.safetensors | ~6GB | SDXL fallback | If Z-Image unavailable |
| flux1-dev-fp8.safetensors | ~17GB | Flux alternative | Higher quality, slower |

## CLIP Models

### Required

| Model | Size | Purpose | Download URL |
|-------|------|---------|--------------|
| **CLIP-ViT-H-14-laion2B-s32B-b79K.safetensors** | ~2GB | CLIP Vision encoder | https://huggingface.co/h94/IP-Adapter |
| **text_encoder/pytorch_model.bin** | ~1.5GB | Text encoder | Included with Z-Image |

## IPAdapter Models

### Required

| Model | Size | Purpose | Download URL |
|-------|------|---------|--------------|
| **ip-adapter-plus_sd15.bin** | ~400MB | Face consistency SD1.5 | https://huggingface.co/h94/IP-Adapter |
| **ip-adapter-plus_sdxl_vit-h.bin** | ~700MB | Face consistency SDXL | https://huggingface.co/h94/IP-Adapter |
| **ip-adapter-full-face_sd15.bin** | ~800MB | Full face transfer | Optional enhancement |

## InstantID Models

### Required

| Model | Size | Purpose | Download URL |
|-------|------|---------|--------------|
| **ip-adapter.bin** | ~400MB | InstantID adapter | https://huggingface.co/InstantX/InstantID |
| **diffusion_pytorch_model.safetensors** | ~1.2GB | InstantID ControlNet | https://huggingface.co/InstantX/InstantID |

### Face Analysis Model

| Model | Size | Purpose | Download URL |
|-------|------|---------|--------------|
| **antelopev2** | ~100MB | Face embedding | Auto-downloaded by InsightFace |

## ControlNet Models

### Required

| Model | Size | Purpose | Download URL |
|-------|------|---------|--------------|
| **control_v11p_sd15_openpose.pth** | ~1.2GB | Pose control | https://huggingface.co/lllyasviel/ControlNet-v1-1 |
| **control_v11f1p_sd15_depth.pth** | ~1.2GB | Depth control | Optional |

## Upscale Models

### Required

| Model | Size | Purpose | Download URL |
|-------|------|---------|--------------|
| **4x-ClearRealityV1.pth** | ~60MB | 4x upscaling | https://huggingface.co/uwg/upscaler |

### Optional Enhancements

| Model | Size | Purpose | Notes |
|-------|------|---------|-------|
| 4x-AnimeSharp.pth | ~60MB | Anime/clean upscaling | Alternative style |
| 4x-UltraSharp.pth | ~60MB | Sharp upscaling | Higher sharpness |
| 4x-UniScaleV2.pth | ~60MB | Balanced upscaling | Good general purpose |

## Face Detection Models

### Required

| Model | Size | Purpose | Download URL |
|-------|------|---------|--------------|
| **face_yolov8m.pt** | ~50MB | Face detection (YOLO) | https://huggingface.co/Bingsu/adetailer |
| **sam_vit_b_01ec64.pth** | ~375MB | SAM segmentation | https://huggingface.co/daswerth/sd-webui-segment-anything |

### Optional

| Model | Size | Purpose | Notes |
|-------|------|---------|-------|
| face_yolov8n.pt | ~6MB | Fast face detection | Lighter version |
| hand_yolov8n.pt | ~6MB | Hand detection | For hand detailer |

## VAE Models

### Included
Z-Image models include their own VAE, no separate download needed.

### Optional

| Model | Size | Purpose | Notes |
|-------|------|---------|-------|
| vae-ft-mse-840000-ema-pruned.safetensors | ~300MB | SD1.5 VAE | If using SD1.5 models |
| sdxl_vae.safetensors | ~300MB | SDXL VAE | If using SDXL models |

## LoRA Models (Optional)

Style and enhancement LoRAs for specific looks:

| Model | Size | Purpose | Trigger Words |
|-------|------|---------|---------------|
| detail_slider.safetensors | ~50MB | Add detail | "detail" |
| add_detail.safetensors | ~50MB | Enhance details | "detail" |
| filmgrainer.safetensors | ~50MB | Film grain | "film grain" |
| natural_skin.safetensors | ~50MB | Skin texture | "natural skin" |

## Model Directory Structure

```
/workspace/ComfyUI/models/
├── checkpoints/
│   ├── z_image_base.safetensors          [REQUIRED]
│   ├── z_image_turbo.safetensors         [REQUIRED]
│   └── (other models)
├── clip/
│   └── (Z-Image includes text encoder)
├── clip_vision/
│   └── CLIP-ViT-H-14-laion2B-s32B-b79K.safetensors  [REQUIRED]
├── controlnet/
│   ├── control_v11p_sd15_openpose.pth    [REQUIRED]
│   ├── control_v11f1p_sd15_depth.pth     [OPTIONAL]
│   └── diffusion_pytorch_model.safetensors  [REQUIRED - InstantID]
├── ipadapter/
│   ├── ip-adapter-plus_sd15.bin          [REQUIRED]
│   ├── ip-adapter-plus_sdxl_vit-h.bin    [REQUIRED]
│   └── ip-adapter-full-face_sd15.bin     [OPTIONAL]
├── instantid/
│   └── ip-adapter.bin                    [REQUIRED]
├── upscale_models/
│   ├── 4x-ClearRealityV1.pth             [REQUIRED]
│   └── (optional upscalers)
├── ultralytics/
│   └── bbox/
│       └── face_yolov8m.pt               [REQUIRED]
└── sams/
    └── sam_vit_b_01ec64.pth              [REQUIRED]
```

## Total Storage Requirements

### Minimum (Required Only)
- Models: ~18GB
- Generated Images: ~500GB (16,000 images)
- **Total: ~520GB**

### Recommended (With Options)
- Models: ~25GB
- Generated Images: ~500GB
- Backups/Cache: ~50GB
- **Total: ~575GB**

## Download Commands

### Quick Download Script

```bash
cd /workspace/ComfyUI/models

# Core Models
wget https://huggingface.co/Comfy-Org/z_image_Base/resolve/main/z_image_base.safetensors -P checkpoints/
wget https://huggingface.co/Comfy-Org/z_image_Turbo/resolve/main/z_image_turbo.safetensors -P checkpoints/

# CLIP Vision
wget https://huggingface.co/h94/IP-Adapter/resolve/main/models/image_encoder/model.safetensors -P clip_vision/CLIP-ViT-H-14-laion2B-s32B-b79K.safetensors

# IPAdapter
wget https://huggingface.co/h94/IP-Adapter/resolve/main/models/ip-adapter-plus_sd15.bin -P ipadapter/
wget https://huggingface.co/h94/IP-Adapter/resolve/main/models/ip-adapter-plus_sdxl_vit-h.bin -P ipadapter/

# InstantID
wget https://huggingface.co/InstantX/InstantID/resolve/main/ip-adapter.bin -P instantid/
wget https://huggingface.co/InstantX/InstantID/resolve/main/ControlNetModel/diffusion_pytorch_model.safetensors -P controlnet/

# ControlNet
wget https://huggingface.co/lllyasviel/ControlNet-v1-1/resolve/main/control_v11p_sd15_openpose.pth -P controlnet/

# Upscale
wget https://huggingface.co/uwg/upscaler/resolve/main/ESRGAN/4x-ClearRealityV1.pth -P upscale_models/

# Face Detection
wget https://huggingface.co/Bingsu/adetailer/resolve/main/face_yolov8m.pt -P ultralytics/bbox/

# SAM
wget https://huggingface.co/daswerth/sd-webui-segment-anything/resolve/main/sam_vit_b_01ec64.pth -P sams/
```

### Hugging Face CLI Method

```bash
# Install CLI
pip install huggingface-hub

# Download entire repos
huggingface-cli download Comfy-Org/z_image_Base --local-dir checkpoints/Comfy-Org_z_image_Base
huggingface-cli download Comfy-Org/z_image_Turbo --local-dir checkpoints/Comfy-Org_z_image_Turbo
```

## Model Version Compatibility

### Tested Versions

| Component | Version | Status |
|-----------|---------|--------|
| ComfyUI | v0.3.x | ✓ Tested |
| Z-Image Base | Latest | ✓ Tested |
| Z-Image Turbo | Latest | ✓ Tested |
| IPAdapter Plus | v2.0+ | ✓ Tested |
| InstantID | v1.0+ | ✓ Tested |
| ControlNet | v1.1 | ✓ Tested |

### Update Check

```bash
# Check ComfyUI version
cd /workspace/ComfyUI
git log --oneline -1

# Update ComfyUI
git pull

# Update custom nodes
cd custom_nodes
for dir in */; do
  cd "$dir"
  git pull 2>/dev/null || true
  cd ..
done
```

## Troubleshooting Model Issues

### "Model not found" Errors

```bash
# Verify model exists
ls -lh /workspace/ComfyUI/models/checkpoints/

# Check file size (should be GBs)
du -sh /workspace/ComfyUI/models/checkpoints/*.safetensors

# Re-download if corrupted
rm /workspace/ComfyUI/models/checkpoints/corrupted_model.safetensors
wget [url] -P /workspace/ComfyUI/models/checkpoints/
```

### "CUDA out of memory"

```bash
# Check model VRAM requirements
# Z-Image Base: ~8GB
# Z-Image Turbo: ~6GB
# Flux: ~16GB

# Monitor usage
nvidia-smi
watch -n 1 nvidia-smi
```

### Incompatible model versions

```bash
# Check ComfyUI console for errors
# Update nodes: ComfyUI Manager → Install Missing Custom Nodes
# Update models: Re-download latest versions
```

## License Notes

- **Z-Image**: Apache 2.0 License (Commercial use OK)
- **IP-Adapter**: Apache 2.0 License (Commercial use OK)
- **InstantID**: Apache 2.0 License (Commercial use OK)
- **ControlNet**: Apache 2.0 License (Commercial use OK)

Always verify current licenses before commercial use.