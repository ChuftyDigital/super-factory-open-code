# Model Character Generation System - Quick Start

## Project Overview

A complete ComfyUI workflow system for generating 16,000 photorealistic model images across 20 characters and 4 content lanes.

## What You Have

### Workflows
- `workflows/master_character_generation_workflow.json` - Complete dual-pipeline workflow
  - Base pipeline (quality focus) + Turbo pipeline (speed focus)
  - IPAdapter ×3 for face consistency
  - InstantID for identity preservation
  - ControlNet for pose control
  - 2-step upscale + face detailing

### Scripts
- `scripts/batch_generator.py` - Automated batch generation
  - Generates all 4 lanes automatically
  - Organized output structure
  - Error handling and resume capability

### Templates
- `templates/persona_template.json` - Character definition template
- `templates/sfw_templates.json` - Safe content prompts
- `templates/suggestive_templates.json` - Flirty content prompts
- `templates/spicy_templates.json` - Provocative content prompts
- `templates/nsfw_templates.json` - Adult content prompts

### Documentation
- `docs/README.md` - Complete system documentation
- `docs/INSTALLATION.md` - Setup instructions
- `docs/MODELS.md` - Required models list
- `docs/USAGE.md` - Usage guide

## Quick Setup Checklist

### 1. Deploy RunPod Instance
- [ ] RTX 4090 (24GB VRAM)
- [ ] 100GB storage
- [ ] ComfyUI template or PyTorch

### 2. Install Required Models (~18GB)
Core models needed:
- z_image_base.safetensors
- z_image_turbo.safetensors
- ip-adapter-plus_sd15.bin
- ip-adapter-plus_sdxl_vit-h.bin
- InstantID models
- ControlNet OpenPose
- 4x-ClearReality upscaler
- Face detection models

See `docs/MODELS.md` for complete list and download links.

### 3. Install Custom Nodes
- ComfyUI-Manager
- ComfyUI_IPAdapter_plus
- ComfyUI-InstantID
- ComfyUI-Impact-Pack
- ComfyUI-ControlNet-Aux

### 4. Upload This Workflow System
Copy entire folder to `/workspace/ComfyUI/## Super Factory - Open Code ##`

## First Character - Step by Step

### Step 1: Create Persona
```bash
cd "## Super Factory - Open Code ##"
cp templates/persona_template.json input/personas/char_001_sophia.json
```
Edit with your character's details (name, appearance, style, etc.)

### Step 2: Prepare Reference Images
```
input/reference_images/
├── char_001_face_01.png (front facing)
├── char_001_face_02.png (3/4 angle)
└── char_001_face_03.png (different lighting)
```

### Step 3: Start ComfyUI
```bash
cd /workspace/ComfyUI
python main.py --listen 0.0.0.0 --port 8188 --highvram
```

### Step 4: Test Generation
```bash
cd "## Super Factory - Open Code ##"
python scripts/batch_generator.py \
  --persona input/personas/char_001_sophia.json \
  --lane sfw \
  --count 5
```

### Step 5: Full Generation
```bash
# All 4 lanes (800 images)
python scripts/batch_generator.py \
  --persona input/personas/char_001_sophia.json
```

## Content Lanes Explained

### SFW (Safe For Work)
- Professional portraits
- Fashion and lifestyle
- Fitness and travel
- 200 images per character

### Suggestive
- Flirty and alluring
- Tasteful boudoir
- Beach and glamour
- 200 images per character

### Spicy
- Provocative poses
- Intimate settings
- Steamy atmosphere
- 200 images per character

### NSFW
- Adult content
- Explicit nudity
- Artistic adult
- 200 images per character

## Per Lane Breakdown

Each lane generates:
- 80 one-off images
- 10 bundles × 3 images = 30 images
- 10 bundles × 5 images = 50 images
- 4 bundles × 10 images = 40 images
- **Total: 200 images per lane**

## Expected Results

### Per Character
- 800 total images
- 3-6 hours generation time
- ~2GB storage per character

### Phase 1 (20 Characters)
- 16,000 total images
- 60-120 hours total generation
- ~40GB storage

### Cost Estimate (RunPod)
- RTX 4090: ~$0.44/hour
- Per character: $1.50-2.50
- Phase 1 total: $30-50

## Quality Features

### Anti-Generic Measures
- IPAdapter with 3 references (weights: 0.7, 0.5, 0.4)
- InstantID face identity preservation
- Comprehensive negative prompts
- FaceDetailer for realistic skin

### Consistency Guarantees
- Same face across all images
- Consistent body type
- Matching distinctive features
- Coherent style across lanes

## Troubleshooting

### Issue: Out of Memory
**Solution**: Use Turbo pipeline, reduce batch size

### Issue: Inconsistent Faces
**Solution**: Check reference images, increase IPAdapter weights

### Issue: Generic AI Look
**Solution**: Verify negative prompts, enable FaceDetailer

### Issue: Slow Generation
**Solution**: Switch to Turbo pipeline, reduce upscale passes

## Next Steps

1. Read `docs/INSTALLATION.md` for detailed setup
2. Review `docs/MODELS.md` for required downloads
3. Create your first character persona
4. Run test batch (5-10 images)
5. Scale to full production

## File Structure

```
## Super Factory - Open Code ##/
├── workflows/
│   └── master_character_generation_workflow.json
├── scripts/
│   └── batch_generator.py
├── templates/
│   ├── persona_template.json
│   ├── sfw_templates.json
│   ├── suggestive_templates.json
│   ├── spicy_templates.json
│   └── nsfw_templates.json
├── docs/
│   ├── README.md
│   ├── INSTALLATION.md
│   ├── MODELS.md
│   └── USAGE.md
├── input/
│   ├── personas/
│   └── reference_images/
└── output/
    └── [character_name]/
        ├── sfw/
        ├── suggestive/
        ├── spicy/
        └── nsfw/
```

## Support

- Check `docs/` folder for detailed guides
- Review workflow in ComfyUI for node configuration
- Test with small batches before full runs
- Monitor GPU usage with `nvidia-smi`

## Success Checklist

- [ ] All models downloaded
- [ ] Custom nodes installed
- [ ] ComfyUI running without errors
- [ ] Test workflow loads successfully
- [ ] First test image generated
- [ ] Character persona created
- [ ] Reference images prepared
- [ ] Batch generation successful
- [ ] Output images downloaded
- [ ] Quality meets expectations

Ready to generate! 🎨