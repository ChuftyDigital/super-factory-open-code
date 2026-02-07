#!/usr/bin/env python3
"""
ComfyUI Model Downloader - UPDATED VERSION
Downloads all required models with CORRECT URLs
"""

import os
import sys
import subprocess
import argparse
from pathlib import Path
import urllib.request
import urllib.error
import time


class ModelDownloader:
    """Downloads all required models for the Character Generation System"""

    def __init__(self, comfyui_path: str):
        self.comfyui_path = Path(comfyui_path)
        self.models_dir = self.comfyui_path / "models"
        self.custom_nodes_dir = self.comfyui_path / "custom_nodes"

        # UPDATED URLs - Working as of 2025
        self.models = {
            "core": [
                {
                    "name": "Z-Image Base (BF16)",
                    "url": "https://huggingface.co/Comfy-Org/z_image/resolve/main/z_image_bf16.safetensors",
                    "path": self.models_dir
                    / "checkpoints"
                    / "z_image_bf16.safetensors",
                    "size": "12GB",
                },
                {
                    "name": "Z-Image Turbo (BF16)",
                    "url": "https://huggingface.co/Comfy-Org/z_image_turbo/resolve/main/z_image_turbo_bf16.safetensors",
                    "path": self.models_dir
                    / "checkpoints"
                    / "z_image_turbo_bf16.safetensors",
                    "size": "12GB",
                },
            ],
            "clip": [
                {
                    "name": "CLIP Vision (IPAdapter)",
                    "url": "https://huggingface.co/h94/IP-Adapter/resolve/main/models/image_encoder/model.safetensors",
                    "path": self.models_dir
                    / "clip_vision"
                    / "CLIP-ViT-H-14-laion2B-s32B-b79K.safetensors",
                    "size": "2GB",
                }
            ],
            "ipadapter": [
                {
                    "name": "IPAdapter Plus SD1.5",
                    "url": "https://huggingface.co/h94/IP-Adapter/resolve/main/models/ip-adapter-plus_sd15.bin",
                    "path": self.models_dir / "ipadapter" / "ip-adapter-plus_sd15.bin",
                    "size": "158MB",
                },
                {
                    "name": "IPAdapter Plus SDXL",
                    "url": "https://huggingface.co/h94/IP-Adapter/resolve/main/sdxl_models/ip-adapter-plus_sdxl_vit-h.bin",
                    "path": self.models_dir
                    / "ipadapter"
                    / "ip-adapter-plus_sdxl_vit-h.bin",
                    "size": "1.0GB",
                },
            ],
            "instantid": [
                {
                    "name": "Z-Image Base (BF16)",
                    "url": "https://huggingface.co/Comfy-Org/z_image/resolve/main/split_files/diffusion_models/z_image_bf16.safetensors",
                    "path": self.models_dir
                    / "checkpoints"
                    / "z_image_bf16.safetensors",
                    "size": "12.3GB",
                },
                {
                    "name": "Z-Image Turbo (BF16)",
                    "url": "https://huggingface.co/Comfy-Org/z_image_turbo/resolve/main/split_files/diffusion_models/z_image_turbo_bf16.safetensors",
                    "path": self.models_dir
                    / "checkpoints"
                    / "z_image_turbo_bf16.safetensors",
                    "size": "12.3GB",
                },
                {
                    "name": "InstantID ControlNet",
                    "url": "https://huggingface.co/InstantX/InstantID/resolve/main/ControlNetModel/diffusion_pytorch_model.safetensors",
                    "path": self.models_dir
                    / "controlnet"
                    / "diffusion_pytorch_model.safetensors",
                    "size": "1.2GB",
                },
            ],
            "controlnet": [
                {
                    "name": "OpenPose ControlNet",
                    "url": "https://huggingface.co/lllyasviel/ControlNet-v1-1/resolve/main/control_v11p_sd15_openpose.pth",
                    "path": self.models_dir
                    / "controlnet"
                    / "control_v11p_sd15_openpose.pth",
                    "size": "1.2GB",
                }
            ],
            "upscale": [
                {
                    "name": "4x ClearReality",
                    "url": "https://huggingface.co/uwg/upscaler/resolve/main/ESRGAN/4x-ClearRealityV1.pth",
                    "path": self.models_dir
                    / "upscale_models"
                    / "4x-ClearRealityV1.pth",
                    "size": "60MB",
                }
            ],
            "detection": [
                {
                    "name": "YOLO Face Detection",
                    "url": "https://huggingface.co/Bingsu/adetailer/resolve/main/face_yolov8m.pt",
                    "path": self.models_dir
                    / "ultralytics"
                    / "bbox"
                    / "face_yolov8m.pt",
                    "size": "50MB",
                },
                {
                    "name": "SAM Model",
                    "url": "https://huggingface.co/daswerth/sd-webui-segment-anything/resolve/main/sam_vit_b_01ec64.pth",
                    "path": self.models_dir / "sams" / "sam_vit_b_01ec64.pth",
                    "size": "375MB",
                },
            ],
        }

        self.custom_nodes = {
            "ComfyUI-Manager": "https://github.com/ltdrdata/ComfyUI-Manager.git",
            "ComfyUI_IPAdapter_plus": "https://github.com/cubiq/ComfyUI_IPAdapter_plus.git",
            "ComfyUI_InstantID": "https://github.com/cubiq/ComfyUI_InstantID.git",
            "ComfyUI-Impact-Pack": "https://github.com/ltdrdata/ComfyUI-Impact-Pack.git",
            "comfyui_controlnet_aux": "https://github.com/Fannovel16/comfyui_controlnet_aux.git",
        }

    def create_directories(self):
        """Create all required directories"""
        print("Creating directory structure...")

        directories = [
            self.models_dir / "checkpoints",
            self.models_dir / "clip_vision",
            self.models_dir / "controlnet",
            self.models_dir / "ipadapter",
            self.models_dir / "instantid",
            self.models_dir / "upscale_models",
            self.models_dir / "ultralytics" / "bbox",
            self.models_dir / "sams",
        ]

        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)

        print("  Directories created")

    def download_with_curl(self, url: str, output_path: Path) -> bool:
        """Download using curl with resume support"""
        try:
            # Use curl with resume and follow redirects
            cmd = [
                "curl",
                "-L",
                "-C",
                "-",
                "--progress-bar",
                "-H",
                "User-Agent: Mozilla/5.0",
                "-o",
                str(output_path),
                url,
            ]

            result = subprocess.run(cmd, capture_output=True)
            return result.returncode == 0
        except Exception as e:
            print(f"    Curl error: {e}")
            return False

    def download_file(self, model: dict, max_retries: int = 3) -> bool:
        """Download a single file with retry logic"""
        url = model["url"]
        output_path = model["path"]
        name = model["name"]

        # Skip if already exists
        if output_path.exists():
            size_mb = output_path.stat().st_size / (1024 * 1024)
            print(f"  [SKIP] {name} - already exists ({size_mb:.1f} MB)")
            return True

        print(f"  [DOWNLOAD] {name} ({model['size']})")
        print(f"    URL: {url}")

        for attempt in range(max_retries):
            try:
                # Try curl first (better for large files)
                if self.download_with_curl(url, output_path):
                    size_mb = output_path.stat().st_size / (1024 * 1024)
                    print(f"  [OK] {name} - downloaded ({size_mb:.1f} MB)")
                    return True

                # If curl fails, try wget
                print(f"    Trying wget...")
                result = subprocess.run(
                    ["wget", "-c", "--progress=bar:force", "-O", str(output_path), url],
                    capture_output=True,
                )
                if result.returncode == 0:
                    size_mb = output_path.stat().st_size / (1024 * 1024)
                    print(f"  [OK] {name} - downloaded ({size_mb:.1f} MB)")
                    return True

            except Exception as e:
                print(f"\n  [ERROR] {name} - Attempt {attempt + 1}/{max_retries}: {e}")

            if attempt < max_retries - 1:
                print(f"    Retrying in 5 seconds...")
                time.sleep(5)
            else:
                print(f"  [FAILED] {name} - Max retries reached")
                # Clean up partial download
                if output_path.exists():
                    output_path.unlink()
                return False

        return False

    def download_models(self):
        """Download all models"""
        print("\n" + "=" * 60)
        print("DOWNLOADING MODELS")
        print("=" * 60)
        print("Note: Large models (12GB each) will take time...\n")

        all_models = []
        for category, models in self.models.items():
            all_models.extend(models)

        total = len(all_models)
        successful = 0
        failed = 0

        print(f"Downloading {total} models sequentially...\n")

        for i, model in enumerate(all_models, 1):
            print(f"\n[{i}/{total}] {model['name']}")
            if self.download_file(model):
                successful += 1
            else:
                failed += 1
                print(f"  WARNING: Failed to download {model['name']}")
                print(f"  You may need to download manually from:")
                print(f"  {model['url']}")

        print("\n" + "=" * 60)
        print(f"Download complete: {successful}/{total} successful, {failed} failed")
        print("=" * 60)

        return failed == 0

    def install_custom_nodes(self):
        """Install custom nodes via git"""
        print("\n" + "=" * 60)
        print("INSTALLING CUSTOM NODES")
        print("=" * 60)

        self.custom_nodes_dir.mkdir(parents=True, exist_ok=True)
        os.chdir(str(self.custom_nodes_dir))

        for name, url in self.custom_nodes.items():
            node_path = self.custom_nodes_dir / name

            if node_path.exists():
                print(f"\n[UPDATE] {name}")
                os.chdir(str(node_path))
                result = subprocess.run(["git", "pull"], capture_output=True, text=True)
                if result.returncode == 0:
                    print(f"  Updated successfully")
                else:
                    print(f"  Update failed: {result.stderr[:100]}")
            else:
                print(f"\n[INSTALL] {name}")
                result = subprocess.run(
                    ["git", "clone", url, name], capture_output=True, text=True
                )
                if result.returncode == 0:
                    print(f"  Installed successfully")
                else:
                    print(f"  Install failed: {result.stderr[:100]}")
                    continue

            # Install requirements if they exist
            req_file = node_path / "requirements.txt"
            if req_file.exists():
                print(f"  Installing requirements...")
                result = subprocess.run(
                    [sys.executable, "-m", "pip", "install", "-q", "-r", str(req_file)],
                    capture_output=True,
                    text=True,
                )
                if result.returncode == 0:
                    print(f"  Requirements installed")

        print("\nCustom nodes installation complete")

    def verify_installation(self) -> bool:
        """Verify all models and nodes are installed"""
        print("\n" + "=" * 60)
        print("VERIFYING INSTALLATION")
        print("=" * 60)

        missing_models = []
        missing_nodes = []

        # Check models
        for category, models in self.models.items():
            for model in models:
                if not model["path"].exists():
                    missing_models.append(model["name"])

        # Check nodes
        for name in self.custom_nodes.keys():
            if not (self.custom_nodes_dir / name).exists():
                missing_nodes.append(name)

        if missing_models or missing_nodes:
            print("\nMissing components:")
            if missing_models:
                print("\nModels:")
                for m in missing_models:
                    print(f"  - {m}")
            if missing_nodes:
                print("\nCustom Nodes:")
                for n in missing_nodes:
                    print(f"  - {n}")
            return False
        else:
            print("\n✓ All models and nodes installed successfully!")
            return True


def main():
    parser = argparse.ArgumentParser(description="Download ComfyUI models")
    parser.add_argument(
        "--comfyui-path", default="/workspace/ComfyUI", help="Path to ComfyUI"
    )
    parser.add_argument(
        "--skip-models", action="store_true", help="Skip downloading models"
    )
    parser.add_argument(
        "--skip-nodes", action="store_true", help="Skip installing nodes"
    )
    parser.add_argument(
        "--verify-only", action="store_true", help="Only verify installation"
    )

    args = parser.parse_args()

    print("=" * 60)
    print("ComfyUI Model & Node Installer")
    print("UPDATED VERSION")
    print("=" * 60)

    if not os.path.exists(args.comfyui_path):
        print(f"ERROR: ComfyUI not found at {args.comfyui_path}")
        sys.exit(1)

    downloader = ModelDownloader(args.comfyui_path)

    if args.verify_only:
        if downloader.verify_installation():
            print("\n✓ Installation verified!")
            sys.exit(0)
        else:
            sys.exit(1)

    downloader.create_directories()

    if not args.skip_models:
        downloader.download_models()

    if not args.skip_nodes:
        downloader.install_custom_nodes()

    print("\n" + "=" * 60)
    if downloader.verify_installation():
        print("✓ Installation complete!")
        print("=" * 60)
        print("\nNext steps:")
        print("1. Start ComfyUI: python main.py")
        print("2. Load workflow from workflows/ folder")
        print("3. Add reference images")
        print("4. Start generating!")
    else:
        print("⚠ Some components missing")
        print("Check errors above and retry")


if __name__ == "__main__":
    main()
