#!/usr/bin/env python3
"""
MASTER INSTALLATION SCRIPT
Downloads all models and installs all nodes for ComfyUI Character Generation System
One command to set up everything!
"""

import os
import sys
import subprocess
import argparse
from pathlib import Path
import time
import json
from datetime import datetime


class MasterInstaller:
    """Master installer that handles everything automatically"""

    def __init__(self, comfyui_path: str):
        self.comfyui_path = Path(comfyui_path)
        self.models_dir = self.comfyui_path / "models"
        self.custom_nodes_dir = self.comfyui_path / "custom_nodes"
        self.log_file = Path("install_log.txt")

        # Installation state
        self.state_file = Path("install_state.json")
        self.state = self.load_state()

        # All models with verified URLs
        self.models = [
            {
                "name": "Z-Image Base (BF16)",
                "url": "https://huggingface.co/Comfy-Org/z_image/resolve/main/split_files/diffusion_models/z_image_bf16.safetensors",
                "path": self.models_dir / "checkpoints" / "z_image_bf16.safetensors",
                "size_gb": 12.3,
                "category": "core",
            },
            {
                "name": "Z-Image Turbo (BF16)",
                "url": "https://huggingface.co/Comfy-Org/z_image_turbo/resolve/main/split_files/diffusion_models/z_image_turbo_bf16.safetensors",
                "path": self.models_dir
                / "checkpoints"
                / "z_image_turbo_bf16.safetensors",
                "size_gb": 12.3,
                "category": "core",
            },
            {
                "name": "CLIP Vision",
                "url": "https://huggingface.co/h94/IP-Adapter/resolve/main/models/image_encoder/model.safetensors",
                "path": self.models_dir
                / "clip_vision"
                / "CLIP-ViT-H-14-laion2B-s32B-b79K.safetensors",
                "size_gb": 2.4,
                "category": "clip",
            },
            {
                "name": "IPAdapter Plus SD1.5",
                "url": "https://huggingface.co/h94/IP-Adapter/resolve/main/models/ip-adapter-plus_sd15.bin",
                "path": self.models_dir / "ipadapter" / "ip-adapter-plus_sd15.bin",
                "size_gb": 0.15,
                "category": "ipadapter",
            },
            {
                "name": "IPAdapter Plus SDXL",
                "url": "https://huggingface.co/h94/IP-Adapter/resolve/main/sdxl_models/ip-adapter-plus_sdxl_vit-h.bin",
                "path": self.models_dir
                / "ipadapter"
                / "ip-adapter-plus_sdxl_vit-h.bin",
                "size_gb": 0.97,
                "category": "ipadapter",
            },
            {
                "name": "InstantID Adapter",
                "url": "https://huggingface.co/InstantX/InstantID/resolve/main/ip-adapter.bin",
                "path": self.models_dir / "instantid" / "ip-adapter.bin",
                "size_gb": 1.6,
                "category": "instantid",
            },
            {
                "name": "InstantID ControlNet",
                "url": "https://huggingface.co/InstantX/InstantID/resolve/main/ControlNetModel/diffusion_pytorch_model.safetensors",
                "path": self.models_dir
                / "controlnet"
                / "diffusion_pytorch_model.safetensors",
                "size_gb": 2.4,
                "category": "instantid",
            },
            {
                "name": "OpenPose ControlNet",
                "url": "https://huggingface.co/lllyasviel/ControlNet-v1-1/resolve/main/control_v11p_sd15_openpose.pth",
                "path": self.models_dir
                / "controlnet"
                / "control_v11p_sd15_openpose.pth",
                "size_gb": 1.4,
                "category": "controlnet",
            },
            {
                "name": "4x ClearReality Upscaler",
                "url": "https://huggingface.co/uwg/upscaler/resolve/main/ESRGAN/4x-ClearRealityV1.pth",
                "path": self.models_dir / "upscale_models" / "4x-ClearRealityV1.pth",
                "size_gb": 0.06,
                "category": "upscale",
            },
            {
                "name": "YOLO Face Detection",
                "url": "https://huggingface.co/Bingsu/adetailer/resolve/main/face_yolov8m.pt",
                "path": self.models_dir / "ultralytics" / "bbox" / "face_yolov8m.pt",
                "size_gb": 0.05,
                "category": "detection",
            },
            {
                "name": "SAM Segmentation Model",
                "url": "https://huggingface.co/daswerth/sd-webui-segment-anything/resolve/main/sam_vit_b_01ec64.pth",
                "path": self.models_dir / "sams" / "sam_vit_b_01ec64.pth",
                "size_gb": 0.37,
                "category": "detection",
            },
        ]

        self.custom_nodes = [
            {
                "name": "ComfyUI-Manager",
                "url": "https://github.com/ltdrdata/ComfyUI-Manager.git",
                "requirements": True,
            },
            {
                "name": "ComfyUI_IPAdapter_plus",
                "url": "https://github.com/cubiq/ComfyUI_IPAdapter_plus.git",
                "requirements": False,
            },
            {
                "name": "ComfyUI_InstantID",
                "url": "https://github.com/cubiq/ComfyUI_InstantID.git",
                "requirements": False,
            },
            {
                "name": "ComfyUI-Impact-Pack",
                "url": "https://github.com/ltdrdata/ComfyUI-Impact-Pack.git",
                "requirements": True,
            },
            {
                "name": "comfyui_controlnet_aux",
                "url": "https://github.com/Fannovel16/comfyui_controlnet_aux.git",
                "requirements": True,
            },
        ]

    def log(self, message: str):
        """Log message to console and file"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        full_message = f"[{timestamp}] {message}"
        print(full_message)
        with open(self.log_file, "a") as f:
            f.write(full_message + "\n")

    def load_state(self) -> dict:
        """Load installation state"""
        if self.state_file.exists():
            try:
                with open(self.state_file, "r") as f:
                    return json.load(f)
            except:
                pass
        return {"completed_models": [], "completed_nodes": [], "failed": []}

    def save_state(self):
        """Save installation state"""
        with open(self.state_file, "w") as f:
            json.dump(self.state, f, indent=2)

    def run_command(self, cmd: list, cwd: str = None, timeout: int = 300) -> tuple:
        """Run a command and return success status"""
        try:
            result = subprocess.run(
                cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout
            )
            return result.returncode == 0, result.stdout, result.stderr
        except subprocess.TimeoutExpired:
            return False, "", "Command timed out"
        except Exception as e:
            return False, "", str(e)

    def create_directories(self):
        """Create all required directories"""
        self.log("Creating directory structure...")

        dirs = [
            self.models_dir / "checkpoints",
            self.models_dir / "clip_vision",
            self.models_dir / "controlnet",
            self.models_dir / "ipadapter",
            self.models_dir / "instantid",
            self.models_dir / "upscale_models",
            self.models_dir / "ultralytics" / "bbox",
            self.models_dir / "sams",
            self.custom_nodes_dir,
        ]

        for d in dirs:
            d.mkdir(parents=True, exist_ok=True)

        self.log("  Directories created")

    def verify_model(self, model: dict) -> bool:
        """Verify if a model is properly downloaded"""
        path = model["path"]
        if not path.exists():
            return False

        # Check file size (should be at least 1MB for any model)
        size_mb = path.stat().st_size / (1024 * 1024)
        if size_mb < 1:
            self.log(f"  {model['name']}: incomplete ({size_mb:.1f} MB)")
            return False

        return True

    def download_model(self, model: dict, max_retries: int = 3) -> bool:
        """Download a single model with robust error handling"""
        name = model["name"]
        url = model["url"]
        path = model["path"]

        # Skip if already completed
        if name in self.state["completed_models"]:
            if self.verify_model(model):
                self.log(f"  [SKIP] {name} - already downloaded")
                return True
            else:
                self.log(f"  [RETRY] {name} - incomplete, re-downloading")
                if path.exists():
                    path.unlink()

        self.log(f"\n[DOWNLOAD] {name}")
        self.log(f"  Size: {model['size_gb']:.2f} GB")
        self.log(f"  URL: {url}")

        for attempt in range(1, max_retries + 1):
            try:
                # Method 1: Try wget with resume
                self.log(f"  Attempt {attempt}/{max_retries} - Using wget...")
                cmd = [
                    "wget",
                    "--progress=bar:force",
                    "--timeout=300",
                    "--tries=3",
                    "-O",
                    str(path),
                    url,
                ]

                success, stdout, stderr = self.run_command(cmd, timeout=3600)

                if success and self.verify_model(model):
                    size_mb = path.stat().st_size / (1024 * 1024)
                    self.log(f"  [SUCCESS] {name} ({size_mb:.1f} MB)")
                    self.state["completed_models"].append(name)
                    self.save_state()
                    return True

                # If wget fails, try curl
                self.log(f"  wget failed, trying curl...")
                if path.exists():
                    path.unlink()

                cmd = [
                    "curl",
                    "-L",
                    "--max-time",
                    "3600",
                    "--retry",
                    "3",
                    "--progress-bar",
                    "-o",
                    str(path),
                    url,
                ]

                success, stdout, stderr = self.run_command(cmd, timeout=3600)

                if success and self.verify_model(model):
                    size_mb = path.stat().st_size / (1024 * 1024)
                    self.log(f"  [SUCCESS] {name} ({size_mb:.1f} MB)")
                    self.state["completed_models"].append(name)
                    self.save_state()
                    return True

            except Exception as e:
                self.log(f"  [ERROR] {e}")

            if attempt < max_retries:
                wait_time = 5 * attempt
                self.log(f"  Waiting {wait_time}s before retry...")
                time.sleep(wait_time)
                if path.exists():
                    path.unlink()

        # All attempts failed
        self.log(f"  [FAILED] {name} after {max_retries} attempts")
        self.state["failed"].append(f"model:{name}")
        self.save_state()
        return False

    def install_custom_node(self, node: dict) -> bool:
        """Install a single custom node"""
        name = node["name"]
        url = node["url"]
        node_path = self.custom_nodes_dir / name

        # Skip if already completed
        if name in self.state["completed_nodes"]:
            self.log(f"  [SKIP] {name} - already installed")
            return True

        self.log(f"\n[INSTALL] {name}")

        try:
            if node_path.exists():
                # Update existing
                self.log(f"  Updating {name}...")
                success, stdout, stderr = self.run_command(
                    ["git", "pull"], cwd=str(node_path), timeout=60
                )
                if success:
                    self.log(f"  [SUCCESS] Updated")
                else:
                    self.log(f"  [WARNING] Update failed, using existing version")
            else:
                # Clone new
                self.log(f"  Cloning {name}...")
                success, stdout, stderr = self.run_command(
                    ["git", "clone", "--depth", "1", url, name],
                    cwd=str(self.custom_nodes_dir),
                    timeout=120,
                )
                if not success:
                    self.log(f"  [FAILED] {stderr[:200]}")
                    self.state["failed"].append(f"node:{name}")
                    self.save_state()
                    return False

            # Install requirements if needed
            if node.get("requirements", False):
                req_file = node_path / "requirements.txt"
                if req_file.exists():
                    self.log(f"  Installing requirements...")
                    success, stdout, stderr = self.run_command(
                        [
                            sys.executable,
                            "-m",
                            "pip",
                            "install",
                            "-q",
                            "-r",
                            str(req_file),
                        ],
                        timeout=300,
                    )
                    if success:
                        self.log(f"  [SUCCESS] Requirements installed")
                    else:
                        self.log(f"  [WARNING] Requirements install failed")

            self.state["completed_nodes"].append(name)
            self.save_state()
            self.log(f"  [SUCCESS] {name} installed")
            return True

        except Exception as e:
            self.log(f"  [ERROR] {e}")
            self.state["failed"].append(f"node:{name}")
            self.save_state()
            return False

    def print_summary(self):
        """Print installation summary"""
        total_models = len(self.models)
        completed_models = len(self.state["completed_models"])
        total_nodes = len(self.custom_nodes)
        completed_nodes = len(self.state["completed_nodes"])
        failed = len(self.state["failed"])

        self.log("\n" + "=" * 70)
        self.log("INSTALLATION SUMMARY")
        self.log("=" * 70)
        self.log(f"Models: {completed_models}/{total_models} completed")
        self.log(f"Custom Nodes: {completed_nodes}/{total_nodes} completed")

        if failed > 0:
            self.log(f"\nFailed items: {failed}")
            for item in self.state["failed"]:
                self.log(f"  - {item}")

        # Calculate total size
        total_size_gb = 0
        for model in self.models:
            if model["path"].exists():
                total_size_gb += model["path"].stat().st_size / (1024**3)

        self.log(f"\nTotal disk space used: {total_size_gb:.1f} GB")
        self.log(f"\nLog saved to: {self.log_file.absolute()}")
        self.log(f"State saved to: {self.state_file.absolute()}")

        if failed == 0:
            self.log("\n" + "=" * 70)
            self.log("✓ INSTALLATION COMPLETE!")
            self.log("=" * 70)
            self.log("\nNext steps:")
            self.log("1. Start ComfyUI:")
            self.log(f"   cd {self.comfyui_path}")
            self.log("   python main.py --listen 0.0.0.0 --port 8188")
            self.log(
                "2. Load workflow: workflows/master_character_generation_workflow.json"
            )
            self.log("3. Add reference images to: input/reference_images/")
            self.log(
                "4. Run: python scripts/batch_generator.py --persona input/personas/char_001_ISABELLA_REYES.json"
            )
        else:
            self.log("\n" + "=" * 70)
            self.log("⚠ INSTALLATION INCOMPLETE")
            self.log("=" * 70)
            self.log("\nSome items failed. You can:")
            self.log("1. Run this script again to retry failed items")
            self.log("2. Check the log file for details: install_log.txt")
            self.log("3. Install failed items manually")

    def run(self):
        """Run the complete installation"""
        self.log("=" * 70)
        self.log("MASTER INSTALLATION SCRIPT")
        self.log("ComfyUI Character Generation System")
        self.log("=" * 70)
        self.log(f"ComfyUI Path: {self.comfyui_path}")
        self.log(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

        # Check ComfyUI exists
        if not self.comfyui_path.exists():
            self.log(f"\n✗ ERROR: ComfyUI not found at {self.comfyui_path}")
            self.log("Please specify correct path with --comfyui-path")
            return False

        # Create directories
        self.create_directories()

        # Download models
        self.log("\n" + "=" * 70)
        self.log("PHASE 1: DOWNLOADING MODELS")
        self.log("=" * 70)
        self.log(f"Total models to download: {len(self.models)}")
        self.log("Total size: ~30 GB")
        self.log("Estimated time: 30-90 minutes\n")

        for i, model in enumerate(self.models, 1):
            self.log(f"\n[{i}/{len(self.models)}] Processing {model['name']}...")
            self.download_model(model)

        # Install custom nodes
        self.log("\n" + "=" * 70)
        self.log("PHASE 2: INSTALLING CUSTOM NODES")
        self.log("=" * 70)
        self.log(f"Total nodes to install: {len(self.custom_nodes)}\n")

        for i, node in enumerate(self.custom_nodes, 1):
            self.log(f"\n[{i}/{len(self.custom_nodes)}] Installing {node['name']}...")
            self.install_custom_node(node)

        # Print summary
        self.print_summary()

        return len(self.state["failed"]) == 0


def main():
    parser = argparse.ArgumentParser(
        description="Master installer for ComfyUI Character Generation System"
    )
    parser.add_argument(
        "--comfyui-path",
        default="/workspace/ComfyUI",
        help="Path to ComfyUI installation (default: /workspace/ComfyUI)",
    )
    parser.add_argument(
        "--reset", action="store_true", help="Reset installation state and start fresh"
    )

    args = parser.parse_args()

    installer = MasterInstaller(args.comfyui_path)

    if args.reset:
        print("Resetting installation state...")
        if installer.state_file.exists():
            installer.state_file.unlink()
        installer.state = {"completed_models": [], "completed_nodes": [], "failed": []}

    success = installer.run()

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
