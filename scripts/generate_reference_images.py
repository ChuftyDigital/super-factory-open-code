#!/usr/bin/env python3
"""
Reference Image Generator
Generates 3 reference face images for each character using ComfyUI
This bootstraps the system by creating consistent reference images
"""

import json
import os
import sys
import time
import random
import requests
import websocket
import uuid
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import argparse

# Configuration
COMFYUI_SERVER = "127.0.0.1:8188"
WORKFLOW_FILE = "workflows/reference_generation_workflow.json"
OUTPUT_DIR = "input/reference_images"


class ReferenceImageGenerator:
    """Generates reference face images for all characters"""

    def __init__(self, comfyui_path: str, server_address: str = COMFYUI_SERVER):
        self.comfyui_path = Path(comfyui_path)
        self.server_address = server_address
        self.client_id = str(uuid.uuid4())
        self.base_dir = Path("/workspace/## Super Factory - Open Code ##")
        self.personas_dir = self.base_dir / "input" / "personas"
        self.output_dir = self.base_dir / OUTPUT_DIR
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def queue_prompt(self, prompt: dict) -> dict:
        """Send prompt to ComfyUI queue"""
        p = {"prompt": prompt, "client_id": self.client_id}
        data = json.dumps(p).encode("utf-8")
        headers = {"Content-Type": "application/json"}

        try:
            response = requests.post(
                f"http://{self.server_address}/prompt",
                data=data,
                headers=headers,
                timeout=30,
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error queueing prompt: {e}")
            raise

    def get_image(self, filename: str, subfolder: str, folder_type: str) -> bytes:
        """Retrieve generated image from server"""
        data = {"filename": filename, "subfolder": subfolder, "type": folder_type}

        try:
            response = requests.get(
                f"http://{self.server_address}/view", params=data, timeout=30
            )
            response.raise_for_status()
            return response.content
        except requests.exceptions.RequestException as e:
            print(f"Error getting image: {e}")
            raise

    def get_history(self, prompt_id: str) -> dict:
        """Get generation history for a prompt"""
        try:
            response = requests.get(
                f"http://{self.server_address}/history/{prompt_id}", timeout=30
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error getting history: {e}")
            raise

    def load_personas(self) -> List[Dict]:
        """Load all persona JSON files"""
        personas = []

        if not self.personas_dir.exists():
            print(f"ERROR: Personas directory not found: {self.personas_dir}")
            return personas

        for json_file in sorted(self.personas_dir.glob("char_*.json")):
            try:
                with open(json_file, "r", encoding="utf-8") as f:
                    persona = json.load(f)
                    personas.append(persona)
                    print(f"Loaded: {persona['name']} ({persona['character_id']})")
            except Exception as e:
                print(f"ERROR loading {json_file}: {e}")

        return personas

    def generate_reference_prompt(
        self, persona: Dict, image_num: int
    ) -> Tuple[str, str]:
        """Generate prompts for reference face image"""

        name = persona["name"]
        age = persona["age"]
        ethnicity = persona["ethnicity"]
        nationality = persona["nationality"]
        physical = persona.get("physical_description", {})

        # Extract physical traits
        hair = physical.get("hair", {})
        hair_color = hair.get("color", "brown")
        hair_length = hair.get("length", "medium")
        hair_texture = hair.get("texture", "straight")

        eyes = physical.get("eyes", {})
        eye_color = eyes.get("color", "brown")
        eye_shape = eyes.get("shape", "almond")

        skin_tone = physical.get("skin_tone", "natural")
        distinctive = physical.get("distinctive_features", "")

        # Different angles/expressions for each reference image
        if image_num == 1:
            # Front facing, neutral expression
            shot_desc = "Front-facing portrait, head and shoulders visible"
            expression = "neutral expression with soft natural smile"
            lighting = "soft diffused studio lighting from front"
            angle = "straight on, face centered"
        elif image_num == 2:
            # 3/4 angle
            shot_desc = "Three-quarter angle portrait, head turned slightly"
            expression = "slight smile, engaging look"
            lighting = "soft side lighting creating gentle shadows"
            angle = "45 degree angle showing facial structure"
        else:
            # Slightly different expression/lighting
            shot_desc = "Portrait with natural expression"
            expression = "warm genuine smile, approachable"
            lighting = "natural window light, soft and flattering"
            angle = "slightly off-center, dynamic composition"

        # Build positive prompt using Z-Image style
        positive = f"""
        Professional headshot portrait of {name}, a {age}-year-old {ethnicity} woman with {nationality} features.
        {shot_desc}, {angle}.
        
        Physical features: {hair_color} {hair_length} {hair_texture} hair, 
        {eye_color} {eye_shape} eyes, {skin_tone} skin tone.
        {distinctive}.
        
        Expression: {expression}, looking at camera, confident but approachable.
        
        Lighting: {lighting}, even illumination on face, no harsh shadows.
        
        Technical: Photorealistic portrait, 8k resolution, sharp focus on eyes,
        professional photography, shot on Sony A7R IV with 85mm f/1.8 lens,
        shallow depth of field, natural skin texture, film grain,
        neutral background, clean composition, high-end headshot quality.
        """

        # Negative prompt
        negative = """
        blurry, low quality, distorted face, bad anatomy, deformed, mutated,
        plastic skin, artificial, fake, watermark, text, cropped, worst quality,
        lowres, normal quality, jpeg artifacts, signature, username, duplicate,
        multiple faces, extra limbs, obscured face, sunglasses, heavy makeup,
        extreme expression, unnatural pose, cluttered background
        """

        return positive.strip(), negative.strip()

    def create_workflow(self, positive: str, negative: str, seed: int) -> dict:
        """Create ComfyUI workflow for reference generation"""

        # Simple workflow for face generation
        workflow = {
            "1": {
                "inputs": {"ckpt_name": "z_image_turbo_bf16.safetensors"},
                "class_type": "CheckpointLoaderSimple",
            },
            "2": {
                "inputs": {"text": positive},
                "class_type": "CLIPTextEncode",
                "_meta": {"title": "Positive Prompt"},
            },
            "3": {
                "inputs": {"text": negative},
                "class_type": "CLIPTextEncode",
                "_meta": {"title": "Negative Prompt"},
            },
            "4": {
                "inputs": {"width": 1024, "height": 1024, "batch_size": 1},
                "class_type": "EmptyLatentImage",
            },
            "5": {
                "inputs": {
                    "seed": seed,
                    "control_after_generate": "randomize",
                    "steps": 8,
                    "cfg": 1.0,
                    "sampler_name": "dpmpp_2m",
                    "scheduler": "beta",
                    "denoise": 1.0,
                    "model": ["1", 0],
                    "positive": ["2", 0],
                    "negative": ["3", 0],
                    "latent_image": ["4", 0],
                },
                "class_type": "KSampler",
            },
            "6": {
                "inputs": {"samples": ["5", 0], "vae_name": "ae.safetensors"},
                "class_type": "VAELoader",
            },
            "7": {
                "inputs": {"samples": ["5", 0], "vae": ["6", 0]},
                "class_type": "VAEDecode",
            },
            "8": {
                "inputs": {"filename_prefix": "reference_gen", "images": ["7", 0]},
                "class_type": "SaveImage",
            },
        }

        return workflow

    def wait_and_save(
        self, prompt_id: str, output_path: Path, char_id: str, image_num: int
    ):
        """Wait for generation and save image"""
        max_wait = 300  # 5 minutes max
        waited = 0

        print(f"    Waiting for generation...", end="", flush=True)

        while waited < max_wait:
            try:
                history = self.get_history(prompt_id)

                if prompt_id in history:
                    outputs = history[prompt_id].get("outputs", {})

                    for node_id, node_output in outputs.items():
                        if "images" in node_output:
                            for img_data in node_output["images"]:
                                filename = img_data["filename"]

                                # Get image from server
                                image_bytes = self.get_image(
                                    filename,
                                    img_data.get("subfolder", ""),
                                    img_data["type"],
                                )

                                # Save with correct naming
                                save_name = f"{char_id}_face_{image_num:02d}.png"
                                save_path = output_path / save_name

                                with open(save_path, "wb") as f:
                                    f.write(image_bytes)

                                size_mb = len(image_bytes) / (1024 * 1024)
                                print(f"\n    ✓ Saved: {save_name} ({size_mb:.1f} MB)")
                                return True

            except Exception as e:
                print(f"\n    Error: {e}")

            time.sleep(2)
            waited += 2
            print(".", end="", flush=True)

        print("\n    ✗ Timeout waiting for generation")
        return False

    def generate_character_references(self, persona: Dict) -> bool:
        """Generate all 3 reference images for a character"""
        char_id = persona["character_id"]
        name = persona["name"]

        print(f"\n{'=' * 70}")
        print(f"GENERATING REFERENCES: {name} ({char_id})")
        print(f"{'=' * 70}")

        success_count = 0

        for img_num in range(1, 4):
            try:
                print(f"\n  [Image {img_num}/3]")

                # Generate prompts
                positive, negative = self.generate_reference_prompt(persona, img_num)
                seed = random.randint(1, 999999999)

                # Show prompt summary
                print(f"    Prompt: {positive[:100]}...")

                # Create and queue workflow
                workflow = self.create_workflow(positive, negative, seed)
                response = self.queue_prompt(workflow)
                prompt_id = response["prompt_id"]

                print(f"    Queued: {prompt_id}")

                # Wait and save
                if self.wait_and_save(prompt_id, self.output_dir, char_id, img_num):
                    success_count += 1

                # Small delay between images
                time.sleep(2)

            except Exception as e:
                print(f"    ✗ Error: {e}")
                continue

        print(f"\n  Summary: {success_count}/3 images generated for {name}")
        return success_count == 3

    def generate_all_references(self, start_from: int = 0):
        """Generate reference images for all characters"""

        print("=" * 70)
        print("REFERENCE IMAGE GENERATION")
        print("Generating 3 face images for each of 21 characters")
        print("Total: 63 reference images")
        print("=" * 70)

        # Test connection
        print("\nTesting ComfyUI connection...")
        try:
            response = requests.get(
                f"http://{self.server_address}/system_stats", timeout=5
            )
            print("✓ Connected to ComfyUI")
        except:
            print("✗ Cannot connect to ComfyUI")
            print("  Make sure ComfyUI is running on port 8188")
            return

        # Load personas
        personas = self.load_personas()
        if not personas:
            print("No personas found!")
            return

        print(f"\nLoaded {len(personas)} characters")

        # Generate for each character
        total_success = 0
        total_failed = 0

        for i, persona in enumerate(personas[start_from:], start=start_from):
            remaining = len(personas) - i
            print(f"\n\nCharacter {i + 1}/{len(personas)} | Remaining: {remaining}")

            if self.generate_character_references(persona):
                total_success += 1
            else:
                total_failed += 1

            # Progress update
            print(
                f"\nProgress: {total_success} complete, {total_failed} partial/failed"
            )

        # Final summary
        print("\n" + "=" * 70)
        print("GENERATION COMPLETE")
        print("=" * 70)
        print(f"Characters completed: {total_success}/{len(personas)}")
        print(f"Total reference images: {total_success * 3}")
        print(f"Output directory: {self.output_dir}")
        print("\nNext step: Run batch generation with:")
        print(
            "  python scripts/batch_generator.py --persona input/personas/char_001_ISABELLA_REYES.json"
        )


def main():
    parser = argparse.ArgumentParser(
        description="Generate reference face images for all characters"
    )
    parser.add_argument(
        "--comfyui-path", default="/workspace/runpod-slim/ComfyUI", help="ComfyUI path"
    )
    parser.add_argument(
        "--server", default=COMFYUI_SERVER, help="ComfyUI server address"
    )
    parser.add_argument(
        "--start-from",
        type=int,
        default=0,
        help="Start from character number (0-indexed)",
    )
    parser.add_argument(
        "--character",
        type=str,
        help="Generate only for specific character ID (e.g., char_001)",
    )

    args = parser.parse_args()

    generator = ReferenceImageGenerator(args.comfyui_path, args.server)

    if args.character:
        # Generate for single character
        personas = generator.load_personas()
        target = next(
            (p for p in personas if p["character_id"] == args.character), None
        )
        if target:
            generator.generate_character_references(target)
        else:
            print(f"Character {args.character} not found!")
    else:
        # Generate for all
        generator.generate_all_references(start_from=args.start_from)


if __name__ == "__main__":
    main()
