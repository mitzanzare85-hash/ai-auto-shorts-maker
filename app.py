
import streamlit as st
st.set_page_config(
    page_title="Viral Shorts AI",
    page_icon="🎬",
    layout="wide"
)

st._config.set_option("server.maxUploadSize", 500)
import cv2
import os
import tempfile
import subprocess
import zipfile
import io
import imageio_ffmpeg

st.set_page_config(
    page_title="AI Auto Shorts Maker",
    page_icon="🎬",
    layout="wide"
)

st.title("🎬 AI Auto Shorts Maker")
st.write("Convert Long Videos Into Short Videos")


video = st.file_uploader(
    "Upload Your Long Video",
    type=["mp4", "mov", "mkv"]
)


duration = st.selectbox(
    "Select Each Short Duration",
    [15, 30, 60]
)

if video:
    st.video(video)

    if st.button("🚀 Generate Shorts", type="primary"):

        with st.spinner("Creating your Shorts..."):

            try:
                with tempfile.TemporaryDirectory() as temp:
                    input_path = os.path.join(temp, "input.mp4")

                    with open(input_path, "wb") as f:
                        f.write(video.getbuffer())

                    cap = cv2.VideoCapture(input_path)

                    fps = cap.get(cv2.CAP_PROP_FPS)
                    frames = cap.get(cv2.CAP_PROP_FRAME_COUNT)
                    total_duration = frames / fps if fps > 0 else 0

                    cap.release()

                    if total_duration <= 0:
                        st.error("Could not read video duration.")
                        st.stop()

                    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

                    clip_count = min(
                        10,
                        int(total_duration // duration)
                    )

                    if clip_count == 0:
                        st.warning(
                            "Video is shorter than selected duration."
                        )
                        st.stop()

                    zip_buffer = io.BytesIO()
                    made = 0

                    with zipfile.ZipFile(
                        zip_buffer, "w"
                    ) as archive:

                        for i in range(clip_count):

                            start = i * duration
                            output_path = os.path.join(
                                temp, f"short_{i+1}.mp4"
                            )

                            command = [
                                ffmpeg,
                                "-y",
                                "-ss", str(start),
                                "-i", input_path,
                                "-t", str(duration),
                                "-vf",
                                "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920",
                                "-c:v", "libx264",
                                "-preset", "veryfast",
                                "-crf", "23",
                                "-c:a", "aac",
                                "-b:a", "128k",
                                "-movflags", "+faststart",
                                output_path
                            ]

                            result = subprocess.run(
                                command,
                                capture_output=True,
                                text=True
                            )

                            if result.returncode == 0 and os.path.exists(output_path):
                                with open(output_path, "rb") as f:
                                    data = f.read()

                                archive.writestr(
                                    f"Short_{i+1}.mp4",
                                    data
                                )
                                made += 1

                    if made:
                        st.success(
                            f"Successfully created {made} Shorts!"
                        )

                        st.download_button(
                            "⬇️ Download All Shorts (ZIP)",
                            data=zip_buffer.getvalue(),
                            file_name="My_Shorts.zip",
                            mime="application/zip"
                        )
                    else:
                        st.error("Shorts could not be created.")

            except Exception as e:
                st.error(f"Error: {e}")




