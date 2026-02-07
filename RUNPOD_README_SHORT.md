RTX 5090 FLUX Reference Generator - Generates 63 premium AI character reference images using FLUX.1 Dev FP8 with cinema-grade prompts.

SETUP:
1. Deploy with RTX 5090 GPU
2. Download FLUX: cd /workspace/ComfyUI/models/checkpoints && wget -c 'https://huggingface.co/Kijai/flux-fp8/resolve/main/flux1-dev-fp8.safetensors'
3. Generate prompts: cd /workspace/super-factory-open-code && python3 scripts/generate_premium_prompts.py
4. Start ComfyUI: cd /workspace/ComfyUI && ./start_rtx5090.sh
5. Load workflow: rtx5090_flux_premium_automated.json
6. Set Character Selector 1-21, click Queue Prompt

INCLUDES:
• 21 unique characters (3 images each)
• Premium prompts (500+ words each)
• Full automation with WAS Node Suite
• RTX 5090 optimized (2x faster than 4090)
• CUDA 12.8 + PyTorch nightly
• Native FP8 support

PERFORMANCE:
• Per image: ~15-20 sec
• Per character (3): ~45-60 sec
• All 63 images: ~15-20 min
• VRAM: ~24GB

AUTO-SETUP:
PyTorch nightly, ComfyUI, WAS Node Suite, Triton for Blackwell

IMPORTANT:
• Use FP8 model for 2x speedup
• SageAttention disabled (causes sm_120 errors)
• xformers disabled (incompatible)
• Stop pod when not in use to save costs

COST: ~$1.00-1.50 per full run (Community Cloud)

FILES:
• Project: /workspace/super-factory-open-code
• ComfyUI: /workspace/ComfyUI
• Output: /workspace/ComfyUI/output
• Models: /workspace/ComfyUI/models/checkpoints