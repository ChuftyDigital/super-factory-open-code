# Reference Image Organization Guide

## Overview

Each character requires **3 reference face images** for the ComfyUI workflow to maintain consistency.

**Total Images Needed:** 21 characters × 3 images = **63 reference images**

## Folder Structure

```
input/
└── reference_images/
    ├── char_001_face_01.png    # Isabella Reyes - Front facing
    ├── char_001_face_02.png    # Isabella Reyes - 3/4 angle
    ├── char_001_face_03.png    # Isabella Reyes - Different expression
    ├── char_002_face_01.png    # Arabella Pemberton-Clarke
    ├── char_002_face_02.png
    ├── char_002_face_03.png
    └── ... (continue for all 21 characters)
```

## Naming Convention

**Format:** `{character_id}_face_{number}.png`

**Examples:**
- `char_001_face_01.png` - Character 1, Image 1
- `char_014_face_02.png` - Character 14 (Chloe Williams), Image 2
- `char_021_face_03.png` - Character 21 (Yuki Nakamura), Image 3

## Character Reference Image Status

| Character | ID | Image 1 | Image 2 | Image 3 | Status |\n|-----------|-----|---------|---------|---------|--------|\n| ISABELLA REYES | char_001 | [MISSING] | [MISSING] | [MISSING] | 0/3 |\n| ARABELLA PEMBERTON-CLARKE | char_002 | [MISSING] | [MISSING] | [MISSING] | 0/3 |\n| GIADA VALENTINI | char_003 | [MISSING] | [MISSING] | [MISSING] | 0/3 |\n| SASHA VOLKOV | char_004 | [MISSING] | [MISSING] | [MISSING] | 0/3 |\n| ZARA MITCHELL | char_005 | [MISSING] | [MISSING] | [MISSING] | 0/3 |\n| SAKURA TANAKA | char_006 | [MISSING] | [MISSING] | [MISSING] | 0/3 |\n| AMÉLIE ROUSSEAU | char_007 | [MISSING] | [MISSING] | [MISSING] | 0/3 |\n| DAKOTA ROSE | char_008 | [MISSING] | [MISSING] | [MISSING] | 0/3 |\n| VALENTINA SOUSA | char_009 | [MISSING] | [MISSING] | [MISSING] | 0/3 |\n| PRIYA SHARMA | char_010 | [MISSING] | [MISSING] | [MISSING] | 0/3 |\n| LUNA HART | char_011 | [MISSING] | [MISSING] | [MISSING] | 0/3 |\n| MEI LIN CHEN | char_012 | [MISSING] | [MISSING] | [MISSING] | 0/3 |\n| NATASHA VOLKOV | char_013 | [MISSING] | [MISSING] | [MISSING] | 0/3 |\n| CHLOE WILLIAMS | char_014 | [MISSING] | [MISSING] | [MISSING] | 0/3 |\n| SIENNA BROOKS | char_015 | [MISSING] | [MISSING] | [MISSING] | 0/3 |\n| JASMINE NGUYEN | char_016 | [MISSING] | [MISSING] | [MISSING] | 0/3 |\n| XIMENA MORALES | char_017 | [MISSING] | [MISSING] | [MISSING] | 0/3 |\n| SCARLETT MONROE | char_018 | [MISSING] | [MISSING] | [MISSING] | 0/3 |\n| EBONY JACKSON | char_019 | [MISSING] | [MISSING] | [MISSING] | 0/3 |\n| LENA KOZLOV | char_020 | [MISSING] | [MISSING] | [MISSING] | 0/3 |\n| YUKI NAKAMURA | char_021 | [MISSING] | [MISSING] | [MISSING] | 0/3 |\n\n## Summary\n\n**Total Progress:** 0/63 images (0.0%)\n\n**MISSING IMAGES:** 63 images still needed\n\nPlease add the missing reference images before running batch generation.\n
## Reference Image Requirements

### Technical Specifications
- **Format:** PNG (preferred) or JPG
- **Minimum Resolution:** 512×512 pixels
- **Recommended:** 1024×1024 or higher
- **File Size:** Under 5MB per image

### Content Requirements
Each character needs 3 different face shots:

**Image 1 (Face_01):** Primary Reference
- Front-facing or slight angle
- Clear, unobstructed face
- Good lighting (natural preferred)
- Neutral or slight smile expression
- This will be the main consistency reference

**Image 2 (Face_02):** Angle Variation
- 3/4 angle or profile
- Different lighting than Image 1
- Shows facial structure from another angle
- Helps IPAdapter understand 3D structure

**Image 3 (Face_03):** Expression/Lighting Variation
- Different expression (smiling, serious, etc.)
- Different lighting condition
- Could be different time of day
- Adds variation while maintaining identity

### Quality Guidelines

[DO] **DO:**
- Use clear, high-resolution photos
- Ensure face is well-lit and visible
- Keep background simple (not distracting)
- Match the persona's described ethnicity/features
- Use photos of the same person for all 3 images
- Include some variety in lighting/expression

[DONT] **DON'T:**
- Use heavily filtered or edited photos
- Include multiple people in the frame
- Use photos with face partially obscured
- Mix different people for the same character
- Use cartoon or illustrated images
- Include watermarks or text overlays

## Ethnicity & Feature Matching

Ensure reference images match each character's described features:

| Character | Ethnicity | Skin Tone | Hair | Eyes | Key Features |\n|-----------|-----------|-----------|------|------|--------------|\n| ISABELLA REYES | Latina | Warm olive | Dark brown | Brown | Unique natural beauty... |\n| ARABELLA PEMBERTON-CLARKE | European | Natural | Dark brown | Brown | Unique natural beauty... |\n| GIADA VALENTINI | European | Natural | Dark brown | Brown | Unique natural beauty... |\n| SASHA VOLKOV | European | Natural | Dark brown | Brown | Unique natural beauty... |\n| ZARA MITCHELL | North American | Natural | Dark brown | Brown | Unique natural beauty... |\n| SAKURA TANAKA | Asian | Porcelain with warm undertones | Dark brown | Brown | Unique natural beauty... |\n| AMÉLIE ROUSSEAU | European | Natural | Dark brown | Brown | Unique natural beauty... |\n| DAKOTA ROSE | Mixed | Natural | Dark brown | Brown | Unique natural beauty... |\n| VALENTINA SOUSA | Latina | Warm olive | Dark brown | Brown | Unique natural beauty... |\n| PRIYA SHARMA | South Asian | Natural | Dark brown | Brown | Unique natural beauty... |\n\n*(See persona JSON files for complete details on all 21 characters)*\n
## Quick Start Checklist

### For Each Character:
- [ ] Find/generate 3 reference face images
- [ ] Verify images match described ethnicity/features
- [ ] Rename files to match convention: `char_XXX_face_0X.png`
- [ ] Place files in `input/reference_images/`
- [ ] Run this script to verify: `python scripts/organize_reference_images.py`

### Verification Command:
```bash
python scripts/organize_reference_images.py
```

This will show you exactly which images are missing for each character.

## Image Generation Tips

If you don't have existing photos, you can:

1. **Use AI to generate reference images** first
   - Generate 3 consistent images of a character
   - Use those as reference for batch generation
   - This bootstraps the consistency system

2. **Use stock photos** with similar features
   - Ensure same ethnicity, age range, general appearance
   - May need some editing for consistency

3. **Use real photos** (if available)
   - Best for maintaining authentic look
   - Must have rights to use the images

## Support

If you encounter issues:
1. Check file naming matches exactly (case-sensitive)
2. Verify images are in the correct folder
3. Ensure images are valid PNG/JPG files
4. Run the verification script for detailed status

---

**Remember:** Quality reference images = Quality output images. Don't rush this step!
