#!/usr/bin/env python3
"""
Reference Image Organization Helper
Creates folder structure and verifies reference images for all characters
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Tuple


class ReferenceImageOrganizer:
    """Organizes and validates reference images for character generation"""

    def __init__(self, base_dir: str = "."):
        self.base_dir = Path(base_dir)
        self.personas_dir = self.base_dir / "input" / "personas"
        self.ref_images_dir = self.base_dir / "input" / "reference_images"

        # Ensure directory exists
        self.ref_images_dir.mkdir(parents=True, exist_ok=True)

    def get_all_personas(self) -> List[Dict]:
        """Load all persona JSON files"""
        personas = []

        if not self.personas_dir.exists():
            print(f"ERROR: Personas directory not found: {self.personas_dir}")
            return personas

        for json_file in sorted(self.personas_dir.glob("*.json")):
            try:
                with open(json_file, "r", encoding="utf-8") as f:
                    persona = json.load(f)
                    personas.append(persona)
            except Exception as e:
                print(f"ERROR loading {json_file}: {e}")

        return personas

    def check_reference_images(self, persona: Dict) -> Tuple[bool, List[str]]:
        """Check if reference images exist for a character"""
        char_id = persona["character_id"]
        name = persona["name"]

        required_images = [
            f"{char_id}_face_01.png",
            f"{char_id}_face_02.png",
            f"{char_id}_face_03.png",
        ]

        missing = []
        found = []

        for img_name in required_images:
            img_path = self.ref_images_dir / img_name
            if img_path.exists():
                found.append(img_name)
            else:
                missing.append(img_name)

        return len(missing) == 0, missing

    def create_organization_guide(self):
        """Create a markdown guide for organizing reference images"""
        personas = self.get_all_personas()

        guide_content = """# Reference Image Organization Guide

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

"""

        # Add status for each character
        guide_content += "| Character | ID | Image 1 | Image 2 | Image 3 | Status |\\n"
        guide_content += "|-----------|-----|---------|---------|---------|--------|\\n"

        all_complete = True
        total_found = 0
        total_needed = len(personas) * 3

        for persona in personas:
            char_id = persona["character_id"]
            name = persona["name"]

            required_images = [
                f"{char_id}_face_01.png",
                f"{char_id}_face_02.png",
                f"{char_id}_face_03.png",
            ]

            status_icons = []
            found_count = 0

            for img_name in required_images:
                img_path = self.ref_images_dir / img_name
                if img_path.exists():
                    status_icons.append("[OK]")
                    found_count += 1
                    total_found += 1
                else:
                    status_icons.append("[MISSING]")
                    all_complete = False

            overall_status = "COMPLETE" if found_count == 3 else f"{found_count}/3"

            guide_content += f"| {name} | {char_id} | {status_icons[0]} | {status_icons[1]} | {status_icons[2]} | {overall_status} |\\n"

        guide_content += f"\\n## Summary\\n\\n"
        guide_content += f"**Total Progress:** {total_found}/{total_needed} images ({(total_found / total_needed * 100):.1f}%)\\n\\n"

        if all_complete:
            guide_content += (
                "*** ALL REFERENCE IMAGES READY! *** You can start batch generation.\\n"
            )
        else:
            guide_content += f"**MISSING IMAGES:** {total_needed - total_found} images still needed\\n"
            guide_content += "\\nPlease add the missing reference images before running batch generation.\\n"

        guide_content += """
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

"""

        # Add ethnicity/features table
        guide_content += (
            "| Character | Ethnicity | Skin Tone | Hair | Eyes | Key Features |\\n"
        )
        guide_content += (
            "|-----------|-----------|-----------|------|------|--------------|\\n"
        )

        for persona in personas[:10]:  # First 10 for brevity
            name = persona["name"]
            physical = persona.get("physical_description", {})

            ethnicity = persona.get("ethnicity", "N/A")
            skin = physical.get("skin_tone", "N/A")
            hair = physical.get("hair", {}).get("color", "N/A")
            eyes = physical.get("eyes", {}).get("color", "N/A")
            features = physical.get("distinctive_features", "N/A")[:30]

            guide_content += f"| {name} | {ethnicity} | {skin} | {hair} | {eyes} | {features}... |\\n"

        guide_content += (
            "\\n*(See persona JSON files for complete details on all 21 characters)*\\n"
        )

        guide_content += """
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
"""

        # Save guide
        guide_path = self.base_dir / "docs" / "REFERENCE_IMAGES_GUIDE.md"
        with open(guide_path, "w", encoding="utf-8") as f:
            f.write(guide_content)

        print(f"\\nGuide created: {guide_path}")
        return guide_path

    def print_status_report(self):
        """Print a console status report"""
        personas = self.get_all_personas()

        print("\\n" + "=" * 70)
        print("REFERENCE IMAGE STATUS REPORT")
        print("=" * 70)

        complete_count = 0
        partial_count = 0
        missing_count = 0

        for persona in personas:
            char_id = persona["character_id"]
            name = persona["name"]

            is_complete, missing = self.check_reference_images(persona)

            if is_complete:
                complete_count += 1
                status = "COMPLETE"
            elif len(missing) < 3:
                partial_count += 1
                status = f"PARTIAL ({3 - len(missing)}/3)"
            else:
                missing_count += 1
                status = "MISSING"

            print(f"{char_id} {name:<25} {status}")

            if missing:
                for img in missing:
                    print(f"    - Missing: {img}")

        print("=" * 70)
        print(
            f"SUMMARY: {complete_count} Complete | {partial_count} Partial | {missing_count} Missing"
        )
        print(
            f"Total Images: {(complete_count * 3) + (partial_count * 1)}/{len(personas) * 3}"
        )
        print("=" * 70)

        if complete_count == len(personas):
            print("\\n*** ALL CHARACTERS READY FOR BATCH GENERATION! ***")
        else:
            print(
                f"\\n>>> Add {((len(personas) * 3) - (complete_count * 3 + partial_count * 1))} more reference images to proceed"
            )


def main():
    organizer = ReferenceImageOrganizer()

    print("REFERENCE IMAGE ORGANIZATION TOOL")
    print("=" * 70)

    # Create documentation
    print("\\nCreating organization guide...")
    guide_path = organizer.create_organization_guide()
    print(f"Guide saved to: {guide_path}")

    # Print status
    print("\\nChecking current status...")
    organizer.print_status_report()

    print("\\nNext Steps:")
    print("  1. Review the guide: docs/REFERENCE_IMAGES_GUIDE.md")
    print("  2. Place 3 reference images per character in input/reference_images/")
    print("  3. Run this script again to verify all images are present")
    print("  4. Proceed to batch generation")


if __name__ == "__main__":
    main()
