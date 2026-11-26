import json
import ollama
from faster_whisper import WhisperModel
from duckduckgo_search import DDGS

def transcribe_video(video_path: str) -> str:
    """Mentranskrip audio dari video menggunakan Faster-Whisper lokal."""
    model = WhisperModel("base", device="cpu", compute_type="int8")
    segments, _ = model.transcribe(video_path, beam_size=5)
    transcript = " ".join([segment.text.strip() for segment in segments])
    return transcript

def generate_youtube_metadata(transcript: str, topic_hint: str = "", model_name: str = "qwen2.5:7b") -> dict:
    """Membuat judul, deskripsi, teks thumbnail, dan tag SEO YouTube dalam Bahasa Indonesia."""
    prompt = f"""
Kamu adalah pakar SEO YouTube Indonesia. Buatkan metadata video YouTube yang menarik dan relevan berdasarkan transkrip berikut.
ATURAN WAJIB: Seluruh output HARUS ditulis dalam Bahasa Indonesia yang natural dan memancing rasa penasaran, meskipun transkrip aslinya mengandung bahasa Inggris.

Konteks tambahan dari kreator: {topic_hint if topic_hint else "Tidak ada"}

Transkrip video:
\"\"\"{transcript[:4000]}\"\"\"

Balas HANYA dalam format JSON valid tanpa teks pembuka atau penutup dengan struktur persis seperti ini:
{{
  "title": "Judul video Bahasa Indonesia maksimal 70 karakter yang bikin penasaran",
  "thumbnail_text": "Teks singkat 2-4 kata huruf kapital untuk thumbnail",
  "description": "Deskripsi video Bahasa Indonesia yang merangkum isi cerita, dilengkapi ajakan subscribe dan 5 hashtag relevan di akhir paragraf",
  "tags": ["tag1", "tag2", "tag3", "tag4", "tag5"]
}}
"""
    response = ollama.chat(
        model=model_name,
        messages=[{"role": "user", "content": prompt}],
        format="json"
    )
    return json.loads(response["message"]["content"])

def research_shorts_ideas(niche: str, model_name: str = "qwen2.5:7b") -> list:
    """Mencari topik trending dan merancang ide naskah YouTube Shorts yang ketat sesuai niche."""
    search_snippets = ""
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(f"cerita fakta {niche} viral indonesia", region="id-id", max_results=5))
            search_snippets = "\n".join([f"- {r.get('title', '')}: {r.get('body', '')}" for r in results])
    except Exception:
        search_snippets = "Tidak ada referensi eksternal."

    prompt = f"""
Kamu adalah kreator konten YouTube Shorts sukses di Indonesia yang spesialis di topik: "{niche}".

Berikut beberapa cuplikan hasil pencarian web sebagai inspirasi tambahan (ABAIKAN cuplikan yang tidak berkaitan dengan topik "{niche}"):
{search_snippets}

Tugasmu: Buatkan 3 ide konten YouTube Shorts (durasi 45-60 detik) yang 100% berfokus pada tema "{niche}" dalam Bahasa Indonesia yang seru dan bikin penasaran.

Balas HANYA dalam format JSON valid berupa objek dengan key "ideas" berisi array 3 item:
{{
  "ideas": [
    {{
      "title": "Judul menarik yang 100% bertema {niche}",
      "hook": "Kalimat pembuka 3 detik pertama agar penonton tidak scroll",
      "script": "Naskah lengkap padat dan mengalir (60-90 kata)",
      "visual_cue": "Saran visual/footage yang ditampilkan"
    }}
  ]
}}
"""
    response = ollama.chat(
        model=model_name,
        messages=[{"role": "user", "content": prompt}],
        format="json"
    )
    data = json.loads(response["message"]["content"])
    return data.get("ideas", [])
