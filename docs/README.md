# Model Character Generation System

A comprehensive ComfyUI workflow system for generating consistent, high-quality photorealistic model images across 4 content lanes.

## System Overview

This system generates:
- **20 Model Characters** (Phase 1)
- **4 Content Lanes** per character: SFW, Suggestive, Spicy, NSFW
- **200 images per lane** = 800 images per character
- **Total: 16,000 images** for Phase 1

## Content Lane Breakdown

Per lane (200 images):
- 80 one-off images
- 10 bundles × 3 images = 30 images
- 10 bundles × 5 images = 50 images
- 4 bundles × 10 images = 40 images

## System Requirements

### Hardware
- **GPU**: 24GB VRAM (NVIDIA RTX 4090 or equivalent)
- **Platform**: RunPod or local with sufficient VRAM
- **Storage**: ~500GB for 16,000 high-res images

### Software
- ComfyUI with required custom nodes
- Python 3.10+
- Required model files (see Installation Guide)

## Directory Structure

```
C:\## Super Factory - Open Code ##
├── workflows/                    # ComfyUI workflow files
│   └── master_character_generation_workflow.json
├── scripts/                      # Automation scripts
│   └── batch_generator.py
├── templates/                    # Prompt templates
│   ├── persona_template.json
│   ├── sfw_templates.json
│   ├── suggestive_templates.json
│   ├── spicy_templates.json
│   └── nsfw_templates.json
├── docs/                         # Documentation
│   ├── INSTALLATION.md
│   ├── USAGE.md
│   └── TROUBLESHOOTING.md
├── input/                        # Input files
│   ├── personas/                 # Character persona JSONs
│   │   ├── char_001_sophia.json
│   │   ├── char_002_maria.json
│   │   └── ...
│   └── reference_images/         # Character reference photos
│       ├── char_001_face_01.png
│       ├── char_001_face_02.png
│       └── ...
└── output/                       # Generated images
    ├── char_001/
    │   ├── sfw/
    │   ├── suggestive/
    │   ├── spicy/
    │   └── nsfw/
    └── ...
```

## Workflow Features

### 1. Dual Pipeline System

**Base Pipeline (Quality Focus)**
- Z-Image Base model
- 8 sampling steps
- Higher quality initial generation
- 2-pass upscale workflow
- Best for hero shots and covers

**Turbo Pipeline (Speed Focus)**
- Z-Image Turbo model
- 6 sampling steps
- Faster generation
- Single upscale pass
- Good for bulk generation

### 2. Character Consistency

**IPAdapter Integration**
- 3 reference face images loaded
- Multi-layer IPAdapter for strong consistency
- Weights: 0.7 + 0.5 + 0.4 (cascading)

**InstantID Integration**
- Face identity preservation
- ControlNet for structure
- Strength: 0.8 for optimal balance

**ControlNet Pose Control**
- OpenPose for body positioning
- Optional pose reference images
- 0.85 strength for pose adherence

### 3. Enhancement Pipeline

**Upscaling**
- Latent upscale 1.25x-1.5x (bicubic)
- 4x ClearReality model upscale
- Optional second upscale pass for base pipeline

**Face Detailing**
- FaceDetailer node for facial refinement
- SAM segmentation for precise face selection
- 15-20 steps for face enhancement
- Preserves identity while improving quality

## Quick Start

### 1. Setup (First Time)

```bash
# 1. Install ComfyUI and required models
# See docs/INSTALLATION.md for detailed instructions

# 2. Place this workflow system
Copy all files to: C:\## Super Factory - Open Code ##

# 3. Install required custom nodes
# - ComfyUI-Manager
# - ComfyUI_IPAdapter_plus
# - ComfyUI-InstantID
# - ComfyUI-Impact-Pack (FaceDetailer)
# - ComfyUI-ControlNet-Aux

# 4. Download required models
# See MODELS.md for complete list
```

### 2. Create Character Persona

```bash
# Copy template
cp templates/persona_template.json input/personas/char_001_sophia.json

# Edit with character details
# - Fill in all physical attributes
# - Define style and personality
# - List preferred locations and wardrobe
```

### 3. Prepare Reference Images

```bash
# Place 3 face reference images
input/reference_images/char_001_face_01.png
input/reference_images/char_001_face_02.png
input/reference_images/char_001_face_03.png

# Requirements:
# - Clear face visibility
# - Good lighting
# - Consistent with persona description
# - PNG format, 512x512 or larger
```

### 4. Run Generation

```bash
# Generate all lanes for a character
python scripts/batch_generator.py --persona input/personas/char_001_sophia.json

# Generate specific lane only
python scripts/batch_generator.py --persona input/personas/char_001_sophia.json --lane sfw

# Generate with custom count
python scripts/batch_generator.py --persona input/personas/char_001_sophia.json --lane spicy --count 50
```

## Workflow Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    INPUT LAYER                              │
├─────────────────────────────────────────────────────────────┤
│  • 3 Reference Face Images                                  │
│  • Character Persona JSON                                   │
│  • Pose Reference (optional)                                │
│  • Background Reference (optional)                          │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                 MODEL LOADING LAYER                         │
├─────────────────────────────────────────────────────────────┤
│  • Z-Image Base (Quality)                                   │
│  • Z-Image Turbo (Speed)                                    │
│  • IPAdapter Models                                         │
│  • InstantID + ControlNet                                   │
│  • CLIP Vision                                              │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│              CHARACTER CONSISTENCY LAYER                    │
├─────────────────────────────────────────────────────────────┤
│  • IPAdapter ×3 (Face References)                           │
│  • InstantID Face Analysis                                  │
│  • Apply Identity Control                                   │
│  • ControlNet Pose Application                              │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│              GENERATION PIPELINES                           │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────────────┐      ┌──────────────────┐            │
│  │  BASE PIPELINE   │      │  TURBO PIPELINE  │            │
│  ├──────────────────┤      ├──────────────────┤            │
│  │ • 8 Steps        │      │ • 6 Steps        │            │
│  │ • Higher Quality │      │ • Faster Speed   │            │
│  │ • 2-pass upscale │      │ • 1-pass upscale │            │
│  └──────────────────┘      └──────────────────┘            │
│                                                             │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│              ENHANCEMENT LAYER                              │
├─────────────────────────────────────────────────────────────┤
│  • Latent Upscale (1.25x-1.5x)                              │
│  • 4x ClearReality Upscale                                  │
│  • Face Detailing (FaceDetailer)                            │
│  • Quality Refinement                                       │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                    OUTPUT LAYER                             │
├─────────────────────────────────────────────────────────────┤
│  • Final High-Res Images (2048px+)                          │
│  • Organized by Lane (sfw/suggestive/spicy/nsfw)            │
│  • Bundle Organization                                      │
│  • Metadata Preservation                                    │
└─────────────────────────────────────────────────────────────┘
```

## Quality Control

### Anti-Generic Measures

1. **IPAdapter Weight Strategy**
   - Primary reference: 0.7 (strong influence)
   - Secondary reference: 0.5 (moderate)
   - Tertiary reference: 0.4 (subtle variation)

2. **Negative Prompt Strategy**
   - Explicit "plastic skin" exclusion
   - "Not AI-generated looking"
   - "Natural imperfections"
   - Comprehensive anatomy filters

3. **Post-Processing**
   - FaceDetailer for realistic skin
   - Film grain addition
   - Natural lighting emphasis
   - Texture preservation

### Consistency Checklist

- [ ] Same face across all images
- [ ] Consistent eye color
- [ ] Matching body type
- [ ] Similar skin texture
- [ ] Consistent hair style/color
- [ ] Signature features preserved

## Cost Optimization

### RunPod Configuration

**Recommended Instance**:
- GPU: RTX 4090 (24GB)
- VRAM: 24GB
- Cost: ~$0.44/hour

**Estimated Costs** (16,000 images):
- Generation time: ~80-120 hours
- Estimated cost: $35-55 per character
- Total Phase 1: $700-1,100

### Time Estimates

Per image:
- Base pipeline: 15-25 seconds
- Turbo pipeline: 8-12 seconds
- With upscaling: +5-10 seconds

Per character (800 images):
- Base pipeline: 5-7 hours
- Turbo pipeline: 2-3 hours
- Mixed strategy: 3-4 hours

## Troubleshooting

### Common Issues

1. **Out of Memory**
   - Reduce batch size
   - Use Turbo pipeline
   - Lower resolution

2. **Inconsistent Faces**
   - Check reference image quality
   - Adjust IPAdapter weights
   - Increase InstantID strength

3. **Generic AI Look**
   - Verify negative prompts
   - Check FaceDetailer settings
   - Adjust sampling steps

4. **Slow Generation**
   - Switch to Turbo pipeline
   - Reduce enhancement steps
   - Use latent upscaling only

## Support & Resources

- **Documentation**: See `docs/` folder
- **Templates**: See `templates/` folder
- **Workflow**: Load `workflows/master_character_generation_workflow.json` in ComfyUI

## License

This workflow system is provided for content creation purposes. Ensure compliance with platform terms of service and applicable laws when generating and distributing content.

## Changelog

### v1.0 (2025-02-06)
- Initial release
- Dual pipeline system (Base + Turbo)
- 4-lane content generation
- IPAdapter + InstantID integration
- Batch automation scripts
- Template system for personas and prompts