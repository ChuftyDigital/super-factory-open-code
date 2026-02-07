#!/usr/bin/env python3
"""
Automated Reference Image Generator
Generates 3 reference face images for each character using ComfyUI API
"""

import json
import os
import sys
import time
import random
import requests
import urllib3
from pathlib import Path
from datetime import datetime
from typing import Dict, List
import argparse

# Disable SSL warnings for proxies
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


class AutomatedReferenceGenerator:
    """Automatically generates reference images via ComfyUI API"""

    def __init__(self, server_url: str, comfyui_path: str):
        self.server_url = server_url.replace("https://", "").replace("http://", "")
        self.base_url = f"https://{self.server_url}"
        self.comfyui_path = Path(comfyui_path)
        self.base_dir = Path("/workspace/## Super Factory - Open Code ##")
        self.personas_dir = self.base_dir / "input" / "personas"
        self.output_dir = self.base_dir / "input" / "reference_images"
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Track generated images
        self.generated_images = []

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

    def create_prompt(self, persona: Dict, image_num: int) -> str:
        """Create detailed prompt for reference image"""

        name = persona["name"]
        age = persona["age"]
        ethnicity = persona["ethnicity"]
        nationality = persona["nationality"]
        physical = persona.get("physical_description", {})

        # Extract features
        hair = physical.get("hair", {})
        hair_color = hair.get("color", "brown")
        hair_length = hair.get("length", "medium")
        hair_texture = hair.get("texture", "straight")

        eyes = physical.get("eyes", {})
        eye_color = eyes.get("color", "brown")

        skin_tone = physical.get("skin_tone", "natural")
        body_type = physical.get("body_type", "average")
        height = physical.get("height", "5'6\"")
        distinctive = physical.get("distinctive_features", "")

        # Different angles for each reference
        angles = {
            1: {
                "shot": "front-facing portrait, head and shoulders visible, face centered",
                "expression": "neutral expression with soft natural smile, looking directly at camera",
                "lighting": "soft diffused studio lighting from front, even illumination on face",
            },
            2: {
                "shot": "three-quarter angle portrait, head turned slightly to show facial structure",
                "expression": "slight smile, engaging and warm expression",
                "lighting": "soft side lighting creating gentle shadows defining cheekbones",
            },
            3: {
                "shot": "natural portrait with relaxed pose",
                "expression": "warm genuine smile showing approachability",
                "lighting": "natural window light, soft and flattering on skin",
            },
        }

        pose = angles[image_num]

        prompt = f"""
        Professional portrait photograph of {name}, a {age}-year-old {ethnicity} woman from {nationality} heritage.
        Physical appearance: {height} tall with {body_type} build. 
        She has {hair_color} {hair_length} {hair_texture} hair and {eye_color} eyes. 
        Her skin tone is {skin_tone}. {distinctive}.
        
        Composition: {pose["shot"]}.
        Expression: {pose["expression"]}.
        Lighting: {pose["lighting"]}.
        
        Technical quality: Professional headshot photography, photorealistic portrait, 
        8k resolution, sharp focus on eyes and facial features, shot on Sony A7R IV with 85mm f/1.8 lens,
        shallow depth of field with beautiful background blur, clean neutral background,
        high-end portrait quality, natural skin texture with visible pores and imperfections,
        professional color grading, film grain texture, studio quality lighting setup.
        """

        return " ".join(prompt.split())

    def check_existing(self, char_id: str) -> List[int]:
        """Check which reference images already exist"""
        existing = []
        for i in range(1, 4):
            img_path = self.output_dir / f"{char_id}_face_{i:02d}.png"
            if img_path.exists() and img_path.stat().st_size > 100000:  # At least 100KB
                existing.append(i)
        return existing

    def generate_image(self, prompt: str, seed: int, filename: str) -> bool:
        """Generate single image via ComfyUI API"""

        try:
            # Check if already exists
            output_path = self.output_dir / filename
            if output_path.exists() and output_path.stat().st_size > 100000:
                print(f"    ✓ Already exists: {filename}")
                return True

            # Delete partial file if exists
            if output_path.exists():
                output_path.unlink()

            # Create workflow with separate VAE loader for Z-Image
            workflow = {
                "1": {
                    "inputs": {"ckpt_name": "z_image_bf16.safetensors"},
                    "class_type": "CheckpointLoaderSimple",
                },
                "2": {"inputs": {"text": prompt}, "class_type": "CLIPTextEncode"},
                "3": {
                    "inputs": {
                        "text": "blurry, low quality, cartoon, anime, distorted face, bad anatomy"
                    },
                    "class_type": "CLIPTextEncode",
                },
                "4": {
                    "inputs": {"width": 1024, "height": 1024, "batch_size": 1},
                    "class_type": "EmptyLatentImage",
                },
                "5": {
                    "inputs": {
                        "seed": seed,
                        "steps": 12,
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
                    "inputs": {"vae_name": "ae.safetensors"},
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

            # Submit to ComfyUI
            client_id = f"ref_gen_{random.randint(10000, 99999)}"
            payload = {"prompt": workflow, "client_id": client_id}

            print(f"    Submitting to ComfyUI...", end="", flush=True)

            response = requests.post(
                f"{self.base_url}/prompt", json=payload, verify=False, timeout=30
            )
            response.raise_for_status()
            result = response.json()

            prompt_id = result.get("prompt_id")
            print(f" queued: {prompt_id}")

            # Wait for completion
            return self.wait_and_save(prompt_id, filename)

        except Exception as e:
            print(f"    ✗ Error: {e}")
            return False

    def wait_and_save(self, prompt_id: str, filename: str) -> bool:
        """Wait for generation and save image"""
        max_wait = 300  # 5 minutes
        waited = 0

        print("    Waiting", end="", flush=True)

        while waited < max_wait:
            try:
                # Check history
                response = requests.get(
                    f"{self.base_url}/history/{prompt_id}", verify=False, timeout=10
                )
                history = response.json()

                if prompt_id in history:
                    outputs = history[prompt_id].get("outputs", {})

                    for node_id, node_output in outputs.items():
                        if "images" in node_output:
                            for img_data in node_output["images"]:
                                gen_filename = img_data["filename"]

                                # Download the image
                                img_response = requests.get(
                                    f"{self.base_url}/view",
                                    params={
                                        "filename": gen_filename,
                                        "subfolder": img_data.get("subfolder", ""),
                                        "type": img_data["type"],
                                    },
                                    verify=False,
                                    timeout=60,
                                )

                                if img_response.status_code == 200:
                                    # Save with correct filename
                                    output_path = self.output_dir / filename
                                    with open(output_path, "wb") as f:
                                        f.write(img_response.content)

                                    size_kb = len(img_response.content) / 1024
                                    print(
                                        f"\n    ✓ Saved: {filename} ({size_kb:.1f} KB)"
                                    )
                                    return True

            except Exception as e:
                pass

            time.sleep(2)
            waited += 2
            print(".", end="", flush=True)

        print("\n    ✗ Timeout waiting for generation")
        return False

    def generate_character(self, persona: Dict, skip_existing: bool = True) -> bool:
        """Generate all 3 reference images for a character"""
        char_id = persona["character_id"]
        name = persona["name"]

        print(f"\n{'=' * 70}")
        print(f"CHARACTER: {name} ({char_id})")
        print(f"{'=' * 70}")

        # Check existing
        existing = self.check_existing(char_id)
        if existing and skip_existing:
            print(f"  Already have {len(existing)}/3 images, skipping")
            return len(existing) == 3

        success_count = 0

        for img_num in range(1, 4):
            if img_num in existing and skip_existing:
                print(f"\n  [Image {img_num}/3] Already exists, skipping")
                success_count += 1
                continue

            print(f"\n  [Image {img_num}/3]")

            # Generate prompt
            prompt = self.create_prompt(persona, img_num)
            seed = random.randint(100000, 999999)
            filename = f"{char_id}_face_{img_num:02d}.png"

            print(f"    Prompt: {prompt[:100]}...")

            if self.generate_image(prompt, seed, filename):
                success_count += 1

            # Small delay between images
            time.sleep(1)

        print(f"\n  Result: {success_count}/3 images generated")
        return success_count == 3

    def run(self, specific_character: str = None, start_from: int = 0):
        """Main execution"""

        print("=" * 70)
        print("AUTOMATED REFERENCE IMAGE GENERATOR")
        print("=" * 70)
        print(f"Server: {self.base_url}")
        print(f"Output: {self.output_dir}")

        # Test connection
        print("\nTesting connection...")
        try:
            response = requests.get(
                f"{self.base_url}/system_stats", verify=False, timeout=5
            )
            stats = response.json()
            print(
                f"✓ Connected to ComfyUI {stats.get('system', {}).get('comfyui_version', 'unknown')}"
            )
        except Exception as e:
            print(f"✗ Cannot connect: {e}")
            return

        # Load personas
        personas = self.load_personas()
        if not personas:
            print("No personas found!")
            return

        print(f"\nFound {len(personas)} characters")

        # Filter if specific character
        if specific_character:
            personas = [p for p in personas if p["character_id"] == specific_character]
            if not personas:
                print(f"Character {specific_character} not found!")
                return

        # Generate
        total_success = 0
        total_partial = 0

        for i, persona in enumerate(personas[start_from:], start=start_from):
            remaining = len(personas) - i
            print(f"\n\nProgress: {i + 1}/{len(personas)} | Remaining: {remaining}")

            if self.generate_character(persona):
                total_success += 1
            else:
                total_partial += 1

        # Summary
        print("\n" + "=" * 70)
        print("GENERATION COMPLETE")
        print("=" * 70)
        print(f"Fully completed: {total_success}/{len(personas)} characters")
        print(f"Partial (some images): {total_partial}/{len(personas)} characters")
        print(f"\nTotal reference images: {(total_success * 3) + (total_partial * 2)}")
        print(f"Output directory: {self.output_dir}")
        print("\nYou can now run batch generation:")
        print(
            "  python scripts/batch_generator.py --persona input/personas/char_001_ISABELLA_REYES.json"
        )


def main():
    parser = argparse.ArgumentParser(
        description="Automatically generate reference images for all characters"
    )
    parser.add_argument(
        "--server",
        default="https://ckjfp30o1vyjlw-8188.proxy.runpod.net",
        help="ComfyUI server URL (with https://)",
    )
    parser.add_argument(
        "--comfyui-path",
        default="/workspace/runpod-slim/ComfyUI",
        help="Path to ComfyUI installation",
    )
    parser.add_argument(
        "--character", help="Generate only for specific character ID (e.g., char_001)"
    )
    parser.add_argument(
        "--start-from",
        type=int,
        default=0,
        help="Start from character number (0-indexed)",
    )

    args = parser.parse_args()

    generator = AutomatedReferenceGenerator(args.server, args.comfyui_path)
    generator.run(args.character, args.start_from)


if __name__ == "__main__":
    main()
