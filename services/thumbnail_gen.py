import os
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

def extract_best_frame(video_path: str, output_path: str = "videos/raw_frame.jpg", position_ratio: float = 0.25) -> str:
    """Mengambil 1 frame gambar dari video berdasarkan posisi durasi (0.0 - 1.0)."""
    cap = cv2.VideoCapture(video_path)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    target_frame = max(0, min(total_frames - 1, int(total_frames * position_ratio)))
    cap.set(cv2.CAP_PROP_POS_FRAMES, target_frame)
    ret, frame = cap.read()
    cap.release()
    if not ret:
        raise ValueError("Gagal mengekstrak frame dari video.")
    cv2.imwrite(output_path, frame)
    return output_path

def create_thumbnail(
    image_path: str,
    hook_text: str,
    output_path: str = "videos/final_thumbnail.jpg",
    is_shorts: bool = False
) -> str:
    """Membuat thumbnail kontras tinggi dengan teks hook besar."""
    img = Image.open(image_path).convert("RGB")
    target_size = (1080, 1920) if is_shorts else (1280, 720)
    img = img.resize(target_size, Image.Resampling.LANCZOS)

    # Sedikit gelapkan gambar agar teks putih/kuning sangat terbaca
    enhancer = ImageEnhance.Brightness(img)
    img = enhancer.enhance(0.75)

    draw = ImageDraw.Draw(img)
    font_size = 110 if is_shorts else 95
    try:
        font = ImageFont.truetype("C:/Windows/Fonts/impact.ttf", font_size)
    except Exception:
        font = ImageFont.load_default()

    words = hook_text.upper().split()
    lines, current_line = [], ""
    max_chars = 14 if is_shorts else 18
    for word in words:
        if len(current_line + " " + word) <= max_chars:
            current_line = (current_line + " " + word).strip()
        else:
            lines.append(current_line)
            current_line = word
    if current_line:
        lines.append(current_line)

    w, h = img.size
    y_text = h * 0.62 if is_shorts else h * 0.55

    for line in lines[:3]:
        bbox = draw.textbbox((0, 0), line, font=font)
        text_w = bbox[2] - bbox[0]
        text_h = bbox[3] - bbox[1]
        x_text = (w - text_w) / 2

        # Outline hitam tebal
        outline = 6
        for dx in range(-outline, outline + 1):
            for dy in range(-outline, outline + 1):
                draw.text((x_text + dx, y_text + dy), line, font=font, fill="black")

        draw.text((x_text, y_text), line, font=font, fill="#FFD700")
        y_text += text_h + 18

    img.save(output_path, quality=95)
    return output_path
