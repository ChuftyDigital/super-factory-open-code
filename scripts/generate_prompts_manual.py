#!/usr/bin/env python3
"""
Generate Prompts for Manual Reference Creation
Creates text files with prompts ready to copy-paste into ComfyUI
"""

import json
from pathlib import Path
from typing import Dict, List


class PromptGenerator:
    def __init__(self):
        self.base_dir = Path("/workspace/## Super Factory - Open Code ##")
        self.personas_dir = self.base_dir / "input" / "personas"
        self.output_dir = self.base_dir / "generated_prompts"
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def load_personas(self) -> List[Dict]:
        personas = []
        for json_file in sorted(self.personas_dir.glob("char_*.json")):
            try:
                with open(json_file, "r", encoding="utf-8") as f:
                    personas.append(json.load(f))
            except Exception as e:
                print(f"Error loading {json_file}: {e}")
        return personas

    def create_prompts(self, persona: Dict) -> Dict[str, str]:
        """Create 3 prompts for each character"""

        name = persona["name"]
        age = persona["age"]
        ethnicity = persona["ethnicity"]
        nationality = persona["nationality"]
        physical = persona.get("physical_description", {})

        hair = physical.get("hair", {})
        eyes = physical.get("eyes", {})

        prompts = {}

        # Image 1: Front-facing
        prompts[
            "01_front"
        ] = f"""Professional portrait photograph of {name}, a {age}-year-old {ethnicity} woman from {nationality} heritage.

Physical: {physical.get("height", "5'6\"")} tall with {physical.get("body_type", "average")} build. 
{hair.get("color", "brown")} {hair.get("length", "medium")} {hair.get("texture", "straight")} hair, 
{eyes.get("color", "brown")} {eyes.get("shape", "almond")} eyes, 
{physical.get("skin_tone", "natural")} skin.
{physical.get("distinctive_features", "")}

Pose: Front-facing headshot, face centered, neutral expression with soft smile.
Lighting: Soft diffused studio lighting from front.
Technical: Photorealistic, 8k, sharp focus, 85mm lens, shallow depth of field, neutral background.

Negative: blurry, low quality, cartoon, anime, distorted, bad anatomy"""

        # Image 2: 3/4 angle
        prompts[
            "02_angle"
        ] = f"""Professional portrait photograph of {name}, a {age}-year-old {ethnicity} woman from {nationality} heritage.

Physical: {physical.get("height", "5'6\"")} tall with {physical.get("body_type", "average")} build. 
{hair.get("color", "brown")} {hair.get("length", "medium")} {hair.get("texture", "straight")} hair, 
{eyes.get("color", "brown")} {eyes.get("shape", "almond")} eyes, 
{physical.get("skin_tone", "natural")} skin.

Pose: Three-quarter angle, head turned showing facial structure, slight smile.
Lighting: Soft side lighting with gentle shadows.
Technical: Photorealistic, 8k, sharp focus, 85mm lens, shallow depth of field.

Negative: blurry, low quality, cartoon, anime, distorted, bad anatomy"""

        # Image 3: Natural
        prompts[
            "03_natural"
        ] = f"""Professional portrait photograph of {name}, a {age}-year-old {ethnicity} woman from {nationality} heritage.

Physical: {physical.get("height", "5'6\"")} tall with {physical.get("body_type", "average")} build. 
{hair.get("color", "brown")} {hair.get("length", "medium")} {hair.get("texture", "straight")} hair, 
{eyes.get("color", "brown")} {eyes.get("shape", "almond")} eyes, 
{physical.get("skin_tone", "natural")} skin.

Pose: Natural relaxed pose, warm genuine smile, approachable expression.
Lighting: Natural window light, soft and flattering.
Technical: Photorealistic, 8k, sharp focus, 85mm lens, shallow depth of field.

Negative: blurry, low quality, cartoon, anime, distorted, bad anatomy"""

        return prompts

    def generate_all(self):
        """Generate prompt files for all characters"""
        personas = self.load_personas()

        print(f"Generating prompts for {len(personas)} characters...")
        print(f"Output directory: {self.output_dir}")

        for persona in personas:
            char_id = persona["character_id"]
            name = persona["name"]

            prompts = self.create_prompts(persona)

            # Save to file
            filename = (
                self.output_dir / f"{char_id}_{name.replace(' ', '_')}_prompts.txt"
            )
            with open(filename, "w", encoding="utf-8") as f:
                f.write(f"CHARACTER: {name} ({char_id})\n")
                f.write("=" * 70 + "\n\n")

                for img_type, prompt in prompts.items():
                    f.write(f"\n{'=' * 70}\n")
                    f.write(f"IMAGE {img_type}\n")
                    f.write(f"{'=' * 70}\n")
                    f.write(f"\nSave as: {char_id}_face_{img_type[:2]}.png\n\n")
                    f.write(prompt)
                    f.write("\n\n")

            print(f"✓ Created: {filename.name}")

        # Create master list
        master_file = self.output_dir / "ALL_PROMPTS_MASTER_LIST.txt"
        with open(master_file, "w", encoding="utf-8") as f:
            f.write("MASTER PROMPT LIST - ALL CHARACTERS\n")
            f.write("=" * 70 + "\n\n")
            f.write(f"Total Characters: {len(personas)}\n")
            f.write(f"Total Images Needed: {len(personas) * 3}\n")
            f.write(f"\nOutput Directory: input/reference_images/\n\n")
            f.write("Naming Convention:\n")
            f.write("  char_XXX_face_01.png (front-facing)\n")
            f.write("  char_XXX_face_02.png (3/4 angle)\n")
            f.write("  char_XXX_face_03.png (natural)\n\n")
            f.write("=" * 70 + "\n\n")

            for persona in personas:
                f.write(f"{persona['character_id']}: {persona['name']}\n")

        print(f"\n✓ Master list: {master_file.name}")
        print(f"\nInstructions:")
        print("1. Open each prompt file")
        print("2. Copy-paste into ComfyUI positive prompt node")
        print("3. Generate image")
        print("4. Save as: char_XXX_face_01.png (etc)")
        print("5. Place in: input/reference_images/")


if __name__ == "__main__":
    gen = PromptGenerator()
    gen.generate_all()
