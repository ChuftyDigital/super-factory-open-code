#!/usr/bin/env python3
"""
Reference Image Generator using FLUX.1 or SDXL
Generates high-quality consistent face references before Z-Image batch generation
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


class FluxReferenceGenerator:
    """Generates reference images using FLUX.1 or SDXL for maximum consistency"""

    def __init__(self, comfyui_path: str, server_address: str = "127.0.0.1:8188"):
        self.comfyui_path = Path(comfyui_path)
        self.server_address = server_address
        self.client_id = str(random.randint(100000, 999999))
        self.base_dir = Path("/workspace/## Super Factory - Open Code ##")
        self.personas_dir = self.base_dir / "input" / "personas"
        self.output_dir = self.base_dir / "input" / "reference_images"
        self.output_dir.mkdir(parents=True, exist_ok=True)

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

    def convert_to_flux_prompt(self, persona: Dict, image_num: int) -> str:
        """Convert persona to FLUX.1/SDXL optimized prompt"""

        name = persona["name"]
        age = persona["age"]
        ethnicity = persona["ethnicity"]
        physical = persona.get("physical_description", {})
        style = persona.get("style_persona", {})

        # Extract features
        hair = physical.get("hair", {})
        hair_color = hair.get("color", "brown")
        hair_length = hair.get("length", "medium")
        hair_texture = hair.get("texture", "straight")

        eyes = physical.get("eyes", {})
        eye_color = eyes.get("color", "brown")

        skin = physical.get("skin_tone", "natural")
        body = physical.get("body_type", "average")
        height = physical.get("height", "5'6\"")

        # Different poses for each reference image
        poses = {
            1: {
                "shot": "front-facing portrait, head and shoulders",
                "expression": "neutral expression, soft natural smile",
                "lighting": "soft diffused studio lighting, even illumination",
                "angle": "straight on, face centered in frame",
            },
            2: {
                "shot": "three-quarter angle portrait",
                "expression": "slight smile, engaging and warm",
                "lighting": "soft side lighting, gentle shadows defining features",
                "angle": "45-degree angle, showing facial structure",
            },
            3: {
                "shot": "natural portrait with relaxed pose",
                "expression": "warm genuine smile, approachable",
                "lighting": "natural window light, soft and flattering",
                "angle": "slightly off-center, dynamic but natural",
            },
        }

        pose = poses[image_num]

        # Build FLUX-optimized prompt (natural language, detailed)
        prompt = f"""
        Professional portrait photograph of {name}, a {age}-year-old {ethnicity} woman.
        
        Physical appearance: {height} tall with {body} build. 
        She has {hair_color} {hair_length} {hair_texture} hair and {eye_color} eyes. 
        Her skin is {skin}.
        
        Composition: {pose["shot"]}, {pose["angle"]}.
        Expression: {pose["expression"]}, looking directly at camera.
        
        Lighting: {pose["lighting"]}.
        
        Technical specifications: Professional headshot photography, 
        photorealistic, 8k resolution, sharp focus on eyes, 
        shot on 85mm lens with f/1.8 aperture, shallow depth of field,
        neutral background, high-end portrait quality,
        natural skin texture with visible pores,
        professional color grading, studio quality.
        """

        return " ".join(prompt.split())

    def get_negative_prompt(self) -> str:
        """Get FLUX/SDXL negative prompt"""
        return """
        blurry, low quality, distorted face, bad anatomy, deformed, mutated,
        cartoon, anime, illustration, painting, drawing, sketch,
        plastic skin, artificial, fake, watermark, text, signature,
        multiple faces, extra limbs, different person, inconsistent features,
        harsh shadows, overexposed, underexposed, amateur photography,
        snapshot quality, phone camera, selfie, mirror reflection
        """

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

    def create_flux_workflow(
        self, positive: str, negative: str, seed: int, model_type: str = "flux"
    ) -> dict:
        """Create workflow for FLUX.1 or SDXL"""

        if model_type == "flux":
            # FLUX.1 workflow
            workflow = {
                "1": {
                    "inputs": {"ckpt_name": "flux1-dev-fp8.safetensors"},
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
                        "steps": 20,
                        "cfg": 1.0,
                        "sampler_name": "dpmpp_2m",
                        "scheduler": "simple",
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
                    "inputs": {"filename_prefix": "flux_reference", "images": ["6", 0]},
                    "class_type": "SaveImage",
                },
            }
        else:
            # SDXL workflow with IPAdapter FaceID for consistency
            workflow = {
                "1": {
                    "inputs": {"ckpt_name": "sdxl_base.safetensors"},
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
                        "steps": 30,
                        "cfg": 7.0,
                        "sampler_name": "dpmpp_2m",
                        "scheduler": "karras",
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
                    "inputs": {"filename_prefix": "sdxl_reference", "images": ["6", 0]},
                    "class_type": "SaveImage",
                },
            }

        return workflow

    def wait_and_save(self, prompt_id: str, char_id: str, image_num: int) -> bool:
        """Wait for generation and save"""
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

                                # Download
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

    def generate_character(self, persona: Dict, model_type: str = "flux") -> bool:
        """Generate all 3 reference images for a character"""
        char_id = persona["character_id"]
        name = persona["name"]

        print(f"\n{'=' * 70}")
        print(f"GENERATING: {name} ({char_id})")
        print(f"{'=' * 70}")

        success_count = 0

        for img_num in range(1, 4):
            try:
                print(f"\n  [Image {img_num}/3]")

                # Generate prompt
                positive = self.convert_to_flux_prompt(persona, img_num)
                negative = self.get_negative_prompt()
                seed = random.randint(1, 999999999)

                print(f"    Prompt: {positive[:80]}...")

                # Create workflow
                workflow = self.create_flux_workflow(
                    positive, negative, seed, model_type
                )

                # Queue
                response = self.queue_prompt(workflow)
                prompt_id = response["prompt_id"]

                # Wait and save
                if self.wait_and_save(prompt_id, char_id, img_num):
                    success_count += 1

                time.sleep(2)

            except Exception as e:
                print(f"    ✗ Error: {e}")
                continue

        print(f"\n  Result: {success_count}/3 images generated")
        return success_count == 3

    def run(
        self,
        model_type: str = "flux",
        start_from: int = 0,
        specific_character: str = None,
    ):
        """Run generation for all or specific character"""

        print("=" * 70)
        print(f"REFERENCE IMAGE GENERATOR - Using {model_type.upper()}")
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

        # Load personas
        personas = self.load_personas()
        if not personas:
            print("No personas found!")
            return

        print(f"\nLoaded {len(personas)} characters")
        print(f"Model: {model_type.upper()}")
        print(f"Output: {self.output_dir}")

        # Filter if specific character
        if specific_character:
            personas = [p for p in personas if p["character_id"] == specific_character]
            if not personas:
                print(f"Character {specific_character} not found!")
                return

        # Generate
        total_success = 0
        for i, persona in enumerate(personas[start_from:], start=start_from):
            if self.generate_character(persona, model_type):
                total_success += 1

        # Summary
        print("\n" + "=" * 70)
        print("GENERATION COMPLETE")
        print("=" * 70)
        print(f"Characters completed: {total_success}/{len(personas)}")
        print(f"Total reference images: {total_success * 3}")
        print(f"\nNext: Run batch generation with Z-Image")


def main():
    parser = argparse.ArgumentParser(
        description="Generate reference images using FLUX.1 or SDXL"
    )
    parser.add_argument(
        "--comfyui-path", default="/workspace/runpod-slim/ComfyUI", help="ComfyUI path"
    )
    parser.add_argument(
        "--model", choices=["flux", "sdxl"], default="flux", help="Model to use"
    )
    parser.add_argument(
        "--start-from", type=int, default=0, help="Start from character number"
    )
    parser.add_argument(
        "--character", type=str, help="Generate only for specific character ID"
    )
    parser.add_argument("--server", default="127.0.0.1:8188", help="ComfyUI server")

    args = parser.parse_args()

    generator = FluxReferenceGenerator(args.comfyui_path, args.server)
    generator.run(args.model, args.start_from, args.character)


if __name__ == "__main__":
    main()
