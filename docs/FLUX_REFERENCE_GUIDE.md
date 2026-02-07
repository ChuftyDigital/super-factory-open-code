# FLUX.1 Reference Image Generation Guide

## Why Use FLUX.1 for References?

**FLUX.1 advantages over Z-Image for reference generation:**
- ✅ **Better facial consistency** across the 3 images
- ✅ **More photorealistic** skin texture and features
- ✅ **Better prompt adherence** - follows your detailed descriptions more closely
- ✅ **Superior detail** in hair, eyes, and distinctive features
- ✅ **Proven for IPAdapter** - works excellently as reference material

**Trade-off:** FLUX.1 is slower (20-30 steps vs 8) but worth it for the 63 reference images.

---

## 📥 Required FLUX.1 Models

### Option 1: FLUX.1 [Dev] (Recommended - Best Quality)
- **File:** `flux1-dev-fp8.safetensors` (~17 GB)
- **Quality:** Highest quality, best consistency
- **Speed:** ~30 seconds per image on RTX 4090
- **Download:**
```bash
cd /workspace/runpod-slim/ComfyUI/models/checkpoints
wget https://huggingface.co/Kijai/flux-fp8/resolve/main/flux1-dev-fp8.safetensors
```

### Option 2: FLUX.1 [Schnell] (Faster)
- **File:** `flux1-schnell-fp8.safetensors` (~17 GB)
- **Quality:** Very good, faster generation
- **Speed:** ~15 seconds per image on RTX 4090
- **Download:**
```bash
cd /workspace/runpod-slim/ComfyUI/models/checkpoints
wget https://huggingface.co/Kijai/flux-fp8/resolve/main/flux1-schnell-fp8.safetensors
```

### Option 3: Stick with SDXL (Already have it?)
If you have SDXL models, you can use those instead:
- SDXL Base + Refiner
- Or any SDXL checkpoint

---

## 🚀 Quick Start

### Step 1: Download FLUX Model (One-time)

```bash
# Download FLUX.1 Dev (recommended)
cd /workspace/runpod-slim/ComfyUI/models/checkpoints
wget -c "https://huggingface.co/Kijai/flux-fp8/resolve/main/flux1-dev-fp8.safetensors"

# Note: This is 17GB and will take 15-30 minutes to download
```

### Step 2: Start ComfyUI

```bash
cd /workspace/runpod-slim/ComfyUI
python main.py --listen 0.0.0.0 --port 8188
```

### Step 3: Generate References

```bash
cd "/workspace/## Super Factory - Open Code ##"

# Test with one character first
python3 scripts/generate_references_flux.py --model flux --character char_001

# If that works, generate all 63 reference images
python3 scripts/generate_references_flux.py --model flux
```

---

## ⏱️ Time Estimates

**FLUX.1 Dev:**
- Per image: ~30 seconds
- Per character (3 images): ~2 minutes
- All 21 characters: ~40-50 minutes

**FLUX.1 Schnell:**
- Per image: ~15 seconds
- Per character (3 images): ~1 minute
- All 21 characters: ~20-25 minutes

**SDXL:**
- Per image: ~10-15 seconds
- Per character (3 images): ~45 seconds
- All 21 characters: ~15-20 minutes

---

## 📋 What the Script Does

### Image 1: Front-Facing Portrait
- Neutral expression, soft smile
- Straight-on angle
- Studio lighting
- Shows full face clearly

### Image 2: Three-Quarter Angle
- 45-degree turn
- Shows facial structure
- Side lighting
- Slight smile

### Image 3: Natural Expression
- Warm, genuine smile
- Natural window light
- Slightly off-center
- Approachable look

---

## ✅ After Generating References

Once you have all 63 reference images:

```bash
# Verify references exist
ls input/reference_images/

# Should show:
# char_001_face_01.png, char_001_face_02.png, char_001_face_03.png
# char_002_face_01.png, char_002_face_02.png, char_002_face_03.png
# ... etc for all 21 characters

# Now run batch generation with Z-Image
python3 scripts/batch_generator.py --persona input/personas/char_001_ISABELLA_REYES.json
```

---

## 🔧 Tips for Best Results

### 1. Use FLUX.1 Dev for Maximum Consistency
While Schnell is faster, Dev gives better facial consistency across the 3 images.

### 2. Review Generated Images
Check the 3 images for each character:
- Do they look like the same person?
- Are facial features consistent?
- Is lighting good on all 3?

If not, you can regenerate specific characters:
```bash
python3 scripts/generate_references_flux.py --model flux --character char_005
```

### 3. Manual Curation (Optional)
Generate 5 images per character, pick the best 3:
- Change the script to generate 5 instead of 3
- Visually select the most consistent ones
- This gives you backup options

### 4. Storage Requirements
- 63 reference images × ~2 MB each = ~130 MB
- FLUX model: 17 GB
- Total additional space: ~17 GB

---

## 🎯 Workflow Summary

```
Step 1: Download FLUX.1 model (17 GB, one-time)
   ↓
Step 2: Generate 63 reference images using FLUX.1 (40-50 min)
   ↓
Step 3: Use those references with IPAdapter + Z-Image
   ↓
Step 4: Bulk generate 16,800 images with Z-Image Turbo (fast!)
```

**Why this works:**
- FLUX.1 creates perfect, consistent reference faces
- IPAdapter uses those references to maintain consistency
- Z-Image Turbo generates bulk content quickly (8 steps)
- Result: High-quality, consistent model images at scale

---

## 🆘 Troubleshooting

### "Model not found"
```bash
# Check FLUX model is in correct location
ls -lh /workspace/runpod-slim/ComfyUI/models/checkpoints/flux*.safetensors

# If missing, download it (see Step 1 above)
```

### "Out of memory"
FLUX.1 needs ~16-20GB VRAM. On 24GB RTX 4090 it should work fine.
If you get OOM errors:
- Use FP8 quantized version (already recommended above)
- Or use SDXL instead (uses less VRAM)

### "Images don't look consistent"
- Use FLUX.1 Dev instead of Schnell
- Try generating more images (5-6) and pick best 3
- Check that prompts match persona descriptions

---

## 📊 Comparison: FLUX vs Z-Image for References

| Feature | FLUX.1 | Z-Image |
|---------|--------|---------|
| **Facial Consistency** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |
| **Generation Speed** | ⭐⭐ | ⭐⭐⭐⭐⭐ |
| **Detail Quality** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| **Prompt Adherence** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| **IPAdapter Compatibility** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| **Best For** | References | Bulk generation |

**Recommendation:** Use FLUX.1 for the 63 reference images, then Z-Image Turbo for the 16,800 bulk images.

---

## ✅ Ready to Start?

1. Download FLUX model (17 GB)
2. Start ComfyUI
3. Run: `python3 scripts/generate_references_flux.py --model flux`
4. Wait ~40-50 minutes
5. You have 63 perfect reference images!

**Questions?** Check `install_log.txt` if you encounter issues.