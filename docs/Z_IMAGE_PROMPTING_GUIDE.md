# Z-Image Prompting Guide for Character Generation

## Overview

This system uses **Z-Image** (Alibaba Tongyi Lab's 6B parameter model) with a specialized prompting approach that differs from traditional Stable Diffusion.

## Why Z-Image?

- **6B Parameters** - Higher quality than SD 1.5, comparable to SDXL/Flux
- **8 Steps Only** - Fast generation without quality loss
- **Natural Language** - Reads prompts semantically like sentences
- **24GB VRAM Compatible** - Runs on RunPod RTX 4090
- **Open Source** - No licensing fees, full control

## Z-Image vs Traditional SD

| Aspect | Traditional SD | Z-Image |
|--------|---------------|---------|
| **Prompt Style** | Tag spam: `(masterpiece), (best quality), 4k` | Natural sentences |
| **Structure** | Comma-separated tags | Full sentences with flow |
| **Understanding** | Keyword matching | Semantic comprehension |
| **Negative Prompts** | Required, extensive | Not needed (0.0-1.5 CFG) |
| **Steps** | 20-50 | 8 steps only |
| **Text Encoder** | CLIP | Qwen 3.4B LLM |

## The 4-Step Prompt Structure

Every prompt should follow this natural flow:

### 1. Subject & Action
- Shot type (selfie, portrait, candid)
- Subject description (age, ethnicity, features)
- What they're doing
- Expression and pose

**Example:** *"Close-up portrait of a 26-year-old Colombian woman with long dark wavy hair and hazel eyes, smiling naturally at the camera"*

### 2. Physical Appearance
- Facial features (bone structure, unique traits)
- Hair (color, length, style, current state)
- Body (if relevant to frame)
- Clothing (specific items, condition)
- Makeup state

**Example:** *"She has high cheekbones, full natural lips, and clear warm olive skin. Her hair falls in loose waves past her shoulders. She wears a white oversized linen shirt with the sleeves rolled up, minimal makeup with just mascara and lip balm."*

### 3. Environment & Context
- Location (bedroom, beach, cafe)
- Background details
- Props and objects
- Setting atmosphere

**Example:** *"Standing in a sunlit Miami bedroom with sheer white curtains billowing in the breeze, tropical plants visible in the background, unmade bed with white linens, personal items like books and jewelry scattered on a vanity."*

### 4. Lighting & Technical
- Light source and quality
- Color temperature
- Camera specs
- Quality descriptors

**Example:** *"Golden hour sunlight streams through the window creating warm highlights on her skin and hair. Shot on Sony A7R IV with 85mm f/1.8 lens, shallow depth of field with soft background blur, natural color grading with slightly lifted blacks, photorealistic portrait style with film grain texture."*

## Complete Example Prompts

### Example 1: Micro-Influencer Style (SFW)
```
Medium shot of a 26-year-old Colombian woman with long dark wavy hair and warm hazel eyes, standing confidently in her Miami bedroom. She has high cheekbones, full natural lips, and glowing warm olive skin. She wears a white oversized linen shirt over a nude bodysuit, with minimal natural makeup and delicate gold jewelry. Her bedroom features white sheer curtains, tropical plants, and soft neutral tones with a lived-in aesthetic. Golden hour sunlight streams through the window creating warm highlights and soft shadows. Shot on Sony A7R IV with 85mm f/1.8 lens, shallow depth of field, portrait mode subtle background blur, warm VSCO-inspired color grading with slightly lifted blacks, clean and bright overall with subtle grain, photorealistic portrait with natural skin texture.
```

### Example 2: Casual Story Style (SFW)
```
Front camera selfie of a 26-year-old Colombian woman with bedhead dark hair and tired hazel eyes, sitting in her bathroom late at night. She has no makeup, showing natural skin texture with slight dark circles and a greasy T-zone. She wears an old oversized band t-shirt with visible wear and mismatched pajama shorts. The bathroom has harsh overhead fluorescent lighting creating unflattering shadows, a slightly dirty mirror with water spots, and basic white tiles. Her expression is tired and neutral, mouth slightly open, caught off-guard. iPhone front camera quality with visible grain, slight motion blur, overexposed bathroom lighting, no filter, raw and unedited, authentic late-night moment.
```

### Example 3: Suggestive Style
```
Three-quarter view of a 20-year-old Scottish woman with soft brown wavy hair and green eyes, reclining on her bed in a cozy Edinburgh flat. She has fair skin with natural freckles across her nose, a small beauty mark above her lip, and dimples when she smiles. She wears a sheer white button-down shirt that's slightly unbuttoned, revealing a hint of lace underneath, with no makeup and natural bedhead hair. The bedroom has soft natural window light filtering through, rumpled white sheets, books stacked on the nightstand, and warm fairy lights creating a romantic ambiance. She gives a soft knowing smile with direct eye contact that suggests invitation while maintaining innocence. Warm intimate lighting bathes the scene in golden tones, shot with shallow depth of field, soft focus romantic aesthetic, tasteful boudoir photography style.
```

## Style Variations

### Two Content Styles

**1. Micro-Influencer Style (8K Followers)**
- Intentional but not obvious staging
- Good lighting that looks natural
- Trendy but personal items
- Slight imperfections keep it real
- Curated aesthetic background
- "No makeup" makeup
- Practiced flattering angles
- Latest phone, subtle editing

**2. Casual Story Style (300 Followers)**
- Nothing posed or intentional
- Bad angles she wouldn't normally post
- Real mess in background
- No makeup or faded remnants
- Old worn comfortable clothing
- Unflattering lighting she didn't notice
- Front camera distortion
- Raw, unedited, no filter

## Technical Settings

### Optimal Z-Image Configuration

```json
{
  "model": "z_image_base.safetensors (quality) or z_image_turbo.safetensors (speed)",
  "sampling_steps": 8,
  "cfg_scale": 1.0,
  "sampler": "dpmpp_2m",
  "scheduler": "beta",
  "resolution": "1024x1536 (portrait) or 1024x1024 (square)",
  "negative_prompt": "none needed - Z-Image doesn't use them effectively",
  "batch_size": 1,
  "vae": "included in model"
}
```

### Resolution Guidelines

- **Portrait (4:5):** 1024×1280 or 1024×1536 - Instagram style
- **Square (1:1):** 1024×1024 - Classic format
- **Landscape (16:9):** 1536×1024 - Cinematic

### Why No Negative Prompts?

Z-Image uses Qwen 3.4B LLM as text encoder, which processes prompts semantically. Negative prompts don't work the same way as SD:
- CFG scale of 0.0-1.5 is sufficient
- Focus on positive description instead
- Use specific quality descriptors

## Common Mistakes to Avoid

### ❌ DON'T:
```
(masterpiece), (best quality), (ultra-detailed), (realistic), 8k, 
solo, 1girl, looking at viewer, upper body, standing, 
beautiful detailed eyes, extremely detailed face and eyes,
```

### ✅ DO:
```
Photorealistic portrait of a woman with striking blue eyes and 
warm genuine expression. She stands in natural light that highlights 
her features. Shot on professional camera with shallow depth of field.
```

## Quality Boosters That Work

Instead of tag spam, use descriptive phrases:

**Camera/Technical:**
- "Shot on Sony A7R IV with 85mm f/1.8 lens"
- "Professional photography quality"
- "Cinematic color grading"
- "Film grain texture"
- "Sharp focus on subject"

**Lighting:**
- "Golden hour warm sunlight"
- "Soft diffused window light"
- "Studio quality lighting"
- "Natural rim lighting"
- "Atmospheric volumetric light"

**Skin/Texture:**
- "Natural skin texture with visible pores"
- "Realistic skin imperfections"
- "Subtle freckles and beauty marks"
- "Healthy skin glow"
- "Not AI-smooth or plastic"

## Integration with ComfyUI Workflow

The batch generator automatically applies these principles:

1. **Reads persona JSON** - Gets character details
2. **Selects template** - Based on lane (SFW/Suggestive/Spicy/NSFW)
3. **Fills variables** - Character-specific details
4. **Applies Z-Image style** - Natural sentence structure
5. **Adds technical specs** - Camera, lighting, quality descriptors

## Testing Your Prompts

Before full batch generation:

1. **Generate 3-5 test images** per character
2. **Check consistency** - Same face across images?
3. **Verify quality** - Natural skin, not plastic?
4. **Validate style** - Matches Z-Image aesthetic?
5. **Adjust if needed** - Refine persona or templates

## Lane-Specific Guidelines

### SFW (Safe For Work)
- Focus on fashion, lifestyle, personality
- Professional and approachable
- Flattering but not explicit angles
- Trendy locations and outfits

### Suggestive
- Tasteful sensuality
- Implied rather than explicit
- Intimate lighting and settings
- Confident but elegant poses

### Spicy
- Higher sensuality
- Provocative but artistic
- Steamy atmosphere
- Bold poses with composition

### NSFW
- Explicit content with artistry
- Body-positive aesthetic
- Professional adult photography style
- Consent-positive portrayal

## Support

If you encounter issues:
1. Review examples in templates folder
2. Check persona JSON has complete physical descriptions
3. Verify Z-Image model is loaded correctly
4. Test with single image before batch
5. Adjust CFG scale (0.0-1.5 range)

## Summary

**Remember:**
- ✓ Natural sentences, not tags
- ✓ Camera-first perspective
- ✓ 4-step structure: Subject → Appearance → Environment → Technical
- ✓ 8 steps only
- ✓ No negative prompts needed
- ✓ Be specific with details
- ✓ Match style to content lane

**Ready to generate!**