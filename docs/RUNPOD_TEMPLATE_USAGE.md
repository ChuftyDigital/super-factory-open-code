# RunPod Template Usage Guide

## 📦 Template Location

**File:** `runpod-template-rtx5090.json`

This template can be imported into RunPod for one-click deployment of the RTX 5090 FLUX Reference Generator.

---

## 🚀 Deployment Methods

### Method 1: Import via RunPod Web UI (Recommended)

1. **Log in to RunPod**
   - Go to https://www.runpod.io/console
   - Sign in to your account

2. **Navigate to Templates**
   - Click "Templates" in the left sidebar
   - Click "Create Template" or "Import Template"

3. **Import the JSON**
   - Copy the contents of `runpod-template-rtx5090.json`
   - Paste into the template import field
   - Or upload the file directly

4. **Customize (Optional)**
   - Change the name if desired
   - Adjust GPU type (keep RTX 5090 for best performance)
   - Modify storage size if needed (default: 100GB)

5. **Save Template**
   - Click "Save Template"
   - Template is now available in your template list

6. **Deploy**
   - Click "Deploy" on the template
   - Select "Community Cloud" or "Secure Cloud"
   - Choose an RTX 5090 GPU
   - Click "Deploy"

7. **Wait for Setup**
   - Pod will take 5-10 minutes to initialize
   - PyTorch with CUDA 12.8 will be installed automatically
   - ComfyUI will be set up
   - All dependencies installed

8. **Access Your Pod**
   - Go to "Pods" in left sidebar
   - Click "Connect" on your new pod
   - Use Port 8188 for ComfyUI

---

### Method 2: Use CLI (runpodctl)

1. **Install runpodctl**
   ```bash
   wget -qO- https://runpod.io/install-runpodctl.sh | bash
   ```

2. **Configure runpodctl**
   ```bash
   runpodctl config --apiKey YOUR_API_KEY
   ```
   Get your API key from: https://www.runpod.io/console/user/settings

3. **Deploy from Template**
   ```bash
   runpodctl create pod \
     --name "super-factory-rtx5090" \
     --gpu-type "RTX 5090" \
     --image "nvcr.io/nvidia/pytorch:25.01-py3" \
     --ports "8188:8188" \
     --volume-size 100 \
     --container-disk-size 50 \
     --env "CUDA_VERSION=12.8" \
     --env "PYTORCH_VERSION=nightly-cu128"
   ```

4. **Or use the deployment script**
   ```bash
   cd "## Super Factory - Open Code ##"
   bash scripts/deploy_runpod_rtx5090.sh
   ```

---

### Method 3: Manual Configuration

If you prefer to configure manually:

1. **Create New Pod**
   - Go to https://www.runpod.io/console/pods
   - Click "Deploy"

2. **Select GPU**
   - Filter by: RTX 5090
   - Select any RTX 5090 instance

3. **Select Template**
   - Choose "PyTorch"
   - Version: 2.5.1 or newer with CUDA 12.8
   - Or use: `nvcr.io/nvidia/pytorch:25.01-py3`

4. **Configure Settings**
   - Container Disk: 50 GB
   - Volume Size: 100 GB
   - Ports: 8188 (HTTP), 22 (SSH)

5. **Environment Variables**
   ```
   CUDA_VERSION=12.8
   PYTORCH_VERSION=nightly-cu128
   PYTHON_VERSION=3.10
   PYTORCH_CUDA_ALLOC_CONF=max_split_size_mb:512
   ```

6. **Startup Commands**
   ```bash
   # Copy and paste the startup script from the JSON template
   # (Found in the "startupScript.script" field)
   ```

7. **Deploy**
   - Click "Deploy"
   - Wait for pod to be ready

---

## 🎯 After Deployment

### Step 1: Download FLUX Model

Connect via SSH or use RunPod's web terminal:

```bash
cd /workspace/ComfyUI/models/checkpoints
wget -c "https://huggingface.co/Kijai/flux-fp8/resolve/main/flux1-dev-fp8.safetensors"
```

**Size:** ~17 GB  
**Time:** 15-30 minutes

### Step 2: Generate Premium Prompts

```bash
cd /workspace/super-factory-open-code
python3 scripts/generate_premium_prompts.py
```

### Step 3: Start ComfyUI

```bash
cd /workspace/ComfyUI
./start_rtx5090.sh
```

### Step 4: Load Workflow

1. Open ComfyUI URL (from RunPod "Connect" button)
2. Click **Load**
3. Navigate to: `/workspace/super-factory-open-code/workflows/`
4. Select: `rtx5090_flux_premium_automated.json`

### Step 5: Generate!

- Set **Character Selector** to 1-21
- Click **Queue Prompt**
- Each character: ~45-60 seconds

---

## 🔧 Template Configuration Reference

### Container Image
```
nvcr.io/nvidia/pytorch:25.01-py3
```
- Pre-configured PyTorch environment
- CUDA 12.8 drivers included
- NVIDIA optimized for AI/ML

### Environment Variables

| Variable | Value | Purpose |
|----------|-------|---------|
| `CUDA_VERSION` | `12.8` | Ensures CUDA 12.8 compatibility |
| `PYTORCH_VERSION` | `nightly-cu128` | Uses PyTorch nightly for Blackwell |
| `PYTHON_VERSION` | `3.10` | Python version |
| `PYTORCH_CUDA_ALLOC_CONF` | `max_split_size_mb:512` | Optimizes VRAM allocation |

### GPU Requirements
- **Type:** NVIDIA RTX 5090
- **VRAM:** 32 GB GDDR7
- **Architecture:** Blackwell (sm_120)
- **CUDA:** 12.8+ required

### Storage
- **Container Disk:** 50 GB (for OS and software)
- **Volume Size:** 100 GB (for models and outputs)
- **Total:** 150 GB available

### Ports
- **8188:** ComfyUI Web Interface (HTTP)
- **22:** SSH Access (optional)

---

## 💰 Cost Estimation

### Community Cloud (RTX 5090)
- **Rate:** ~$1.99-$2.99/hour
- **Setup Time:** ~10 minutes
- **Generation Time:** ~20 minutes (all 63 images)
- **Total Cost:** ~$1.00-$1.50 per full run

### Secure Cloud (RTX 5090)
- **Rate:** ~$2.99-$3.99/hour
- **Total Cost:** ~$1.50-$2.00 per full run

**Tip:** Stop the pod when not in use to save costs!

---

## ⚠️ Troubleshooting Template Issues

### Issue: Template import fails
**Solution:** 
- Check JSON syntax is valid
- Ensure all required fields are present
- Try Method 2 (CLI) instead

### Issue: GPU not available
**Solution:**
- RTX 5090 availability varies by region
- Try different data centers
- Check "Community Cloud" vs "Secure Cloud"

### Issue: CUDA 12.8 not found
**Solution:**
- The startup script installs it automatically
- If failed, SSH in and run:
  ```bash
  bash /workspace/super-factory-open-code/scripts/setup_rtx5090_runpod.sh
  ```

### Issue: Out of disk space
**Solution:**
- Increase volume size in template (default: 100GB)
- Or delete unnecessary files:
  ```bash
  rm -rf /workspace/ComfyUI/models/checkpoints/*.tmp
  ```

### Issue: Port 8188 not accessible
**Solution:**
- Check port is exposed in template
- Use RunPod's "Connect" button
- Or forward port via SSH

---

## 📝 Template JSON Structure

```json
{
  "id": "unique-template-id",
  "name": "Template Name",
  "description": "Description shown in UI",
  "container": {
    "image": "docker-image:tag",
    "env": [...],
    "ports": [...]
  },
  "startupScript": {
    "type": "bash",
    "script": "setup commands..."
  }
}
```

**Key Fields:**
- `container.image`: Base Docker image
- `startupScript.script`: Commands run on first boot
- `storage`: Disk space allocation
- `gpu`: GPU requirements

---

## 🎨 Customizing the Template

### Change GPU Type
Edit the template JSON:
```json
"gpu": {
  "type": "NVIDIA RTX 4090",  // Change to 4090
  ...
}
```

### Add More Storage
```json
"storage": {
  "containerDisk": 50,
  "volumeSize": 200  // Increase from 100GB
}
```

### Add Environment Variables
```json
"env": [
  ...
  {
    "key": "MY_CUSTOM_VAR",
    "value": "my-value"
  }
]
```

### Modify Startup Script
Edit the `startupScript.script` field with your custom commands.

---

## 📚 Additional Resources

- **RunPod Docs:** https://docs.runpod.io/
- **RunPod Templates:** https://www.runpod.io/console/templates
- **ComfyUI 5090 Discussion:** https://github.com/Comfy-Org/ComfyUI/discussions/6643
- **PyTorch Nightly:** https://download.pytorch.org/whl/nightly/cu128

---

## ✅ Quick Checklist

Before deploying:
- [ ] RunPod account with payment method
- [ ] API key (for CLI method)
- [ ] Template JSON file downloaded
- [ ] Enough credits for deployment

After deployment:
- [ ] Download FLUX model (17GB)
- [ ] Generate premium prompts
- [ ] Start ComfyUI
- [ ] Load workflow
- [ ] Test with character 1
- [ ] Generate all 63 images
- [ ] Stop pod when done

---

## 🆘 Getting Help

If you encounter issues:

1. **Check RunPod Status:** https://status.runpod.io/
2. **Review Logs:** Click "Logs" on your pod
3. **Check GPU:** Run `nvidia-smi` in terminal
4. **Verify PyTorch:** Run `python3 -c "import torch; print(torch.version.cuda)"`
5. **ComfyUI Issues:** Check https://github.com/Comfy-Org/ComfyUI/issues

---

**Ready to deploy? Import `runpod-template-rtx5090.json` and start generating!**
