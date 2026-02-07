## 🎨 Super Factory - FLUX Reference Generator (RTX 5090)

**Generate 63 premium AI character reference images with cinema-grade prompts using FLUX.1 Dev FP8.**

---

### ✨ What's Included

• **21 Unique Characters** - Detailed personas with ethnicities, ages, and styles
• **3 Angles Per Character** - Front, three-quarter, and natural expressions  
• **Premium Prompts** - 500+ word cinema-grade prompts with professional lighting & camera specs
• **Full Automation** - WAS Node Suite integration for batch processing
• **RTX 5090 Optimized** - 2x faster than RTX 4090 with native FP8 support

---

### 🚀 Quick Start (3 Steps)

**Step 1: Download FLUX Model (17GB)**
```bash
cd /workspace/ComfyUI/models/checkpoints
wget -c "https://huggingface.co/Kijai/flux-fp8/resolve/main/flux1-dev-fp8.safetensors"
```

**Step 2: Generate Premium Prompts**
```bash
cd /workspace/super-factory-open-code
python3 scripts/generate_premium_prompts.py
```

**Step 3: Start & Generate**
```bash
cd /workspace/ComfyUI
./start_rtx5090.sh
```
Then load workflow `rtx5090_flux_premium_automated.json`, set Character Selector to 1-21, click Queue Prompt.

---

### ⚡ Performance (RTX 5090)

| Metric | Time |
|--------|------|
| **Per Image** | ~15-20 seconds |
| **Per Character (3 images)** | ~45-60 seconds |
| **All 63 Images** | ~15-20 minutes |
| **VRAM Usage** | ~24GB |

**Comparison:** 2x faster than RTX 4090 thanks to native FP8 support!

---

### 🛠️ Auto-Setup Includes

✅ **PyTorch Nightly** with CUDA 12.8 (Blackwell support)  
✅ **ComfyUI** with all requirements  
✅ **WAS Node Suite** for automation  
✅ **ComfyUI-Manager** for easy node management  
✅ **Triton** updated for RTX 5090 compatibility  
✅ **Optimized Launch Script** with FP8 flags

**Setup Time:** ~10 minutes (fully automated)

---

### 📁 Important Paths

```
/workspace/ComfyUI/models/checkpoints/     # FLUX model (17GB)
/workspace/ComfyUI/output/                  # Generated images
/workspace/super-factory-open-code/         # Project files
/workspace/super-factory-open-code/input/prompts_premium_*.txt  # Prompts
```

---

### ⚠️ Important Notes

**✅ Enabled:**
- Native FP8 support (2x speedup)
- CUDA 12.8 for Blackwell architecture
- High VRAM mode for 32GB
- Updated Triton for RTX 5090

**❌ Disabled (Compatibility):**
- SageAttention - causes "sm_120" errors on 5090
- xformers - incompatible with CUDA 12.8

**💡 Tips:**
- Use FP8 model (`flux1-dev-fp8.safetensors`) for best performance
- Stop pod when not in use to save costs
- First download takes 15-30 minutes (17GB model)

---

### 💰 Cost Estimate

**Community Cloud:** ~$1.00-1.50 per full run (63 images)  
**Secure Cloud:** ~$1.50-2.00 per full run

*Rate: ~$1.99-2.99/hour for RTX 5090*

---

### 🎯 Character Examples

Includes 21 diverse characters:
- ISABELLA REYES (Colombian, Beach/Bikini)
- ARABELLA PEMBERTON-CLARKE (British, Equestrian)
- SAKURA TANAKA (Japanese, Pop Idol)
- VALENTINA SOUSA (Brazilian, Carnaval Dancer)
- Plus 17 more unique personas...

---

### 🔗 Links

**ComfyUI 5090 Support:** https://github.com/Comfy-Org/ComfyUI/discussions/6643  
**FLUX Model:** https://huggingface.co/Kijai/flux-fp8  
**Documentation:** See `/workspace/super-factory-open-code/docs/`

---

**Ready to generate professional reference images? Deploy and follow the 3 steps above!**