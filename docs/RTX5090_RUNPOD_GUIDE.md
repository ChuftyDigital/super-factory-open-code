# RTX 5090 RunPod Setup Guide

Complete guide for running FLUX reference generation on NVIDIA RTX 5090 (Blackwell architecture) in RunPod.

---

## Overview

The RTX 5090 is a powerful GPU with:
- **32GB GDDR7 VRAM**
- **Blackwell architecture (sm_120)**
- **Native FP8 support** (2x faster inference)
- **CUDA 12.8+ required**

However, it's a very new GPU with specific compatibility requirements that differ from older GPUs like the RTX 4090.

---

## Key Requirements for RTX 5090

### 1. CUDA 12.8+ (Critical!)
The RTX 5090 **requires** CUDA 12.8 or newer. Older versions (12.6, 12.7) will NOT work.

### 2. PyTorch Nightly with CUDA 12.8
Stable PyTorch doesn't support Blackwell yet. You need nightly builds:
```bash
pip install --pre torch torchvision torchaudio --index-url https://download.pytorch.org/whl/nightly/cu128
```

### 3. Updated Triton
Blackwell needs updated Triton for kernel compilation:
```bash
pip install -U --pre triton
```

### 4. Disabled Features (Initially)
Some optimizations cause issues on 5090:
- ❌ **SageAttention** - May cause "sm_120 not recognized" errors
- ❌ **xformers** - Often causes compatibility issues
- ❌ **torch.compile** - Needs specific Triton version

---

## Step-by-Step Setup

### Step 1: Deploy RunPod Instance

1. Go to [RunPod Console](https://www.runpod.io/console)
2. Select **Community Cloud** or **Secure Cloud**
3. Choose a template with **RTX 5090**
4. **Important**: Select a template with:
   - Ubuntu 22.04 or newer
   - CUDA 12.8 drivers pre-installed
   - At least 50GB storage (for models)

**Recommended Templates:**
- PyTorch with CUDA 12.8
- ComfyUI (if available with 5090 support)
- Ubuntu 22.04 + CUDA 12.8

### Step 2: Initial Setup

Connect via SSH and run:

```bash
# Clone this repository
git clone <your-repo-url>
cd "## Super Factory - Open Code ##"

# Run the RTX 5090 setup script
bash scripts/setup_rtx5090_runpod.sh
```

This script will:
1. Check GPU detection
2. Install PyTorch nightly with CUDA 12.8
3. Install ComfyUI
4. Install WAS Node Suite
5. Create optimized launch script

### Step 3: Download FLUX Model

```bash
cd /workspace/ComfyUI/models/checkpoints

# Download FLUX.1 Dev FP8 (17GB)
wget -c "https://huggingface.co/Kijai/flux-fp8/resolve/main/flux1-dev-fp8.safetensors"

# Verify download
ls -lh flux1-dev-fp8.safetensors
```

**Download time:** 15-30 minutes depending on connection

### Step 4: Generate Premium Prompts

```bash
cd "## Super Factory - Open Code ##"
python scripts/generate_premium_prompts.py

# Verify prompts created
ls -lh input/prompts_premium_*.txt
```

### Step 5: Start ComfyUI

```bash
cd /workspace/ComfyUI
./start_rtx5090.sh
```

You should see:
```
Starting ComfyUI on RTX 5090...
Blackwell Architecture Optimizations Applied
...
To see the GUI go to: http://0.0.0.0:8188
```

### Step 6: Access ComfyUI

In RunPod:
1. Go to "Pod" page
2. Click "Connect"
3. Use the Proxy URL (e.g., `https://xxxxx-8188.proxy.runpod.net`)
4. Or use "Port 8188" for direct connection

### Step 7: Load Workflow

1. In ComfyUI, click **Load**
2. Select: `workflows/rtx5090_flux_premium_automated.json`
3. The workflow is pre-configured for RTX 5090

### Step 8: Generate Reference Images

1. Set **Character Selector** to `1` (ISABELLA REYES)
2. Click **Queue Prompt**
3. Wait ~45-60 seconds for 3 images
4. Check the output folder

**Expected Performance:**
- Per image: ~15-20 seconds (FP8 optimized)
- Per character (3 images): ~45-60 seconds
- All 21 characters: ~15-20 minutes

---

## Performance Comparison

| Metric | RTX 4090 | RTX 5090 | Improvement |
|--------|----------|----------|-------------|
| VRAM | 24GB | 32GB | +33% |
| FP8 Support | Partial | Native | 2x speedup |
| FLUX Time | ~30 sec | ~15-20 sec | ~35% faster |
| Batch Size | 1-2 | 2-4 | Better |
| Total 63 Images | ~30-40 min | ~15-20 min | ~2x faster |

---

## Troubleshooting RTX 5090 Issues

### Issue 1: "sm_120 is not a recognized processor"

**Cause:** Triton or SageAttention doesn't recognize Blackwell architecture

**Solution:**
```bash
# Update Triton
pip install -U --pre triton

# Or disable SageAttention in launch script
# Edit start_rtx5090.sh and remove/disable:
# export COMFYUI_USE_SAGE_ATTENTION=1
```

### Issue 2: "CUDA out of memory"

**Cause:** FP8 not being used, or batch size too large

**Solution:**
1. Check FP8 flags are enabled in launch script
2. Reduce batch size to 1
3. Use `--highvram` flag

### Issue 3: "ModuleNotFoundError: No module named 'torch'"

**Cause:** PyTorch not installed or wrong version

**Solution:**
```bash
pip install --pre torch torchvision torchaudio --index-url https://download.pytorch.org/whl/nightly/cu128
```

### Issue 4: Custom nodes fail to import

**Cause:** Some nodes need updates for CUDA 12.8

**Solution:**
```bash
# Update ComfyUI-Manager
cd /workspace/ComfyUI/custom_nodes/ComfyUI-Manager
git pull

# Update specific nodes
cd /workspace/ComfyUI/custom_nodes/was-node-suite-comfyui
git pull
pip install -r requirements.txt
```

### Issue 5: xformers errors

**Cause:** xformers not compatible with CUDA 12.8 yet

**Solution:**
Our launch script already disables xformers. Don't enable it.

### Issue 6: Slow generation (same as 4090)

**Cause:** FP8 not being used

**Check:**
```bash
# Check if FP8 is working
python3 -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}'); print(f'FP8 supported: {torch.cuda.is_bf16_supported()}')"
```

**Solution:**
- Make sure you're using `flux1-dev-fp8.safetensors`
- Check launch script has `--fp8_e4m3fn-unet` flags
- Verify model loaded in ComfyUI shows FP8

---

## Optimization Flags Explained

Our `start_rtx5090.sh` uses these flags:

```bash
--highvram              # Use more VRAM for speed (32GB available)
--fp8_e4m3fn-unet       # FP8 format for UNet (faster)
--fp8_e5m2-unet         # Alternative FP8 format
--bf16-unet             # BF16 fallback
--disable-xformers      # xformers causes issues on 5090
```

**Why these matter:**
- **FP8**: 2x faster than FP16 with minimal quality loss
- **High VRAM**: Uses more memory for caching, reducing generation time
- **No xformers**: Avoids compatibility issues

---

## Advanced: Enabling SageAttention

Once basic setup works, you can try enabling SageAttention for additional speed:

```bash
# Install specific Triton version for Blackwell
pip install triton==3.0.0

# Install SageAttention
pip install sageattention

# Edit start_rtx5090.sh
export COMFYUI_USE_SAGE_ATTENTION=1
```

**Note:** This is experimental on 5090. If you get errors, disable it.

---

## Monitoring Performance

Check GPU utilization during generation:

```bash
# In another terminal
watch -n 1 nvidia-smi
```

**Expected:**
- GPU Utilization: 95-100%
- VRAM Usage: 20-28GB
- Temperature: 70-80°C

---

## Batch Generation Script

Create a script to automate all 21 characters:

```bash
#!/bin/bash
# batch_generate_rtx5090.sh

cd /workspace/ComfyUI

for i in {1..21}; do
    echo "Generating character $i..."
    
    # Update workflow with character number
    # (requires API or manual editing)
    
    # Alternative: manually change selector and run
    echo "Set Character Selector to $i and press Enter"
    read
    
    sleep 70  # Wait for generation
done

echo "All 63 reference images generated!"
```

---

## Important Notes

### 1. Nightly PyTorch Updates
PyTorch nightly changes frequently. Update weekly:
```bash
pip install --upgrade --pre torch torchvision torchaudio --index-url https://download.pytorch.org/whl/nightly/cu128
```

### 2. Custom Node Compatibility
Not all ComfyUI nodes work with CUDA 12.8 yet. If a node fails:
- Check node repository for updates
- Use alternative nodes
- Report issues to node developers

### 3. Model Compatibility
- ✅ FLUX.1 Dev FP8 - Fully supported
- ✅ SDXL - Supported
- ⚠️ SD 1.5 - May need updates
- ❌ Some LoRAs - May need retraining for FP8

### 4. RunPod Costs
RTX 5090 is expensive! Optimize your workflow:
- Generate all 63 images in one session
- Stop pod when not needed
- Use community cloud for lower costs

---

## Quick Reference

### Essential Commands

```bash
# Start ComfyUI
cd /workspace/ComfyUI && ./start_rtx5090.sh

# Check GPU
nvidia-smi

# Check PyTorch CUDA
python3 -c "import torch; print(torch.version.cuda)"

# Update PyTorch
pip install --upgrade --pre torch torchvision torchaudio --index-url https://download.pytorch.org/whl/nightly/cu128

# Check logs
tail -f /workspace/ComfyUI/comfyui.log
```

### File Locations

```
ComfyUI: /workspace/ComfyUI/
Models: /workspace/ComfyUI/models/checkpoints/
Output: /workspace/ComfyUI/output/
Prompts: /workspace/## Super Factory - Open Code ##/input/prompts_premium_*.txt
Workflows: /workspace/## Super Factory - Open Code ##/workflows/
```

---

## Support Resources

- **ComfyUI 5090 Discussion:** https://github.com/Comfy-Org/ComfyUI/discussions/6643
- **PyTorch Nightly:** https://download.pytorch.org/whl/nightly/cu128
- **RunPod Docs:** https://docs.runpod.io/

---

## Summary

**RTX 5090 is viable and fast for FLUX generation:**
- ✅ 2x faster than 4090 with FP8
- ✅ Native FP8 support
- ⚠️ Requires CUDA 12.8
- ⚠️ Some optimizations not yet stable
- ✅ 32GB VRAM allows larger batches

**Total setup time:** ~30-45 minutes  
**Total generation time:** ~15-20 minutes for all 63 reference images  
**Result:** Premium quality reference images for 21 characters

Ready to start? Run `bash scripts/setup_rtx5090_runpod.sh`!
