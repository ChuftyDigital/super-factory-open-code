# Usage Guide

Quick reference for generating model character images.

## Quick Start

### 1. Start ComfyUI
```bash
ssh root@your-runpod-ip
cd /workspace/ComfyUI
python main.py --listen 0.0.0.0 --port 8188 --highvram
```

### 2. Create Character
```bash
cd "## Super Factory - Open Code ##"
cp templates/persona_template.json input/personas/char_001_sophia.json
# Edit the JSON with character details
```

### 3. Add Reference Images
Place 3 face photos in:
- `input/reference_images/char_001_face_01.png`
- `input/reference_images/char_001_face_02.png`
- `input/reference_images/char_001_face_03.png`

### 4. Generate Images
```bash
# All lanes (800 images)
python scripts/batch_generator.py --persona input/personas/char_001_sophia.json

# Single lane only
python scripts/batch_generator.py --persona input/personas/char_001_sophia.json --lane sfw

# Test batch (5 images)
python scripts/batch_generator.py --persona input/personas/char_001_sophia.json --lane sfw --count 5
```

## Output Structure

```
output/
└── char_001_sophia/
    ├── sfw/
    │   ├── one_offs/          (80 images)
    │   ├── bundles_3x/        (10 bundles × 3)
    │   ├── bundles_5x/        (10 bundles × 5)
    │   └── bundles_10x/       (4 bundles × 10)
    ├── suggestive/            (same structure)
    ├── spicy/                 (same structure)
    └── nsfw/                  (same structure)
```

## Commands Reference

### Generation Commands
```bash
# Full character
python scripts/batch_generator.py --persona input/personas/CHARACTER.json

# Specific lane
python scripts/batch_generator.py --persona input/personas/CHARACTER.json --lane [sfw|suggestive|spicy|nsfw]

# Custom count
python scripts/batch_generator.py --persona input/personas/CHARACTER.json --lane sfw --count 50
```

### Download Results
```bash
# Entire character
scp -r root@IP:/workspace/ComfyUI/##\ Super\ Factory\ -\ Open\ Code\ ##/output/char_001 ./downloads/

# Specific lane
scp -r root@IP:/workspace/ComfyUI/##\ Super\ Factory\ -\ Open\ Code\ ##/output/char_001/sfw ./downloads/
```

## Time Estimates

- Single image: 10-20 seconds
- One lane (200 images): 45-90 minutes
- Full character (800 images): 3-6 hours
- 20 characters (16,000 images): 60-120 hours

## Tips

1. **Test First**: Always run 5-10 test images before full batch
2. **Monitor GPU**: Use `nvidia-smi` to check VRAM usage
3. **Check Quality**: Review first few images before continuing
4. **Backup**: Download results periodically, don't wait for all 20 characters
