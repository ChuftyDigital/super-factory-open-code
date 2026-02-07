@echo off
REM ComfyUI Model and Node Installation Script for Windows
REM Downloads all required models for the Character Generation System
REM
REM Usage: install_comfyui_requirements.bat [comfyui_path]
REM Default path: C:\ComfyUI

title ComfyUI Model Installer

echo ==========================================
echo ComfyUI Model ^& Node Installer
echo Character Generation System
echo ==========================================

REM Configuration
set "COMFYUI_PATH=%~1"
if "%~1"=="" set "COMFYUI_PATH=C:\ComfyUI"

set "MODELS_DIR=%COMFYUI_PATH%\models"
set "CUSTOM_NODES_DIR=%COMFYUI_PATH%\custom_nodes"

REM Check if ComfyUI directory exists
if not exist "%COMFYUI_PATH%" (
    echo [ERROR] ComfyUI directory not found: %COMFYUI_PATH%
    echo Please specify the correct path:
    echo   install_comfyui_requirements.bat C:\path\to\ComfyUI
    pause
    exit /b 1
)

echo [INFO] ComfyUI found at: %COMFYUI_PATH%

REM Create directory structure
echo [INFO] Creating directory structure...
if not exist "%MODELS_DIR%\checkpoints" mkdir "%MODELS_DIR%\checkpoints"
if not exist "%MODELS_DIR%\clip" mkdir "%MODELS_DIR%\clip"
if not exist "%MODELS_DIR%\clip_vision" mkdir "%MODELS_DIR%\clip_vision"
if not exist "%MODELS_DIR%\controlnet" mkdir "%MODELS_DIR%\controlnet"
if not exist "%MODELS_DIR%\ipadapter" mkdir "%MODELS_DIR%\ipadapter"
if not exist "%MODELS_DIR%\instantid" mkdir "%MODELS_DIR%\instantid"
if not exist "%MODELS_DIR%\upscale_models" mkdir "%MODELS_DIR%\upscale_models"
if not exist "%MODELS_DIR%\ultralytics\bbox" mkdir "%MODELS_DIR%\ultralytics\bbox"
if not exist "%MODELS_DIR%\sams" mkdir "%MODELS_DIR%\sams"
echo [INFO] Directory structure created

REM Check for Python and pip
echo [INFO] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found. Please install Python 3.10 or higher.
    pause
    exit /b 1
)

REM Check for git
echo [INFO] Checking Git installation...
git --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Git not found. Please install Git.
    pause
    exit /b 1
)

REM Install huggingface-hub for downloading
echo [INFO] Installing huggingface-hub...
pip install -q huggingface-hub

REM Download function using huggingface-cli
:download_model
set "MODEL_URL=%~1"
set "OUTPUT_PATH=%~2"
set "MODEL_NAME=%~3"

if exist "%OUTPUT_PATH%" (
    echo [INFO] %MODEL_NAME% already exists, skipping
    goto :eof
)

echo [INFO] Downloading %MODEL_NAME%...
huggingface-cli download %MODEL_URL% --local-dir "%OUTPUT_PATH%" --local-dir-use-symlinks False
if errorlevel 1 (
    echo [WARN] Failed to download %MODEL_NAME%, you may need to download manually
)
goto :eof

REM Download core models
echo.
echo [INFO] Downloading core diffusion models...
echo This will take several minutes and ~12GB of space...
echo.

REM Z-Image Base Model
if not exist "%MODELS_DIR%\checkpoints\z_image_base.safetensors" (
    echo [INFO] Downloading Z-Image Base Model (~6GB)...
    huggingface-cli download Comfy-Org/z_image_Base --local-dir "%MODELS_DIR%\checkpoints" --include "*.safetensors" --local-dir-use-symlinks False
) else (
    echo [INFO] Z-Image Base already exists, skipping
)

REM Z-Image Turbo Model
if not exist "%MODELS_DIR%\checkpoints\z_image_turbo.safetensors" (
    echo [INFO] Downloading Z-Image Turbo Model (~6GB)...
    huggingface-cli download Comfy-Org/z_image_Turbo --local-dir "%MODELS_DIR%\checkpoints" --include "*.safetensors" --local-dir-use-symlinks False
) else (
    echo [INFO] Z-Image Turbo already exists, skipping
)

REM Download CLIP Vision
if not exist "%MODELS_DIR%\clip_vision\CLIP-ViT-H-14-laion2B-s32B-b79K.safetensors" (
    echo [INFO] Downloading CLIP Vision model (~2GB)...
    huggingface-cli download h94/IP-Adapter --local-dir "%MODELS_DIR%\clip_vision" --include "models/image_encoder/*" --local-dir-use-symlinks False
    REM Rename the file
    if exist "%MODELS_DIR%\clip_vision\models\image_encoder\model.safetensors" (
        move "%MODELS_DIR%\clip_vision\models\image_encoder\model.safetensors" "%MODELS_DIR%\clip_vision\CLIP-ViT-H-14-laion2B-s32B-b79K.safetensors"
        rmdir /s /q "%MODELS_DIR%\clip_vision\models"
    )
) else (
    echo [INFO] CLIP Vision already exists, skipping
)

REM Download IPAdapter models
echo [INFO] Downloading IPAdapter models...
if not exist "%MODELS_DIR%\ipadapter\ip-adapter-plus_sd15.bin" (
    huggingface-cli download h94/IP-Adapter --local-dir "%MODELS_DIR%\ipadapter" --include "models/ip-adapter-plus_sd15.bin" --local-dir-use-symlinks False
)
if not exist "%MODELS_DIR%\ipadapter\ip-adapter-plus_sdxl_vit-h.bin" (
    huggingface-cli download h94/IP-Adapter --local-dir "%MODELS_DIR%\ipadapter" --include "models/ip-adapter-plus_sdxl_vit-h.bin" --local-dir-use-symlinks False
)

REM Download InstantID models
echo [INFO] Downloading InstantID models...
if not exist "%MODELS_DIR%\instantid\ip-adapter.bin" (
    huggingface-cli download InstantX/InstantID --local-dir "%MODELS_DIR%\instantid" --include "ip-adapter.bin" --local-dir-use-symlinks False
)
if not exist "%MODELS_DIR%\controlnet\diffusion_pytorch_model.safetensors" (
    huggingface-cli download InstantX/InstantID --local-dir "%MODELS_DIR%\controlnet" --include "ControlNetModel/diffusion_pytorch_model.safetensors" --local-dir-use-symlinks False
    REM Move file up if in subdirectory
    if exist "%MODELS_DIR%\controlnet\ControlNetModel\diffusion_pytorch_model.safetensors" (
        move "%MODELS_DIR%\controlnet\ControlNetModel\diffusion_pytorch_model.safetensors" "%MODELS_DIR%\controlnet\"
        rmdir /s /q "%MODELS_DIR%\controlnet\ControlNetModel"
    )
)

REM Download ControlNet models
echo [INFO] Downloading ControlNet models...
if not exist "%MODELS_DIR%\controlnet\control_v11p_sd15_openpose.pth" (
    huggingface-cli download lllyasviel/ControlNet-v1-1 --local-dir "%MODELS_DIR%\controlnet" --include "control_v11p_sd15_openpose.pth" --local-dir-use-symlinks False
)

REM Download upscale models
echo [INFO] Downloading upscale models...
if not exist "%MODELS_DIR%\upscale_models\4x-ClearRealityV1.pth" (
    huggingface-cli download uwg/upscaler --local-dir "%MODELS_DIR%\upscale_models" --include "ESRGAN/4x-ClearRealityV1.pth" --local-dir-use-symlinks False
    REM Move file up if in subdirectory
    if exist "%MODELS_DIR%\upscale_models\ESRGAN\4x-ClearRealityV1.pth" (
        move "%MODELS_DIR%\upscale_models\ESRGAN\4x-ClearRealityV1.pth" "%MODELS_DIR%\upscale_models\"
        rmdir /s /q "%MODELS_DIR%\upscale_models\ESRGAN"
    )
)

REM Download face detection models
echo [INFO] Downloading face detection models...
if not exist "%MODELS_DIR%\ultralytics\bbox\face_yolov8m.pt" (
    huggingface-cli download Bingsu/adetailer --local-dir "%MODELS_DIR%\ultralytics\bbox" --include "face_yolov8m.pt" --local-dir-use-symlinks False
)
if not exist "%MODELS_DIR%\sams\sam_vit_b_01ec64.pth" (
    huggingface-cli download daswerth/sd-webui-segment-anything --local-dir "%MODELS_DIR%\sams" --include "sam_vit_b_01ec64.pth" --local-dir-use-symlinks False
)

REM Install custom nodes
echo.
echo [INFO] Installing custom nodes...
cd /d "%CUSTOM_NODES_DIR%"

REM ComfyUI-Manager
if not exist "ComfyUI-Manager" (
    echo [INFO] Installing ComfyUI-Manager...
    git clone https://github.com/ltdrdata/ComfyUI-Manager.git
    cd ComfyUI-Manager
    pip install -q -r requirements.txt
    cd ..
) else (
    echo [INFO] ComfyUI-Manager already installed, updating...
    cd ComfyUI-Manager
    git pull
    cd ..
)

REM IPAdapter Plus
if not exist "ComfyUI_IPAdapter_plus" (
    echo [INFO] Installing IPAdapter Plus...
    git clone https://github.com/cubiq/ComfyUI_IPAdapter_plus.git
) else (
    echo [INFO] IPAdapter Plus already installed, updating...
    cd ComfyUI_IPAdapter_plus
    git pull
    cd ..
)

REM InstantID
if not exist "ComfyUI_InstantID" (
    echo [INFO] Installing InstantID...
    git clone https://github.com/cubiq/ComfyUI_InstantID.git
) else (
    echo [INFO] InstantID already installed, updating...
    cd ComfyUI_InstantID
    git pull
    cd ..
)

REM Impact Pack
if not exist "ComfyUI-Impact-Pack" (
    echo [INFO] Installing Impact Pack...
    git clone https://github.com/ltdrdata/ComfyUI-Impact-Pack.git
    cd ComfyUI-Impact-Pack
    pip install -q -r requirements.txt
    cd ..
) else (
    echo [INFO] Impact Pack already installed, updating...
    cd ComfyUI-Impact-Pack
    git pull
    pip install -q -r requirements.txt
    cd ..
)

REM ControlNet Aux
if not exist "comfyui_controlnet_aux" (
    echo [INFO] Installing ControlNet Aux...
    git clone https://github.com/Fannovel16/comfyui_controlnet_aux.git
    cd comfyui_controlnet_aux
    pip install -q -r requirements.txt
    cd ..
) else (
    echo [INFO] ControlNet Aux already installed, updating...
    cd comfyui_controlnet_aux
    git pull
    pip install -q -r requirements.txt
    cd ..
)

echo [INFO] Custom nodes installed/updated

REM Verify installation
echo.
echo ==========================================
echo Verifying installation...
echo ==========================================

set "MISSING="

if not exist "%MODELS_DIR%\checkpoints\z_image_base.safetensors" set "MISSING=%MISSING% Z-Image Base"
if not exist "%MODELS_DIR%\checkpoints\z_image_turbo.safetensors" set "MISSING=%MISSING% Z-Image Turbo"
if not exist "%MODELS_DIR%\clip_vision\CLIP-ViT-H-14-laion2B-s32B-b79K.safetensors" set "MISSING=%MISSING% CLIP Vision"
if not exist "%MODELS_DIR%\ipadapter\ip-adapter-plus_sd15.bin" set "MISSING=%MISSING% IPAdapter SD1.5"
if not exist "%MODELS_DIR%\ipadapter\ip-adapter-plus_sdxl_vit-h.bin" set "MISSING=%MISSING% IPAdapter SDXL"
if not exist "%MODELS_DIR%\instantid\ip-adapter.bin" set "MISSING=%MISSING% InstantID"
if not exist "%MODELS_DIR%\controlnet\diffusion_pytorch_model.safetensors" set "MISSING=%MISSING% InstantID ControlNet"
if not exist "%MODELS_DIR%\controlnet\control_v11p_sd15_openpose.pth" set "MISSING=%MISSING% OpenPose ControlNet"
if not exist "%MODELS_DIR%\upscale_models\4x-ClearRealityV1.pth" set "MISSING=%MISSING% 4x ClearReality"
if not exist "%MODELS_DIR%\ultralytics\bbox\face_yolov8m.pt" set "MISSING=%MISSING% YOLO Face"
if not exist "%MODELS_DIR%\sams\sam_vit_b_01ec64.pth" set "MISSING=%MISSING% SAM"
if not exist "%CUSTOM_NODES_DIR%\ComfyUI-Manager" set "MISSING=%MISSING% ComfyUI-Manager"
if not exist "%CUSTOM_NODES_DIR%\ComfyUI_IPAdapter_plus" set "MISSING=%MISSING% IPAdapter Plus"
if not exist "%CUSTOM_NODES_DIR%\ComfyUI_InstantID" set "MISSING=%MISSING% InstantID"
if not exist "%CUSTOM_NODES_DIR%\ComfyUI-Impact-Pack" set "MISSING=%MISSING% Impact Pack"

echo.
if "!MISSING!"=="" (
    echo [SUCCESS] All models and nodes installed successfully!
    echo ==========================================
    echo.
    echo Next steps:
    echo 1. Start ComfyUI: python %COMFYUI_PATH%\main.py
    echo 2. Load the workflow from: workflows\master_character_generation_workflow.json
    echo 3. Run: python scripts\organize_reference_images.py
    echo 4. Add your 63 reference images
    echo 5. Start batch generation!
) else (
    echo [WARNING] Some components may be missing:
    echo %MISSING%
    echo.
    echo Check the messages above for download errors.
    echo You may need to download some models manually.
)

echo.
pause