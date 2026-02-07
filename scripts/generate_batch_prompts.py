#!/usr/bin/env python3
"""
Generate Batch Prompt Files for Automated ComfyUI Workflow
Creates separate .txt files for each pose type that WAS Node Suite can load
"""

import json
from pathlib import Path
from typing import Dict, List


class BatchPromptGenerator:
    def __init__(self):
        self.base_dir = Path("/workspace/## Super Factory - Open Code ##")
        self.personas_dir = self.base_dir / "input" / "personas"
        self.output_dir = self.base_dir / "input"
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

    def create_flux_prompt(self, persona: Dict, pose_type: str) -> str:
        """Create FLUX-optimized prompt for a specific pose"""

        name = persona["name"]
        age = persona["age"]
        ethnicity = persona["ethnicity"]
        nationality = persona["nationality"]
        physical = persona.get("physical_description", {})

        hair = physical.get("hair", {})
        eyes = physical.get("eyes", {})

        # Pose-specific settings
        poses = {
            "front": {
                "shot": "front-facing portrait, head and shoulders, face centered in frame",
                "expression": "neutral expression, soft natural smile, looking directly at camera",
                "lighting": "soft diffused studio lighting from front, even illumination",
                "angle": "straight on, symmetrical composition",
            },
            "angle": {
                "shot": "three-quarter angle portrait, head turned showing facial structure",
                "expression": "slight smile, engaging and warm, confident look",
                "lighting": "soft side lighting with gentle shadows defining cheekbones",
                "angle": "45-degree angle, showing depth and dimension",
            },
            "natural": {
                "shot": "natural portrait with relaxed pose, candid style",
                "expression": "warm genuine smile, approachable and friendly",
                "lighting": "natural window light, soft and flattering, subtle shadows",
                "angle": "slightly off-center, dynamic but natural positioning",
            },
        }

        pose = poses[pose_type]

        # FLUX-optimized prompt (natural language, detailed)
        prompt = f"""Professional portrait photograph of {name}, a {age}-year-old {ethnicity} woman with {nationality} heritage.

Physical Appearance: {physical.get("height", "5'6\"")} tall with {physical.get("body_type", "average")} build. 
She has {hair.get("color", "brown")} {hair.get("length", "medium")} {hair.get("texture", "straight")} hair. 
Her eyes are {eyes.get("color", "brown")} and {eyes.get("shape", "almond")}-shaped. 
Her skin tone is {physical.get("skin_tone", "natural")}.
{physical.get("distinctive_features", "")}

Composition: {pose["shot"]}, {pose["angle"]}.
Expression: {pose["expression"]}.

Lighting: {pose["lighting"]}.

Technical Specifications: Professional headshot photography, photorealistic 8k resolution, 
exceptional detail in skin texture with visible pores, sharp focus on eyes, 
shot on 85mm portrait lens with f/1.8 aperture, shallow depth of field isolating subject, 
clean neutral background, high-end editorial portrait quality, professional color grading, 
studio quality lighting setup, crisp details, natural skin tones."""

        return " ".join(prompt.split())

    def generate_batch_files(self):
        """Generate separate prompt files for each pose type"""
        personas = self.load_personas()

        print(f"Generating batch prompt files for {len(personas)} characters...")

        # Create separate files for each pose
        poses = ["front", "angle", "natural"]

        for pose in poses:
            lines = []
            for persona in personas:
                char_id = persona["character_id"]
                name = persona["name"]
                prompt = self.create_flux_prompt(persona, pose)

                # Add separator line with character info
                lines.append(f"### {char_id} | {name} ###")
                lines.append(prompt)
                lines.append("")  # Empty line between prompts

            # Save to file
            output_file = self.output_dir / f"prompts_batch_{pose}.txt"
            with open(output_file, "w", encoding="utf-8") as f:
                f.write("\n".join(lines))

            print(f"✓ Created: {output_file.name} ({len(personas)} prompts)")

        # Create a simple index file
        index_file = self.output_dir / "prompts_index.txt"
        with open(index_file, "w", encoding="utf-8") as f:
            f.write("CHARACTER INDEX - For Manual Reference\n")
            f.write("=" * 70 + "\n\n")
            for i, persona in enumerate(personas, 1):
                f.write(f"{i:2d}. {persona['character_id']}: {persona['name']}\n")

        print(f"\n✓ Created: prompts_index.txt")
        print(f"\n{'=' * 70}")
        print("FILES CREATED:")
        print(f"  input/prompts_batch_front.txt - Front-facing portraits")
        print(f"  input/prompts_batch_angle.txt - Three-quarter angles")
        print(f"  input/prompts_batch_natural.txt - Natural expressions")
        print(f"  input/prompts_index.txt - Character list")
        print(f"{'=' * 70}")
        print("\nUSAGE OPTIONS:")
        print("\n1. AUTOMATED (with WAS Node Suite):")
        print("   - Install: bash scripts/install_was_nodes.sh")
        print("   - Load: workflows/flux_automated_reference_generator.json")
        print("   - Set 'Character Selector' to character number (1-21)")
        print("   - Click Queue Prompt - generates all 3 images automatically")
        print("\n2. MANUAL (copy-paste):")
        print("   - Open input/prompts_batch_*.txt files")
        print("   - Copy prompts one by one into ComfyUI")
        print("   - Use: workflows/flux_reference_generator.json")
        print(f"{'=' * 70}")


if __name__ == "__main__":
    gen = BatchPromptGenerator()
    gen.generate_batch_files()
