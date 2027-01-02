#!/bin/bash
# Herramientas para dar vida a imágenes (licencias Apache 2.0 y BSD, sirven para videos con ingresos). Unos 680 MB.
set -e; M=~/.cache/historias3d/vision; mkdir -p $M; cd $M; G=https://github.com; B=$G/danielgatis/rembg/releases/download/v0.0.0/sam_vit_b_01ec64
b(){ [ -s "$1" ] || { curl -fsSL -o "$1.p" "$2" && mv "$1.p" "$1"; }; }
b sam_enc.onnx $B.encoder.onnx & b sam_dec.onnx $B.decoder.onnx & b lama.pt $G/Sanster/models/releases/download/add_big_lama/big-lama.pt &
b depth.onnx $G/fabio-sim/Depth-Anything-ONNX/releases/download/v2.0.0/depth_anything_v2_vits.onnx & b realesr-general-x4v3.pth $G/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-general-x4v3.pth & wait
[ -d env ] || python3 -m venv env; env/bin/pip -q install torch onnxruntime opencv-python-headless numpy scipy pillow pymatting fonttools brotli; ls -la $M
