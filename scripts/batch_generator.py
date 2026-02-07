#!/usr/bin/env python3
"""
Master Character Generation Automation Script
Generates images across 4 lanes: SFW, Suggestive, Spicy, NSFW
Uses ComfyUI API for batch processing with Z-Image models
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
from typing import Dict, List, Optional
import argparse

# Configuration
COMFYUI_SERVER = "127.0.0.1:8188"  # Change if using RunPod or different host
WORKFLOW_FILE = "workflows/master_character_generation_workflow.json"
OUTPUT_DIR = "output"

# Content Lane Definitions
LANES = {
    "sfw": {
        "name": "Safe For Work",
        "description": "Professional, lifestyle, fashion content",
        "image_count": {
            "one_offs": 80,
            "bundles_3x": 10,  # 10 bundles × 3 = 30 images
            "bundles_5x": 10,  # 10 bundles × 5 = 50 images
            "bundles_10x": 4,  # 4 bundles × 10 = 40 images
        },
    },
    "suggestive": {
        "name": "Suggestive",
        "description": "Flirty, alluring, tasteful sensual content",
        "image_count": {
            "one_offs": 80,
            "bundles_3x": 10,
            "bundles_5x": 10,
            "bundles_10x": 4,
        },
    },
    "spicy": {
        "name": "Spicy",
        "description": "Provocative, steamy content",
        "image_count": {
            "one_offs": 80,
            "bundles_3x": 10,
            "bundles_5x": 10,
            "bundles_10x": 4,
        },
    },
    "nsfw": {
        "name": "NSFW",
        "description": "Adult content",
        "image_count": {
            "one_offs": 80,
            "bundles_3x": 10,
            "bundles_5x": 10,
            "bundles_10x": 4,
        },
    },
}


class ComfyUIClient:
    """Client for interacting with ComfyUI server"""

    def __init__(self, server_address: str):
        self.server_address = server_address
        self.client_id = str(uuid.uuid4())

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


class PromptGenerator:
    """Generates prompts based on persona and lane"""

    def __init__(self, persona_file: str):
        self.persona = self.load_persona(persona_file)
        self.templates = self.load_templates()

    def load_persona(self, persona_file: str) -> dict:
        """Load persona JSON file"""
        with open(persona_file, "r", encoding="utf-8") as f:
            return json.load(f)

    def load_templates(self) -> dict:
        """Load prompt templates for each lane"""
        templates_dir = Path("templates")
        templates = {}

        for lane in LANES.keys():
            template_file = templates_dir / f"{lane}_templates.json"
            if template_file.exists():
                with open(template_file, "r", encoding="utf-8") as f:
                    templates[lane] = json.load(f)

        return templates

    def generate_positive_prompt(
        self, lane: str, scenario_type: str, index: int
    ) -> str:
        """Generate positive prompt for specific lane and scenario"""
        persona = self.persona
        templates = self.templates.get(lane, {})

        # Base character description
        base_prompt = f"""
        {persona.get("physical_description", "")},
        {persona.get("distinctive_features", "")},
        """

        # Get scenario-specific template
        scenario_templates = templates.get("positive_templates", [])
        if scenario_templates:
            template = random.choice(scenario_templates)
            scenario_prompt = template.format(
                name=persona.get("name", "model"),
                clothing=random.choice(persona.get("wardrobe", ["casual outfit"])),
                location=random.choice(persona.get("locations", ["indoor setting"])),
                lighting=random.choice(
                    [
                        "natural soft lighting",
                        "golden hour",
                        "studio lighting",
                        "dramatic side lighting",
                    ]
                ),
                mood=random.choice(
                    ["confident", "playful", "sultry", "elegant", "casual"]
                ),
            )
        else:
            scenario_prompt = (
                f"Professional photograph of {persona.get('name', 'model')}"
            )

        # Quality modifiers
        quality_modifiers = """
        photorealistic, highly detailed, 8k resolution, professional photography,
        sharp focus, natural skin texture, realistic lighting, film grain,
        shot on Sony A7R IV, 85mm lens, f/1.8, shallow depth of field,
        lifelike, authentic, not AI-generated looking, natural imperfections
        """

        return f"{base_prompt.strip()} {scenario_prompt.strip()} {quality_modifiers.strip()}"

    def generate_negative_prompt(self, lane: str) -> str:
        """Generate negative prompt for specific lane"""
        base_negative = """
        blurry, low quality, distorted face, bad anatomy, deformed, mutated,
        plastic skin, artificial, fake, watermark, text, cropped, worst quality,
        lowres, normal quality, jpeg artifacts, signature, username, duplicate,
        multiple faces, extra limbs, missing limbs, floating limbs, disconnected limbs,
        mutation, poorly drawn face, poorly drawn hands, fused fingers, extra fingers,
        too many fingers, cloned face, malformed limbs, missing arms, missing legs,
        extra arms, extra legs, fused arms, fused legs, unrealistic eyes, bad eyes,
        crossed eyes, misaligned eyes, bad mouth, crooked teeth, cartoon, anime, 3d render,
        cgi, digital art, painting, illustration, sketch, drawing
        """

        return base_negative.strip()


class BatchGenerator:
    """Manages batch generation for all lanes"""

    def __init__(self, persona_file: str, comfy_client: ComfyUIClient):
        self.prompt_gen = PromptGenerator(persona_file)
        self.comfy = comfy_client
        self.workflow_template = self.load_workflow()

    def load_workflow(self) -> dict:
        """Load ComfyUI workflow JSON"""
        with open(WORKFLOW_FILE, "r", encoding="utf-8") as f:
            return json.load(f)

    def update_workflow(
        self,
        workflow: dict,
        positive_prompt: str,
        negative_prompt: str,
        seed: int,
        reference_images: List[str],
    ) -> dict:
        """Update workflow with prompt and parameters"""
        # Update positive prompt node (id: 3)
        workflow["3"]["inputs"]["text"] = positive_prompt

        # Update negative prompt node (id: 4)
        workflow["4"]["inputs"]["text"] = negative_prompt

        # Update seed
        workflow["6"]["inputs"]["seed"] = seed
        workflow["38"]["inputs"]["seed"] = seed + 1

        # Update reference images if provided
        if reference_images and len(reference_images) >= 3:
            workflow["10"]["inputs"]["image"] = reference_images[0]
            workflow["11"]["inputs"]["image"] = reference_images[1]
            workflow["12"]["inputs"]["image"] = reference_images[2]

        return workflow

    def generate_images(self, lane: str, count: int, output_subdir: str):
        """Generate batch of images for specific lane"""
        print(f"\n{'=' * 60}")
        print(f"Generating {count} images for {LANES[lane]['name']} lane")
        print(f"{'=' * 60}")

        # Create output directory
        output_path = Path(OUTPUT_DIR) / output_subdir / lane
        output_path.mkdir(parents=True, exist_ok=True)

        # Track progress
        successful = 0
        failed = 0

        for i in range(count):
            try:
                print(f"\n[{i + 1}/{count}] Generating image...")

                # Generate prompts
                positive = self.prompt_gen.generate_positive_prompt(lane, "one_off", i)
                negative = self.prompt_gen.generate_negative_prompt(lane)
                seed = random.randint(1, 999999999)

                # Get reference images
                reference_images = self.get_reference_images()

                # Update and queue workflow
                workflow = self.update_workflow(
                    self.workflow_template.copy(),
                    positive,
                    negative,
                    seed,
                    reference_images,
                )

                # Queue prompt
                response = self.comfy.queue_prompt(workflow)
                prompt_id = response["prompt_id"]

                print(f"  Prompt queued: {prompt_id}")
                print(f"  Seed: {seed}")

                # Wait for completion and save
                self.wait_and_save(prompt_id, output_path, i, lane)

                successful += 1

                # Small delay to not overwhelm server
                time.sleep(0.5)

            except Exception as e:
                print(f"  ERROR: {e}")
                failed += 1
                continue

        print(f"\n✓ Lane complete: {successful} successful, {failed} failed")
        return successful, failed

    def get_reference_images(self) -> List[str]:
        """Get reference image paths for character"""
        ref_dir = Path("input/reference_images")

        # Look for reference images with standard naming
        ref_files = []
        for i in range(1, 4):
            pattern = f"*_{i:02d}.png"
            matches = list(ref_dir.glob(pattern))
            if matches:
                ref_files.append(str(matches[0]))

        # Fallback to any png files
        if len(ref_files) < 3:
            all_refs = list(ref_dir.glob("*.png"))[:3]
            ref_files = [str(r) for r in all_refs]

        return ref_files

    def wait_and_save(self, prompt_id: str, output_path: Path, index: int, lane: str):
        """Wait for generation and save images"""
        max_wait = 300  # 5 minutes max
        waited = 0

        while waited < max_wait:
            try:
                history = self.comfy.get_history(prompt_id)

                if prompt_id in history:
                    outputs = history[prompt_id].get("outputs", {})

                    # Find save image nodes
                    for node_id, node_output in outputs.items():
                        if "images" in node_output:
                            for img_data in node_output["images"]:
                                filename = img_data["filename"]

                                # Get image from server
                                image_bytes = self.comfy.get_image(
                                    filename,
                                    img_data.get("subfolder", ""),
                                    img_data["type"],
                                )

                                # Save with organized naming
                                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                                save_name = f"{lane}_{index:04d}_{timestamp}_{filename}"
                                save_path = output_path / save_name

                                with open(save_path, "wb") as f:
                                    f.write(image_bytes)

                                print(f"  ✓ Saved: {save_name}")

                    return

            except Exception as e:
                print(f"  Waiting... ({e})")

            time.sleep(2)
            waited += 2

        print(f"  ⚠ Timeout waiting for {prompt_id}")

    def run_all_lanes(self, character_name: str):
        """Run generation for all content lanes"""
        total_images = 0
        total_successful = 0

        print("\n" + "=" * 60)
        print(f"STARTING BATCH GENERATION FOR: {character_name}")
        print("=" * 60)

        for lane_key, lane_config in LANES.items():
            # Calculate total images for this lane
            lane_total = (
                lane_config["image_count"]["one_offs"]
                + lane_config["image_count"]["bundles_3x"] * 3
                + lane_config["image_count"]["bundles_5x"] * 5
                + lane_config["image_count"]["bundles_10x"] * 10
            )
            total_images += lane_total

            # Generate one-offs
            print(
                f"\n--- Generating One-Offs ({lane_config['image_count']['one_offs']} images) ---"
            )
            s, f = self.generate_images(
                lane_key,
                lane_config["image_count"]["one_offs"],
                f"{character_name}/one_offs",
            )
            total_successful += s

            # Generate bundles 3x
            print(
                f"\n--- Generating Bundles 3x ({lane_config['image_count']['bundles_3x']} bundles) ---"
            )
            for b in range(lane_config["image_count"]["bundles_3x"]):
                s, f = self.generate_images(
                    lane_key, 3, f"{character_name}/bundles_3x/bundle_{b:03d}"
                )
                total_successful += s

            # Generate bundles 5x
            print(
                f"\n--- Generating Bundles 5x ({lane_config['image_count']['bundles_5x']} bundles) ---"
            )
            for b in range(lane_config["image_count"]["bundles_5x"]):
                s, f = self.generate_images(
                    lane_key, 5, f"{character_name}/bundles_5x/bundle_{b:03d}"
                )
                total_successful += s

            # Generate bundles 10x
            print(
                f"\n--- Generating Bundles 10x ({lane_config['image_count']['bundles_10x']} bundles) ---"
            )
            for b in range(lane_config["image_count"]["bundles_10x"]):
                s, f = self.generate_images(
                    lane_key, 10, f"{character_name}/bundles_10x/bundle_{b:03d}"
                )
                total_successful += s

        print("\n" + "=" * 60)
        print("BATCH GENERATION COMPLETE")
        print(f"Total target: {total_images} images")
        print(f"Successfully generated: {total_successful} images")
        print("=" * 60)


def main():
    parser = argparse.ArgumentParser(
        description="Generate model character images across 4 content lanes"
    )
    parser.add_argument(
        "--persona", type=str, required=True, help="Path to persona JSON file"
    )
    parser.add_argument(
        "--server", type=str, default=COMFYUI_SERVER, help="ComfyUI server address"
    )
    parser.add_argument(
        "--lane",
        type=str,
        choices=list(LANES.keys()),
        help="Generate only specific lane",
    )
    parser.add_argument("--count", type=int, help="Override image count for lane")

    args = parser.parse_args()

    # Validate persona file
    if not os.path.exists(args.persona):
        print(f"Error: Persona file not found: {args.persona}")
        sys.exit(1)

    # Initialize client and generator
    print(f"Connecting to ComfyUI at {args.server}...")
    comfy_client = ComfyUIClient(args.server)

    # Test connection
    try:
        response = requests.get(f"http://{args.server}/system_stats", timeout=5)
        print(f"✓ Connected to ComfyUI")
    except:
        print(f"⚠ Warning: Could not connect to ComfyUI at {args.server}")
        print("  Make sure ComfyUI is running before starting generation")

    generator = BatchGenerator(args.persona, comfy_client)

    # Load character name from persona
    with open(args.persona, "r") as f:
        persona_data = json.load(f)
        character_name = persona_data.get("name", "character").replace(" ", "_")

    if args.lane:
        # Generate specific lane only
        count = args.count or LANES[args.lane]["image_count"]["one_offs"]
        generator.generate_images(args.lane, count, f"{character_name}")
    else:
        # Generate all lanes
        generator.run_all_lanes(character_name)


if __name__ == "__main__":
    main()
