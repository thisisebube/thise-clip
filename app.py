import streamlit as st
import os
import shutil
from dotenv import load_dotenv
from downloader import download_video
from analyzer import analyze_video_for_clips
from cutter import cut_clips

load_dotenv()

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="ClipForge",
    page_icon="✂️",
    layout="centered"
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@700;800&family=DM+Sans:wght@400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

h1, h2, h3 {
    font-family: 'Syne', sans-serif;
}

.stApp {
    background: #0a0a0f;
    color: #f0f0f0;
}

.clip-card {
    background: #13131a;
    border: 1px solid #2a2a3a;
    border-radius: 12px;
    padding: 1.2rem 1.4rem;
    margin-bottom: 1rem;
}

.clip-title {
    font-family: 'Syne', sans-serif;
    font-size: 1.05rem;
    font-weight: 700;
    color: #c8f55a;
    margin-bottom: 0.3rem;
}

.clip-meta {
    font-size: 0.82rem;
    color: #888;
    margin-bottom: 0.5rem;
}

.clip-hook {
    font-size: 0.88rem;
    color: #ccc;
    font-style: italic;
    border-left: 3px solid #c8f55a;
    padding-left: 0.7rem;
    margin-top: 0.5rem;
}

.score-badge {
    display: inline-block;
    background: #c8f55a;
    color: #0a0a0f;
    font-weight: 700;
    font-size: 0.78rem;
    padding: 2px 10px;
    border-radius: 20px;
    margin-left: 8px;
    font-family: 'Syne', sans-serif;
}

.header-sub {
    color: #666;
    font-size: 0.95rem;
    margin-top: -0.8rem;
    margin-bottom: 2rem;
}
</style>
""", unsafe_allow_html=True)

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("# ✂️ ClipForge")
st.markdown('<p class="header-sub">Paste a video URL. Get viral-ready short clips — powered by Gemini.</p>', unsafe_allow_html=True)

st.divider()

# ── Inputs ────────────────────────────────────────────────────────────────────
api_key = st.text_input(
    "Gemini API Key",
    type="password",
    placeholder="AIza...",
    help="Get yours at aistudio.google.com"
)

video_url = st.text_input(
    "Video URL",
    placeholder="https://youtube.com/watch?v=... or TikTok / Instagram link"
)

col1, col2 = st.columns(2)
with col1:
    num_clips = st.slider("Number of clips", min_value=1, max_value=6, value=3)
with col2:
    clip_duration = st.slider("Target clip length (seconds)", min_value=30, max_value=90, value=60)

run = st.button("⚡ Generate Clips", use_container_width=True, type="primary")

# ── Pipeline ──────────────────────────────────────────────────────────────────
if run:
    if not api_key:
        st.error("Please enter your Gemini API key.")
        st.stop()
    if not video_url:
        st.error("Please enter a video URL.")
        st.stop()

    # Clean up previous run
    for folder in ["downloads", "clips"]:
        if os.path.exists(folder):
            shutil.rmtree(folder)

    # Step 1: Download
    with st.status("📥 Downloading video...", expanded=True) as status:
        try:
            video_path = download_video(video_url)
            st.write(f"Downloaded: `{os.path.basename(video_path)}`")
            status.update(label="✅ Download complete", state="complete")
        except Exception as e:
            st.error(f"Download failed: {e}")
            st.stop()

    # Step 2: Analyze with Gemini
    with st.status("🧠 Analyzing video with Gemini...", expanded=True) as status:
        try:
            clips = analyze_video_for_clips(video_path, api_key, num_clips, clip_duration)
            st.write(f"Found {len(clips)} clip candidates.")
            status.update(label="✅ Analysis complete", state="complete")
        except Exception as e:
            st.error(f"Gemini analysis failed: {e}")
            st.stop()

    # Step 3: Cut clips
    with st.status("✂️ Cutting clips...", expanded=True) as status:
        try:
            output_paths = cut_clips(video_path, clips)
            status.update(label=f"✅ {len(output_paths)} clips ready", state="complete")
        except Exception as e:
            st.error(f"Clip cutting failed: {e}")
            st.stop()

    st.divider()
    st.markdown("### 🎬 Your Clips")

    for i, (clip, path) in enumerate(zip(clips, output_paths)):
        duration = clip["end"] - clip["start"]
        st.markdown(f"""
        <div class="clip-card">
            <div class="clip-title">
                {clip['title']}
                <span class="score-badge">⚡ {clip['score']}/10</span>
            </div>
            <div class="clip-meta">⏱ {int(clip['start'])}s – {int(clip['end'])}s &nbsp;·&nbsp; {int(duration)}s long</div>
            <div class="clip-hook">"{clip['hook']}"</div>
        </div>
        """, unsafe_allow_html=True)

        with open(path, "rb") as f:
            st.download_button(
                label=f"⬇️ Download Clip {i+1}",
                data=f,
                file_name=os.path.basename(path),
                mime="video/mp4",
                key=f"dl_{i}"
            )

    st.success(f"Done! {len(output_paths)} clips generated.")
