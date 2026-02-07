#!/usr/bin/env python3
"""
Reference Image Generator using Z-Image Base (Primary) / Turbo (Backup)
Generates 3 high-quality reference face images per character
Uses Z-Image Base for better quality references
"""

import json
import os
import sys
import time
import random
import requests
import argparse
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple


class ZImageReferenceGenerator:
    """Generates reference images using Z-Image Base (best quality)"""

    def __init__(self, comfyui_path: str, server_address: str = "127.0.0.1:8188"):
        self.comfyui_path = Path(comfyui_path)
        self.server_address = server_address
        self.client_id = str(random.randint(100000, 999999))
        self.base_dir = Path("/workspace/## Super Factory - Open Code ##")
        self.personas_dir = self.base_dir / "input" / "personas"
        self.output_dir = self.base_dir / "input" / "reference_images"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.use_turbo = False  # Flag to switch to turbo if base fails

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
            except Exception as e:
                print(f"ERROR loading {json_file}: {e}")

        return personas

    def convert_prompt(self, persona: Dict, image_num: int) -> Tuple[str, str]:
        """Convert persona to Z-Image optimized prompt"""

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
        body_type = physical.get("body_type", "average")
        height = physical.get("height", "5'6\"")
        distinctive = physical.get("distinctive_features", "")

        # Different angles/expressions for each reference image
        poses = {
            1: {
                "shot": "front-facing portrait, head and shoulders visible",
                "expression": "neutral expression with soft natural smile, looking directly at camera",
                "lighting": "soft diffused studio lighting from front, even illumination on face",
                "angle": "straight on, face centered in frame",
            },
            2: {
                "shot": "three-quarter angle portrait, head turned slightly to show facial structure",
                "expression": "slight smile, engaging and warm expression",
                "lighting": "soft side lighting creating gentle shadows that define cheekbones",
                "angle": "45 degree angle showing depth and dimension",
            },
            3: {
                "shot": "natural portrait with relaxed and approachable pose",
                "expression": "warm genuine smile showing approachability",
                "lighting": "natural window light, soft and flattering on skin",
                "angle": "slightly off-center, creating dynamic but natural composition",
            },
        }

        pose = poses[image_num]

        # Build Z-Image optimized prompt (natural sentence structure)
        positive = f"""
        Professional portrait photograph of {name}, a {age}-year-old {ethnicity} woman from {nationality} heritage.
        
        Physical appearance: {height} tall with {body_type} build. She has {hair_color} {hair_length} {hair_texture} hair and {eye_color} {eye_shape} eyes. Her skin tone is {skin_tone}. {distinctive}.
        
        Pose and composition: {pose["shot"]}, {pose["angle"]}.
        Expression: {pose["expression"]}.
        Lighting: {pose["lighting"]}.
        
        Technical quality: Professional headshot photography, photorealistic portrait, 
        8k resolution, sharp focus on eyes and facial features, shot on Sony A7R IV with 85mm f/1.8 lens,
        shallow depth of field with beautiful background blur, clean neutral background,
        high-end portrait quality, natural skin texture with visible pores and imperfections,
        professional color grading, film grain texture, studio quality lighting setup.
        """

        # Negative prompt for Z-Image
        negative = """
        blurry, low quality, distorted face, bad anatomy, deformed, mutated, cartoon, anime, illustration, 
        painting, drawing, sketch, plastic skin, artificial looking, fake, watermark, text, signature, 
        multiple faces, extra limbs, different person, inconsistent features, harsh shadows, overexposed, 
        underexposed, amateur photography, snapshot quality, phone camera, selfie, mirror reflection,
        heavy makeup, extreme expression, unnatural pose
        """

        return " ".join(positive.split()), " ".join(negative.split())

    def create_workflow(self, positive: str, negative: str, seed: int) -> dict:
        """Create Z-Image workflow - uses Base by default, Turbo if flagged"""

        # Use Base for quality, Turbo as backup
        if self.use_turbo:
            model_name = "z_image_turbo_bf16.safetensors"
            steps = 8
            print("    [Using Z-Image Turbo as backup]")
        else:
            model_name = "z_image_bf16.safetensors"
            steps = 12  # More steps for higher quality references

        workflow = {
            "1": {
                "inputs": {"ckpt_name": model_name},
                "class_type": "CheckpointLoaderSimple",
            },
            "2": {"inputs": {"text": positive}, "class_type": "CLIPTextEncode"},
            "3": {"inputs": {"text": negative}, "class_type": "CLIPTextEncode"},
            "4": {
                "inputs": {"width": 1024, "height": 1024, "batch_size": 1},
                "class_type": "EmptyLatentImage",
            },
            "5": {
                "inputs": {
                    "seed": seed,
                    "steps": steps,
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
                "inputs": {"samples": ["5", 0], "vae": ["1", 2]},
                "class_type": "VAEDecode",
            },
            "7": {
                "inputs": {"filename_prefix": "reference_gen", "images": ["6", 0]},
                "class_type": "SaveImage",
            },
        }

        return workflow

    def queue_prompt(self, workflow: dict) -> dict:
        """Send workflow to ComfyUI"""
        p = {"prompt": workflow, "client_id": self.client_id}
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
        except Exception as e:
            print(f"Error: {e}")
            raise

    def get_image(self, filename: str, subfolder: str, folder_type: str) -> bytes:
        """Retrieve image from ComfyUI"""
        data = {"filename": filename, "subfolder": subfolder, "type": folder_type}

        try:
            response = requests.get(
                f"http://{self.server_address}/view", params=data, timeout=60
            )
            response.raise_for_status()
            return response.content
        except Exception as e:
            print(f"Error getting image: {e}")
            raise

    def get_history(self, prompt_id: str) -> dict:
        """Get generation history"""
        try:
            response = requests.get(
                f"http://{self.server_address}/history/{prompt_id}", timeout=30
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error: {e}")
            raise

    def wait_and_save(self, prompt_id: str, char_id: str, image_num: int) -> bool:
        """Wait for generation and save image"""
        max_wait = 600  # 10 minutes
        waited = 0

        print("    Generating...", end="", flush=True)

        while waited < max_wait:
            try:
                history = self.get_history(prompt_id)

                if prompt_id in history:
                    outputs = history[prompt_id].get("outputs", {})

                    for node_id, node_output in outputs.items():
                        if "images" in node_output:
                            for img_data in node_output["images"]:
                                filename = img_data["filename"]

                                # Get image
                                image_bytes = self.get_image(
                                    filename,
                                    img_data.get("subfolder", ""),
                                    img_data["type"],
                                )

                                # Save
                                save_name = f"{char_id}_face_{image_num:02d}.png"
                                save_path = self.output_dir / save_name

                                with open(save_path, "wb") as f:
                                    f.write(image_bytes)

                                size_mb = len(image_bytes) / (1024 * 1024)
                                print(f"\n    ✓ Saved: {save_name} ({size_mb:.1f} MB)")
                                return True

            except Exception as e:
                pass

            time.sleep(3)
            waited += 3
            print(".", end="", flush=True)

        print("\n    ✗ Timeout")
        return False

    def generate_character(self, persona: Dict) -> bool:
        """Generate all 3 reference images for a character"""
        char_id = persona["character_id"]
        name = persona["name"]

        print(f"\n{'=' * 70}")
        print(f"GENERATING: {name} ({char_id})")
        print(f"Using: Z-Image Base (12 steps for quality)")
        print(f"{'=' * 70}")

        success_count = 0

        for img_num in range(1, 4):
            try:
                print(f"\n  [Image {img_num}/3]")

                # Generate prompts
                positive, negative = self.convert_prompt(persona, img_num)
                seed = random.randint(1, 999999999)

                print(f"    Prompt: {positive[:100]}...")

                # Create workflow
                workflow = self.create_workflow(positive, negative, seed)

                # Queue
                response = self.queue_prompt(workflow)
                prompt_id = response["prompt_id"]

                print(f"    Prompt ID: {prompt_id}")

                # Wait and save
                if self.wait_and_save(prompt_id, char_id, img_num):
                    success_count += 1

                time.sleep(2)

            except Exception as e:
                print(f"    ✗ Error: {e}")
                continue

        print(f"\n  Result: {success_count}/3 images generated for {name}")
        return success_count == 3

    def run(
        self,
        start_from: int = 0,
        specific_character: str = None,
        use_turbo: bool = False,
    ):
        """Run generation for all or specific character"""

        self.use_turbo = use_turbo

        print("=" * 70)
        print("Z-IMAGE REFERENCE IMAGE GENERATOR")
        if use_turbo:
            print("Mode: Z-Image Turbo (Backup/Fast)")
        else:
            print("Mode: Z-Image Base (Primary/Quality)")
        print("=" * 70)

        # Test connection
        print("\nTesting ComfyUI connection...")
        try:
            response = requests.get(
                f"http://{self.server_address}/system_stats", timeout=5
            )
            print("✓ Connected to ComfyUI")
        except:
            print("✗ ComfyUI not running")
            print("  Start ComfyUI first: python main.py --listen 0.0.0.0")
            return

        # Check models exist
        if not use_turbo:
            base_model = (
                self.comfyui_path
                / "models"
                / "checkpoints"
                / "z_image_bf16.safetensors"
            )
            if not base_model.exists():
                print(f"\n⚠ Z-Image Base not found!")
                print(f"  Expected: {base_model}")
                print(f"  Switching to Turbo mode...")
                self.use_turbo = True

        # Load personas
        personas = self.load_personas()
        if not personas:
            print("No personas found!")
            return

        print(f"\nLoaded {len(personas)} characters")
        print(f"Model: {'Z-Image Turbo' if self.use_turbo else 'Z-Image Base'}")
        print(f"Output: {self.output_dir}")

        # Filter if specific character
        if specific_character:
            personas = [p for p in personas if p["character_id"] == specific_character]
            if not personas:
                print(f"Character {specific_character} not found!")
                return

        # Generate
        total_success = 0
        total_failed = 0

        for i, persona in enumerate(personas[start_from:], start=start_from):
            remaining = len(personas) - i
            print(f"\n\nCharacter {i + 1}/{len(personas)} | Remaining: {remaining}")

            if self.generate_character(persona):
                total_success += 1
            else:
                total_failed += 1

            # Progress update
            print(
                f"\nProgress: {total_success} complete, {total_failed} partial/failed"
            )

        # Summary
        print("\n" + "=" * 70)
        print("GENERATION COMPLETE")
        print("=" * 70)
        print(f"Characters completed: {total_success}/{len(personas)}")
        print(f"Total reference images: {total_success * 3}")
        print(f"\nNext step: Run batch generation with:")
        print(
            "  python scripts/batch_generator.py --persona input/personas/char_001_ISABELLA_REYES.json"
        )


def main():
    parser = argparse.ArgumentParser(
        description="Generate reference images using Z-Image Base (primary) or Turbo (backup)"
    )
    parser.add_argument(
        "--comfyui-path", default="/workspace/runpod-slim/ComfyUI", help="ComfyUI path"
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
    parser.add_argument(
        "--turbo", action="store_true", help="Use Z-Image Turbo instead of Base"
    )
    parser.add_argument(
        "--server", default="127.0.0.1:8188", help="ComfyUI server address"
    )

    args = parser.parse_args()

    generator = ZImageReferenceGenerator(args.comfyui_path, args.server)
    generator.run(args.start_from, args.character, args.turbo)


if __name__ == "__main__":
    main()
