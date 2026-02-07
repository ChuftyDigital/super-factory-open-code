#!/bin/bash
# Download missing models with correct URLs

echo "Downloading missing models..."

# Download 4x ClearReality
echo "[1/2] Downloading 4x ClearReality..."
cd /workspace/runpod-slim/ComfyUI/models/upscale_models
rm -f 4x-ClearRealityV1.pth
curl -L -o 4x-ClearRealityV1.pth "https://huggingface.co/LS110824/upscale/resolve/main/4x-ClearRealityV1.pth"
if [ -f "4x-ClearRealityV1.pth" ]; then
    size=$(ls -lh 4x-ClearRealityV1.pth | awk '{ print $5 }')
    echo "  ✓ Downloaded: $size"
else
    echo "  ✗ Failed to download"
fi

# Download SAM Model  
echo "[2/2] Downloading SAM Model..."
cd /workspace/runpod-slim/ComfyUI/models/sams
rm -f sam_vit_b_01ec64.pth
curl -L -o sam_vit_b_01ec64.pth "https://huggingface.co/fofr/comfyui/resolve/main/sams/sam_vit_b_01ec64.pth"
if [ -f "sam_vit_b_01ec64.pth" ]; then
    size=$(ls -lh sam_vit_b_01ec64.pth | awk '{ print $5 }')
    echo "  ✓ Downloaded: $size"
else
    echo "  ✗ Failed to download"
fi

echo ""
echo "Done! Run verification to check status."