#!/bin/bash
# One-Shot Setup Script for Super Factory on RunPod
# This script sets up EVERYTHING automatically when you start a new pod
# Run this as the "Start Command" in your RunPod template or execute it after SSH

set -e

echo "========================================"
echo "Super Factory - Complete Auto-Setup"
echo "For RunPod RTX 5090 / B200"
echo "========================================"
echo ""

# Configuration
PROJECT_DIR="/workspace/super-factory-open-code"
COMFYUI_DIR="/workspace/ComfyUI"

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Step 1: System Setup
echo -e "${YELLOW}[1/10] Updating system and installing dependencies...${NC}"
apt-get update -qq
apt-get install -y -qq git wget curl python3-pip python3-venv nano unzip

echo -e "${GREEN}✓ System ready${NC}"

# Step 2: Install PyTorch with CUDA 12.8
echo -e "${YELLOW}[2/10] Installing PyTorch with CUDA 12.8...${NC}"
python3 -m pip install --upgrade pip -q
python3 -m pip install --pre torch torchvision torchaudio --index-url https://download.pytorch.org/whl/nightly/cu128 -q
echo -e "${GREEN}✓ PyTorch installed${NC}"

# Verify
echo "Verifying PyTorch installation..."
python3 -c "import torch; print(f'PyTorch: {torch.__version__}'); print(f'CUDA: {torch.version.cuda}'); print(f'Device: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else \"N/A\"}')"

# Step 3: Create Directory Structure
echo -e "${YELLOW}[3/10] Creating directory structure...${NC}"
mkdir -p "$PROJECT_DIR"/{scripts,workflows,docs,input}
mkdir -p "$COMFYUI_DIR"/{models/checkpoints,custom_nodes,output,user/workflows}
echo -e "${GREEN}✓ Directories created${NC}"

# Step 4: Install ComfyUI
echo -e "${YELLOW}[4/10] Installing ComfyUI...${NC}"
cd /workspace
if [ ! -d "$COMFYUI_DIR/.git" ]; then
    git clone https://github.com/comfyanonymous/ComfyUI.git "$COMFYUI_DIR"
fi
cd "$COMFYUI_DIR"
git pull
python3 -m pip install -r requirements.txt -q
echo -e "${GREEN}✓ ComfyUI installed${NC}"

# Step 5: Install WAS Node Suite
echo -e "${YELLOW}[5/10] Installing WAS Node Suite...${NC}"
cd "$COMFYUI_DIR/custom_nodes"
if [ ! -d "was-node-suite-comfyui" ]; then
    git clone https://github.com/WASasquatch/was-node-suite-comfyui.git
    cd was-node-suite-comfyui
    python3 -m pip install -r requirements.txt -q
fi
echo -e "${GREEN}✓ WAS Node Suite installed${NC}"

# Step 6: Install ComfyUI-Manager
echo -e "${YELLOW}[6/10] Installing ComfyUI-Manager...${NC}"
cd "$COMFYUI_DIR/custom_nodes"
if [ ! -d "ComfyUI-Manager" ]; then
    git clone https://github.com/ltdrdata/ComfyUI-Manager.git
fi
echo -e "${GREEN}✓ ComfyUI-Manager installed${NC}"

# Step 7: Create Premium Prompt Generator
echo -e "${YELLOW}[7/10] Creating prompt generator...${NC}"
cat > "$PROJECT_DIR/scripts/generate_premium_prompts.py" << 'PYEOF'
#!/usr/bin/env python3
"""Premium FLUX Prompt Generator - Creates cinema-grade prompts"""

import json
from pathlib import Path
from typing import Dict, List

class PremiumFluxPromptGenerator:
    def __init__(self):
        self.base_dir = Path("/workspace/super-factory-open-code")
        self.personas_dir = self.base_dir / "input" / "personas"
        self.output_dir = self.base_dir / "input"
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def load_personas(self) -> List[Dict]:
        personas = []
        if not self.personas_dir.exists():
            print("Creating sample personas...")
            self.create_sample_personas()
        
        for json_file in sorted(self.personas_dir.glob("char_*.json")):
            try:
                with open(json_file, "r", encoding="utf-8") as f:
                    personas.append(json.load(f))
            except Exception as e:
                print(f"Error loading {json_file}: {e}")
        return personas
    
    def create_sample_personas(self):
        """Create sample personas if none exist"""
        self.personas_dir.mkdir(parents=True, exist_ok=True)
        
        sample_personas = [
            {
                "character_id": "char_001",
                "name": "ISABELLA REYES",
                "age": 26,
                "ethnicity": "Latina",
                "nationality": "Colombian",
                "physical_description": {
                    "height": "5'6\"",
                    "body_type": "Slim with feminine curves",
                    "skin_tone": "Warm olive",
                    "hair": {"color": "Dark brown", "length": "Long", "texture": "Straight"},
                    "eyes": {"color": "Brown", "shape": "Almond"},
                    "face_shape": "Oval with defined features",
                    "distinctive_features": "Natural beauty with warm smile"
                },
                "style_persona": {"aesthetic": "Sun-kissed luxury"}
            }
        ]
        
        for persona in sample_personas:
            filename = self.personas_dir / f"{persona['character_id']}_{persona['name'].replace(' ', '_')}.json"
            with open(filename, "w", encoding="utf-8") as f:
                json.dump(persona, f, indent=2)
    
    def create_premium_prompt(self, persona: Dict, pose_type: str) -> str:
        """Create cinema-grade FLUX prompt"""
        name = persona.get("name", "Character")
        age = persona.get("age", 25)
        ethnicity = persona.get("ethnicity", "Mixed")
        nationality = persona.get("nationality", "American")
        physical = persona.get("physical_description", {})
        hair = physical.get("hair", {})
        eyes = physical.get("eyes", {})
        
        hair_color = hair.get("color", "brown")
        hair_length = hair.get("length", "medium")
        eye_color = eyes.get("color", "brown")
        skin = physical.get("skin_tone", "natural")
        
        pose_descriptions = {
            "front": "front-facing headshot, face centered, neutral expression with soft smile, soft diffused studio lighting",
            "angle": "three-quarter angle portrait, slight smile showing facial structure, soft side lighting with gentle shadows",
            "natural": "natural relaxed pose, warm genuine smile, natural window light, approachable expression"
        }
        
        prompt = f"""Professional portrait photograph of {name}, a {age}-year-old {ethnicity} woman with {nationality} heritage. 

Physical Appearance: {physical.get('height', '5\'6"')} tall with {physical.get('body_type', 'average')} build. 
She has {hair_color} {hair_length} hair and {eye_color} eyes. Her skin is {skin}.

Pose: {pose_descriptions.get(pose_type, pose_descriptions['front'])}.

Technical: Professional headshot photography, photorealistic 8k resolution, sharp focus on eyes, 
shot on Sony A7R IV with 85mm f/1.8 lens at f/2.0, shallow depth of field, neutral background, 
natural skin texture with visible pores, professional color grading, studio quality lighting.

Style: High-end editorial portrait, magazine quality, authentic natural beauty, no artificial smoothness."""
        
        return " ".join(prompt.split())
    
    def generate_batch_files(self):
        """Generate prompt files"""
        personas = self.load_personas()
        
        print(f"Generating prompts for {len(personas)} characters...")
        
        poses = [("front", "01"), ("angle", "02"), ("natural", "03")]
        
        for pose_key, pose_num in poses:
            lines = []
            for persona in personas:
                char_id = persona.get("character_id", "char_001")
                name = persona.get("name", "Character")
                prompt = self.create_premium_prompt(persona, pose_key)
                
                lines.append(f"### {char_id} | {name} | IMAGE {pose_num} ###")
                lines.append(f"# Save as: {char_id}_face_{pose_num}.png")
                lines.append("")
                lines.append(prompt)
                lines.append("")
                lines.append("=" * 70)
                lines.append("")
            
            output_file = self.output_dir / f"prompts_premium_{pose_key}.txt"
            with open(output_file, "w", encoding="utf-8") as f:
                f.write(f"PREMIUM FLUX PROMPTS - {pose_key.upper()} POSES\n")
                f.write(f"Total Characters: {len(personas)}\n")
                f.write("=" * 70 + "\n\n")
                f.write("\n".join(lines))
            
            print(f"Created: {output_file.name}")
        
        print("\nPrompt generation complete!")

if __name__ == "__main__":
    gen = PremiumFluxPromptGenerator()
    gen.generate_batch_files()
PYEOF

chmod +x "$PROJECT_DIR/scripts/generate_premium_prompts.py"
echo -e "${GREEN}✓ Prompt generator created${NC}"

# Step 8: Generate Prompts
echo -e "${YELLOW}[8/10] Generating premium prompts...${NC}"
cd "$PROJECT_DIR"
python3 scripts/generate_premium_prompts.py
echo -e "${GREEN}✓ Prompts generated${NC}"

# Step 9: Create Workflow
echo -e "${YELLOW}[9/10] Creating workflow...${NC}"
cat > "$COMFYUI_DIR/user/workflows/rtx5090_automated.json" << 'WFEOF'
{
  "last_node_id": 40,
  "last_link_id": 60,
  "nodes": [
    {
      "id": 1,
      "type": "Note",
      "pos": [50, 50],
      "size": [900, 250],
      "inputs": [],
      "outputs": [],
      "widgets_values": ["RTX 5090 FLUX REFERENCE GENERATOR\n\n1. Download FLUX model (17GB)\n2. Set Character Selector to character number\n3. Click Queue Prompt\n\nPerformance: ~15-20 sec per image (FP8)\nModel: FLUX.1 Dev FP8 | Steps: 20"],
      "title": "Instructions"
    },
    {
      "id": 30,
      "type": "WAS_Text_Load_From_File",
      "pos": [50, 350],
      "size": [400, 150],
      "inputs": [],
      "outputs": [{"name": "TEXT", "type": "TEXT", "links": [40]}],
      "widgets_values": ["/workspace/super-factory-open-code/input/prompts_premium_front.txt", "true"],
      "title": "Load Prompt 1 (Front)"
    },
    {
      "id": 31,
      "type": "WAS_Text_Load_From_File",
      "pos": [50, 550],
      "size": [400, 150],
      "inputs": [],
      "outputs": [{"name": "TEXT", "type": "TEXT", "links": [41]}],
      "widgets_values": ["/workspace/super-factory-open-code/input/prompts_premium_angle.txt", "true"],
      "title": "Load Prompt 2 (Angle)"
    },
    {
      "id": 32,
      "type": "WAS_Text_Load_From_File",
      "pos": [50, 750],
      "size": [400, 150],
      "inputs": [],
      "outputs": [{"name": "TEXT", "type": "TEXT", "links": [42]}],
      "widgets_values": ["/workspace/super-factory-open-code/input/prompts_premium_natural.txt", "true"],
      "title": "Load Prompt 3 (Natural)"
    },
    {
      "id": 33,
      "type": "WAS_Number_Counter",
      "pos": [50, 950],
      "size": [320, 120],
      "inputs": [],
      "outputs": [{"name": "NUMBER", "type": "NUMBER", "links": [43]}],
      "widgets_values": [1, 21, 1, 1],
      "title": "Character Selector"
    },
    {
      "id": 2,
      "type": "CLIPTextEncode",
      "pos": [550, 350],
      "size": [400, 150],
      "inputs": [{"name": "clip", "type": "CLIP", "link": 1}],
      "outputs": [{"name": "CONDITIONING", "type": "CONDITIONING", "links": [2]}],
      "widgets_values": ["Load prompt from file"],
      "title": "Encode Prompt 1"
    },
    {
      "id": 3,
      "type": "CLIPTextEncode",
      "pos": [550, 550],
      "size": [400, 150],
      "inputs": [{"name": "clip", "type": "CLIP", "link": 1}],
      "outputs": [{"name": "CONDITIONING", "type": "CONDITIONING", "links": [3]}],
      "widgets_values": ["Load prompt from file"],
      "title": "Encode Prompt 2"
    },
    {
      "id": 4,
      "type": "CLIPTextEncode",
      "pos": [550, 750],
      "size": [400, 150],
      "inputs": [{"name": "clip", "type": "CLIP", "link": 1}],
      "outputs": [{"name": "CONDITIONING", "type": "CONDITIONING", "links": [4]}],
      "widgets_values": ["Load prompt from file"],
      "title": "Encode Prompt 3"
    },
    {
      "id": 5,
      "type": "CheckpointLoaderSimple",
      "pos": [1000, 50],
      "size": [320, 100],
      "inputs": [],
      "outputs": [{"name": "MODEL", "type": "MODEL", "links": [5]}, {"name": "CLIP", "type": "CLIP", "links": [1]}],
      "widgets_values": ["flux1-dev-fp8.safetensors"],
      "title": "Load FLUX Model"
    },
    {
      "id": 8,
      "type": "KSampler",
      "pos": [1000, 350],
      "size": [320, 470],
      "inputs": [{"name": "model", "type": "MODEL", "link": 5}, {"name": "positive", "type": "CONDITIONING", "link": 2}],
      "outputs": [{"name": "LATENT", "type": "LATENT", "links": [17]}],
      "widgets_values": [11111, "randomize", 20, 1.0, "euler", "simple", 1.0, 1024, 1024],
      "title": "Generate Image 1"
    },
    {
      "id": 9,
      "type": "KSampler",
      "pos": [1000, 550],
      "size": [320, 470],
      "inputs": [{"name": "model", "type": "MODEL", "link": 5}, {"name": "positive", "type": "CONDITIONING", "link": 3}],
      "outputs": [{"name": "LATENT", "type": "LATENT", "links": [18]}],
      "widgets_values": [22222, "randomize", 20, 1.0, "euler", "simple", 1.0, 1024, 1024],
      "title": "Generate Image 2"
    },
    {
      "id": 10,
      "type": "KSampler",
      "pos": [1000, 750],
      "size": [320, 470],
      "inputs": [{"name": "model", "type": "MODEL", "link": 5}, {"name": "positive", "type": "CONDITIONING", "link": 4}],
      "outputs": [{"name": "LATENT", "type": "LATENT", "links": [19]}],
      "widgets_values": [33333, "randomize", 20, 1.0, "euler", "simple", 1.0, 1024, 1024],
      "title": "Generate Image 3"
    },
    {
      "id": 14,
      "type": "SaveImage",
      "pos": [1400, 350],
      "size": [320, 280],
      "inputs": [{"name": "images", "type": "IMAGE"}],
      "outputs": [],
      "widgets_values": ["char_face_01"],
      "title": "Save Image 1"
    },
    {
      "id": 15,
      "type": "SaveImage",
      "pos": [1400, 550],
      "size": [320, 280],
      "inputs": [{"name": "images", "type": "IMAGE"}],
      "outputs": [],
      "widgets_values": ["char_face_02"],
      "title": "Save Image 2"
    },
    {
      "id": 16,
      "type": "SaveImage",
      "pos": [1400, 750],
      "size": [320, 280],
      "inputs": [{"name": "images", "type": "IMAGE"}],
      "outputs": [],
      "widgets_values": ["char_face_03"],
      "title": "Save Image 3"
    }
  ],
  "links": [[1, 5, 1, 2, 0, "CLIP"], [2, 2, 0, 8, 1, "CONDITIONING"], [3, 3, 0, 9, 1, "CONDITIONING"], [4, 4, 0, 10, 1, "CONDITIONING"], [5, 5, 0, 8, 0, "MODEL"], [17, 8, 0, 14, 0, "LATENT"], [18, 9, 0, 15, 0, "LATENT"], [19, 10, 0, 16, 0, "LATENT"]],
  "groups": [],
  "config": {},
  "extra": {},
  "version": 0.4
}
WFEOF
echo -e "${GREEN}✓ Workflow created${NC}"

# Step 10: Create Launch Script
echo -e "${YELLOW}[10/10] Creating launch script...${NC}"
cat > "$COMFYUI_DIR/start_rtx5090.sh" << 'LSEOF'
#!/bin/bash
cd "$(dirname "$0")"
echo "Starting ComfyUI on RTX 5090..."
export CUDA_VISIBLE_DEVICES=0
export PYTORCH_CUDA_ALLOC_CONF="max_split_size_mb:512"
python3 main.py \
    --listen 0.0.0.0 \
    --port 8188 \
    --highvram \
    --fp8_e4m3fn-unet \
    --fp8_e5m2-unet \
    --bf16-unet \
    --disable-xformers \
    "$@"
LSEOF
chmod +x "$COMFYUI_DIR/start_rtx5090.sh"
echo -e "${GREEN}✓ Launch script created${NC}"

echo ""
echo "========================================"
echo -e "${GREEN}SETUP COMPLETE!${NC}"
echo "========================================"
echo ""
echo "NEXT STEPS:"
echo ""
echo "1. Download FLUX model (17GB, ~20 min):"
echo "   cd $COMFYUI_DIR/models/checkpoints"
echo "   wget -c 'https://huggingface.co/Kijai/flux-fp8/resolve/main/flux1-dev-fp8.safetensors'"
echo ""
echo "2. Start ComfyUI:"
echo "   cd $COMFYUI_DIR"
echo "   ./start_rtx5090.sh"
echo ""
echo "3. Access ComfyUI at your pod's URL (port 8188)"
echo ""
echo "4. Load workflow: rtx5090_automated.json"
echo "   (Located in: $COMFYUI_DIR/user/workflows/)"
echo ""
echo "5. Set Character Selector and generate!"
echo ""
echo "========================================"
echo "Files created:"
echo "  • $PROJECT_DIR/scripts/generate_premium_prompts.py"
echo "  • $PROJECT_DIR/input/prompts_premium_*.txt"
echo "  • $COMFYUI_DIR/user/workflows/rtx5090_automated.json"
echo "  • $COMFYUI_DIR/start_rtx5090.sh"
echo "========================================"
