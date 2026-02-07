# Super Factory - FLUX Reference Generator (RTX 5090)

Complete AI Model Character Generation System optimized for NVIDIA RTX 5090 with Blackwell architecture support.

## 🚀 What's Included

- **FLUX.1 Dev FP8** - State-of-the-art image generation with native FP8 support
- **Premium Prompt System** - Cinema-grade prompts (500+ words each) for photorealistic results
- **Full Automation** - WAS Node Suite integration for batch processing
- **RTX 5090 Optimized** - CUDA 12.8, Blackwell architecture, 2x faster than RTX 4090
- **21 Characters** - Complete character library with detailed personas
- **63 Reference Images** - 3 angles per character (front, angle, natural)

## 📋 System Requirements

- **GPU:** NVIDIA RTX 5090 (32GB GDDR7)
- **CUDA:** 12.8+ (pre-installed)
- **VRAM:** ~24GB during generation
- **Storage:** 150GB (50GB container + 100GB volume)
- **Time:** ~20 minutes for all 63 images

## 🎯 Performance

| Metric | RTX 5090 | RTX 4090 | Improvement |
|--------|----------|----------|-------------|
| Per Image | ~15-20 sec | ~30 sec | 2x faster |
| Per Character | ~45-60 sec | ~90 sec | 2x faster |
| All 63 Images | ~15-20 min | ~35-40 min | 2x faster |
| VRAM Usage | ~24GB | ~20GB | More capacity |

## 🛠️ Auto-Setup Process

This template automatically:

1. ✅ Installs PyTorch nightly with CUDA 12.8
2. ✅ Clones ComfyUI and configures for Blackwell
3. ✅ Installs WAS Node Suite for automation
4. ✅ Sets up Triton for RTX 5090 compatibility
5. ✅ Creates optimized launch scripts
6. ✅ Configures FP8 native support

**Setup Time:** ~10 minutes (fully automated)

## 📝 Quick Start Guide

### Step 1: Download FLUX Model (17GB)

```bash
cd /workspace/ComfyUI/models/checkpoints
wget -c "https://huggingface.co/Kijai/flux-fp8/resolve/main/flux1-dev-fp8.safetensors"
```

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

1. Open ComfyUI at `http://your-pod-ip:8188`
2. Click **Load**
3. Select: `rtx5090_flux_premium_automated.json`

### Step 5: Generate Reference Images

- Set **Character Selector** to 1-21
- Click **Queue Prompt**
- Each character generates 3 images in ~45-60 seconds

## 🎨 Premium Prompt Features

Each prompt includes:
- **Detailed physical descriptions** - Hair, eyes, skin, build
- **Professional lighting specs** - Rembrandt, studio, natural window
- **Camera settings** - Sony A7R IV, Zeiss 85mm f/1.8 at f/2.0
- **Technical specs** - ISO 100, 1/160s, 5600K color temp
- **Composition guidelines** - Rule of thirds, framing, posing
- **Quality requirements** - Natural skin texture, photorealistic 8K

**Prompt Length:** ~500 words (vs 50 in basic prompts)

## ⚙️ RTX 5090 Optimizations

### Enabled:
- ✅ **Native FP8** - 2x speedup with minimal quality loss
- ✅ **CUDA 12.8** - Required for Blackwell architecture
- ✅ **High VRAM Mode** - Optimized for 32GB
- ✅ **Updated Triton** - Blackwell kernel support

### Disabled (Compatibility):
- ❌ **SageAttention** - Causes "sm_120" errors on 5090
- ❌ **xformers** - Incompatible with CUDA 12.8
- ❌ **torch.compile** - Needs specific Triton version

## 📂 File Structure

```
/workspace/
├── ComfyUI/                          # ComfyUI installation
│   ├── models/checkpoints/           # FLUX model (17GB)
│   ├── custom_nodes/                 # WAS Node Suite, Manager
│   ├── output/                       # Generated images
│   └── start_rtx5090.sh             # Optimized launch script
│
└── super-factory-open-code/          # Project files
    ├── input/
    │   ├── personas/                 # 21 character JSON files
    │   ├── prompts_premium_*.txt     # Premium prompts
    │   └── reference_images/         # Generated references
    │
    ├── workflows/
    │   └── rtx5090_flux_premium_automated.json
    │
    ├── scripts/
    │   ├── generate_premium_prompts.py
    │   ├── setup_rtx5090_runpod.sh
    │   └── install_was_nodes.sh
    │
    └── docs/
        ├── RTX5090_RUNPOD_GUIDE.md
        ├── PREMIUM_PROMPT_GUIDE.md
        └── RUNPOD_TEMPLATE_USAGE.md
```

## 🖼️ Generated Images

**Output Format:**
- `char_001_face_01.png` - Front-facing portrait
- `char_001_face_02.png` - Three-quarter angle
- `char_001_face_03.png` - Natural expression

**Quality:**
- Resolution: 1024x1024
- Format: PNG
- Style: Photorealistic 8K
- Lighting: Professional studio quality

## 🔧 Troubleshooting

### "sm_120 is not a recognized processor"
**Solution:** SageAttention is disabled in this template. Already handled.

### CUDA Out of Memory
**Solution:** FP8 is enabled. If still OOM, reduce batch size to 1.

### Port 8188 Not Accessible
**Solution:** Use RunPod's "Connect" button or check port exposure.

### Slow Performance (same as 4090)
**Solution:** Verify `flux1-dev-fp8.safetensors` model is being used.

## 💰 Cost Estimation

**Community Cloud:**
- Rate: ~$1.99-$2.99/hour
- Setup: ~10 minutes
- Generation: ~20 minutes
- **Total: ~$1.00-$1.50 per full run**

**Secure Cloud:**
- Rate: ~$2.99-$3.99/hour
- **Total: ~$1.50-$2.00 per full run**

💡 **Tip:** Stop the pod when not in use to save costs!

## 📚 Documentation

- **Full RTX 5090 Guide:** See `docs/RTX5090_RUNPOD_GUIDE.md`
- **Prompt System Details:** See `docs/PREMIUM_PROMPT_GUIDE.md`
- **Template Usage:** See `docs/RUNPOD_TEMPLATE_USAGE.md`

## 🔗 Important Links

- **ComfyUI 5090 Discussion:** https://github.com/Comfy-Org/ComfyUI/discussions/6643
- **FLUX Model:** https://huggingface.co/Kijai/flux-fp8
- **RunPod Docs:** https://docs.runpod.io/

## ⚠️ Requirements

- CUDA 12.8 compatible drivers (pre-installed)
- PyTorch nightly with cu128 (auto-installed)
- FLUX model download required (17GB)
- Internet connection for model download

## ✅ Verification Checklist

After deployment:
- [ ] GPU detected: `nvidia-smi` shows RTX 5090
- [ ] CUDA 12.8: `python3 -c "import torch; print(torch.version.cuda)"`
- [ ] FLUX model downloaded (17GB)
- [ ] Premium prompts generated
- [ ] ComfyUI accessible on port 8188
- [ ] Test generation with character 1

## 🎓 Character List

21 unique characters included:
1. ISABELLA REYES (Colombian, Beach/Bikini)
2. ARABELLA PEMBERTON-CLARKE (British, Equestrian)
3. GIADA VALENTINI (Italian, Flight Attendant)
4. SASHA VOLKOV (Russian, Ballerina)
5. ZARA MITCHELL (Canadian, Fitness)
6. SAKURA TANAKA (Japanese, Pop Idol)
7. AMÉLIE ROUSSEAU (French, Fashion Designer)
8. DAKOTA ROSE (American, Country Music)
9. VALENTINA SOUSA (Brazilian, Carnaval Dancer)
10. PRIYA SHARMA (Indian, Bollywood Actress)
... (11 more characters)

## 🚀 Next Steps

1. **Download FLUX model** (one-time, 17GB)
2. **Generate all 63 references** (~20 minutes)
3. **Verify image quality** and consistency
4. **Use with IPAdapter** for bulk generation
5. **Scale to 16,800 images** (800 per character)

---

**Ready to generate professional reference images?** 

1. Deploy this template
2. Wait for auto-setup (10 min)
3. Download FLUX model
4. Start generating!

**Total time to first image:** ~15 minutes
