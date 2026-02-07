#!/usr/bin/env python3
"""
Reference Image Generator - FIXED VERSION
Generates 3 reference face images using Z-Image
"""

import json
import os
import sys
import time
import random
import requests
import argparse
from pathlib import Path
from typing import Dict, List


class ReferenceGenerator:
    def __init__(self, comfyui_path: str, server: str = "127.0.0.1:8188"):
        self.comfyui_path = Path(comfyui_path)
        self.server = server
        self.base_dir = Path("/workspace/## Super Factory - Open Code ##")
        self.personas_dir = self.base_dir / "input" / "personas"
        self.output_dir = self.base_dir / "input" / "reference_images"
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def load_personas(self):
        personas = []
        if not self.personas_dir.exists():
            print(f"ERROR: {self.personas_dir} not found")
            return personas

        for json_file in sorted(self.personas_dir.glob("char_*.json")):
            try:
                with open(json_file, "r", encoding="utf-8") as f:
                    personas.append(json.load(f))
            except Exception as e:
                print(f"Error loading {json_file}: {e}")
        return personas

    def create_prompt(self, persona: Dict, img_num: int) -> str:
        """Create Z-Image style prompt"""
        name = persona["name"]
        age = persona["age"]
        ethnicity = persona["ethnicity"]
        physical = persona.get("physical_description", {})

        hair = physical.get("hair", {})
        eyes = physical.get("eyes", {})

        # Different angles
        angles = {
            1: "front-facing portrait, neutral expression, soft studio lighting",
            2: "three-quarter angle, slight smile, side lighting",
            3: "natural pose, warm smile, window light",
        }

        prompt = f"""
        Professional portrait of {name}, {age}-year-old {ethnicity} woman.
        {hair.get("color", "brown")} {hair.get("length", "medium")} hair, 
        {eyes.get("color", "brown")} eyes, {physical.get("skin_tone", "natural")} skin.
        {angles[img_num]}.
        Photorealistic, 8k, professional photography, sharp focus, 
        neutral background, headshot quality.
        """
        return " ".join(prompt.split())

    def send_to_comfyui(
        self, prompt_text: str, seed: int, use_turbo: bool = False
    ) -> bool:
        """Send generation request to ComfyUI"""
        try:
            # Determine model
            if use_turbo:
                model_file = "z_image_turbo_bf16.safetensors"
                steps = 8
            else:
                model_file = "z_image_bf16.safetensors"
                steps = 12

            # Check model exists
            model_path = self.comfyui_path / "models" / "checkpoints" / model_file
            if not model_path.exists():
                print(f"    Model not found: {model_file}")
                # Try alternative location
                alt_paths = [
                    self.comfyui_path / "models" / "checkpoints" / model_file,
                    Path("/workspace/runpod-slim/ComfyUI/models/checkpoints")
                    / model_file,
                    Path("/workspace/ComfyUI/models/checkpoints") / model_file,
                ]
                found = False
                for alt in alt_paths:
                    if alt.exists():
                        print(f"    Found at: {alt}")
                        found = True
                        break
                if not found:
                    print(f"    ERROR: Cannot find {model_file}")
                    return False

            # Simple workflow
            workflow = {
                "1": {
                    "inputs": {"ckpt_name": model_file},
                    "class_type": "CheckpointLoaderSimple",
                },
                "2": {"inputs": {"text": prompt_text}, "class_type": "CLIPTextEncode"},
                "3": {
                    "inputs": {
                        "text": "blurry, low quality, cartoon, anime, distorted, bad anatomy"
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
                    "inputs": {"filename_prefix": "reference", "images": ["6", 0]},
                    "class_type": "SaveImage",
                },
            }

            # Send to ComfyUI
            client_id = str(random.randint(10000, 99999))
            payload = {"prompt": workflow, "client_id": client_id}

            print(f"    Sending to ComfyUI (model: {model_file}, steps: {steps})...")

            response = requests.post(
                f"http://{self.server}/prompt", json=payload, timeout=30
            )
            response.raise_for_status()
            result = response.json()

            prompt_id = result.get("prompt_id")
            print(f"    Queued: {prompt_id}")

            # Wait and retrieve
            return self.wait_for_image(prompt_id)

        except Exception as e:
            print(f"    Error: {e}")
            return False

    def wait_for_image(self, prompt_id: str) -> bool:
        """Wait for image generation"""
        max_wait = 600
        waited = 0

        print("    Waiting", end="", flush=True)
        while waited < max_wait:
            try:
                response = requests.get(
                    f"http://{self.server}/history/{prompt_id}", timeout=10
                )
                history = response.json()

                if prompt_id in history:
                    outputs = history[prompt_id].get("outputs", {})
                    for node_id, node_out in outputs.items():
                        if "images" in node_out:
                            for img in node_out["images"]:
                                filename = img["filename"]
                                # Download
                                img_response = requests.get(
                                    f"http://{self.server}/view",
                                    params={
                                        "filename": filename,
                                        "subfolder": img.get("subfolder", ""),
                                        "type": img["type"],
                                    },
                                    timeout=60,
                                )
                                if img_response.status_code == 200:
                                    print(f"\n    ✓ Image generated: {filename}")
                                    return True

            except Exception as e:
                pass

            time.sleep(2)
            waited += 2
            print(".", end="", flush=True)

        print("\n    ✗ Timeout")
        return False

    def generate_character(self, persona: Dict, use_turbo: bool = False) -> bool:
        """Generate 3 images for one character"""
        char_id = persona["character_id"]
        name = persona["name"]

        print(f"\n{'=' * 60}")
        print(f"Character: {name} ({char_id})")
        print(f"Model: {'Turbo' if use_turbo else 'Base'}")
        print(f"{'=' * 60}")

        success = 0
        for i in range(1, 4):
            print(f"\n  [Image {i}/3]")
            prompt = self.create_prompt(persona, i)
            seed = random.randint(1, 999999999)

            print(f"    {prompt[:80]}...")

            if self.send_to_comfyui(prompt, seed, use_turbo):
                success += 1

            time.sleep(1)

        print(f"\n  Result: {success}/3 images")
        return success == 3

    def run(
        self, character_id: str = None, use_turbo: bool = False, start_from: int = 0
    ):
        """Main run function"""
        print("=" * 60)
        print("REFERENCE IMAGE GENERATOR")
        print(f"Using: Z-Image {'Turbo' if use_turbo else 'Base'}")
        print("=" * 60)

        # Test connection
        try:
            response = requests.get(f"http://{self.server}/system_stats", timeout=5)
            print("✓ ComfyUI connected")
        except:
            print("✗ ComfyUI not running")
            return

        # Load personas
        personas = self.load_personas()
        if not personas:
            print("No personas found!")
            return

        print(f"Found {len(personas)} characters\n")

        # Filter
        if character_id:
            personas = [p for p in personas if p["character_id"] == character_id]
            if not personas:
                print(f"Character {character_id} not found")
                return

        # Generate
        total = 0
        for i, persona in enumerate(personas[start_from:], start=start_from):
            if self.generate_character(persona, use_turbo):
                total += 1

        print(f"\n{'=' * 60}")
        print(f"COMPLETE: {total}/{len(personas)} characters")
        print(f"{'=' * 60}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--comfyui-path", default="/workspace/runpod-slim/ComfyUI")
    parser.add_argument("--character", help="Specific character ID")
    parser.add_argument("--turbo", action="store_true", help="Use Turbo")
    parser.add_argument("--start-from", type=int, default=0)
    parser.add_argument("--server", default="127.0.0.1:8188")

    args = parser.parse_args()

    gen = ReferenceGenerator(args.comfyui_path, args.server)
    gen.run(args.character, args.turbo, args.start_from)


if __name__ == "__main__":
    main()
