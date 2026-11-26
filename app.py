import os
import pandas as pd
import streamlit as st
from services.ai_helper import transcribe_video, generate_youtube_metadata, research_shorts_ideas
from services.yt_uploader import login_youtube_session, upload_video_to_youtube
from services.thumbnail_gen import extract_best_frame, create_thumbnail
from services.db_tracker import init_db, add_content, get_all_contents, update_content_metrics

init_db()
st.set_page_config(page_title="Creator Studio AI Dashboard", layout="wide")

with st.sidebar:
    st.title("🎬 Creator Studio AI")
    st.caption("Dashboard Lokal All-in-One untuk YT Shorts & Video")
    if st.button("🔑 Login YouTube Studio", use_container_width=True):
        with st.spinner("Membuka browser... Login lalu tutup jendela browser setelah masuk Studio."):
            login_youtube_session()
        st.success("Sesi login tersimpan!")

    st.divider()
    model_name = st.text_input("Model Ollama Lokal", value="qwen2.5:7b")

tab1, tab2, tab3 = st.tabs([
    "💡 Riset Ide & Naskah Shorts",
    "🚀 Studio Upload & Thumbnail",
    "📊 Tracker & Analisis Konten"
])

# --- TAB 1: RISET IDE SHORTS ---
with tab1:
    st.header("Riset Tren & Generator Naskah YT Shorts")
    niche = st.text_input("Masukkan Niche / Topik", placeholder="Misal: Misteri sejarah, Fakta psikologi, Tips AI gratis")
    if st.button("🔍 Cari Ide & Buat Naskah Shorts", type="primary"):
        if niche.strip():
            with st.spinner("Mencari tren terbaru & merancang naskah Shorts..."):
                st.session_state["ideas"] = research_shorts_ideas(niche, model_name=model_name)
        else:
            st.warning("Isi topik atau niche terlebih dahulu.")

    if "ideas" in st.session_state:
        for idx, idea in enumerate(st.session_state["ideas"]):
            with st.container(border=True):
                st.subheader(f"{idx+1}. {idea.get('title', '')}")
                st.markdown(f"**Hook 3 Detik Pertama:** {idea.get('hook', '')}")
                st.markdown(f"**Naskah Shorts:**\n{idea.get('script', '')}")
                st.caption(f"Saran Visual: {idea.get('visual_cue', '')}")
                if st.button("➕ Simpan ke Daftar Rencana Konten", key=f"save_idea_{idx}"):
                    add_content(idea.get("title", ""), "Shorts", "Ide", idea.get("hook", ""))
                    st.toast("Ide tersimpan ke Tracker!")

# --- TAB 2: STUDIO UPLOAD & THUMBNAIL ---
with tab2:
    st.header("Studio Metadata, Thumbnail & Auto-Upload")
    col_left, col_right = st.columns([1, 1])

    with col_left:
        uploaded_file = st.file_uploader("1. Pilih File Video (.mp4, .mov, .mkv)", type=["mp4", "mov", "mkv"])
        is_shorts = st.checkbox("Format YT Shorts (Vertikal 9:16)", value=True)
        topic_hint = st.text_input("Konteks / Topik Singkat (opsional)")

        if uploaded_file is not None:
            os.makedirs("videos", exist_ok=True)
            video_path = os.path.join("videos", uploaded_file.name)
            with open(video_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            st.video(video_path)

            if st.button("✨ Generate Metadata & Bahan Thumbnail AI", type="primary"):
                with st.spinner("Mentranskrip suara video..."):
                    transcript = transcribe_video(video_path)
                    st.session_state["transcript"] = transcript

                with st.spinner("Menyusun judul, deskripsi & teks thumbnail..."):
                    meta = generate_youtube_metadata(transcript, topic_hint, model_name=model_name)
                    st.session_state["title"] = meta.get("title", "")
                    st.session_state["description"] = meta.get("description", "")
                    st.session_state["thumb_text"] = meta.get("thumbnail_text", "WAJIB TONTON!")

                raw_frame = extract_best_frame(video_path, position_ratio=0.25)
                thumb_out = create_thumbnail(raw_frame, st.session_state["thumb_text"], is_shorts=is_shorts)
                st.session_state["raw_frame"] = raw_frame
                st.session_state["thumb_path"] = thumb_out

    with col_right:
        if "title" in st.session_state:
            st.subheader("2. Review Metadata & Desain Thumbnail")
            with st.expander("Lihat Transkrip Audio"):
                st.write(st.session_state.get("transcript", ""))

            final_title = st.text_input("Judul Video", value=st.session_state["title"], max_chars=100)
            final_desc = st.text_area("Deskripsi Video", value=st.session_state["description"], height=140)

            st.markdown("**Kustomisasi Thumbnail / Cover**")
            frame_pos = st.slider("Posisi Frame Video (%)", 5, 95, 25)
            thumb_text = st.text_input("Teks Besar Thumbnail", value=st.session_state.get("thumb_text", ""))
            if st.button("🔄 Perbarui Gambar Thumbnail"):
                raw_frame = extract_best_frame(video_path, position_ratio=frame_pos / 100.0)
                st.session_state["thumb_path"] = create_thumbnail(raw_frame, thumb_text, is_shorts=is_shorts)

            if "thumb_path" in st.session_state and os.path.exists(st.session_state["thumb_path"]):
                st.image(st.session_state["thumb_path"], caption="Preview Thumbnail / Cover", width=280 if is_shorts else 420)

            visibility = st.selectbox("Visibilitas Upload", ["PRIVATE", "UNLISTED", "PUBLIC"], index=0)

            if st.button("🚀 Upload ke YouTube & Catat ke Tracker", type="primary"):
                try:
                    with st.spinner("Bot Playwright sedang mengunggah ke YouTube Studio..."):
                        status = upload_video_to_youtube(
                            video_path=video_path,
                            title=final_title,
                            description=final_desc,
                            visibility=visibility,
                            thumbnail_path=None if is_shorts else st.session_state.get("thumb_path")
                        )
                    add_content(final_title, "Shorts" if is_shorts else "Video Reguler", f"Uploaded ({visibility})", "")
                    st.success(status)
                except Exception as e:
                    st.error(f"Terjadi kendala saat upload: {e}")

# --- TAB 3: TRACKER & ANALISIS ---
with tab3:
    st.header("Tracker Produksi & Analisis Konten")
    rows = get_all_contents()
    if rows:
        df = pd.DataFrame(rows, columns=["ID", "Judul Konten", "Format", "Status", "Catatan / Hook", "Views", "Tanggal"])
        col_m1, col_m2, col_m3 = st.columns(3)
        col_m1.metric("Total Konten Tercatat", len(df))
        col_m2.metric("Sudah Diupload", len(df[df["Status"].str.contains("Uploaded")]))
        col_m3.metric("Total Views Tercatat", int(df["Views"].sum()))

        st.dataframe(df, use_container_width=True, hide_index=True)

        st.subheader("Update Status / Performa Views")
        c1, c2, c3, c4 = st.columns([1, 2, 1, 1])
        sel_id = c1.number_input("ID Konten", min_value=1, step=1)
        new_status = c2.selectbox("Status Baru", ["Ide", "Proses Edit", "Siap Upload", "Uploaded (PRIVATE)", "Uploaded (PUBLIC)"])
        new_views = c3.number_input("Jumlah Views", min_value=0, step=10)
        if c4.button("Simpan Update"):
            update_content_metrics(int(sel_id), new_status, int(new_views))
            st.rerun()
    else:
        st.info("Belum ada data konten. Mulai buat ide di Tab 1 atau unggah video di Tab 2!")
