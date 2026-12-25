import streamlit as st
from gtts import gTTS
from PIL import Image
if not hasattr(Image, 'ANTIALIAS'):
    Image.ANTIALIAS = Image.Resampling.LANCZOS
from moviepy.editor import ImageClip, AudioFileClip, concatenate_videoclips
import tempfile
import os

st.set_page_config(page_title="Aarya ReelMaker AI", page_icon="🎬", layout="centered")

st.title("🎬 Aarya ReelMaker AI: Tamil Story-to-Reel Studio")
st.markdown("உங்கள் படங்களையும் தமிழ் கதையையும் பதிவேற்றுங்கள் — தானாகவே தமிழ் குரலுடன் Instagram Reel வீடியோவாக மாற்றித் தரும்!")

uploaded_images = st.file_uploader("📸 காட்சிப் படங்களை வரிசையாகத் தேர்ந்தெடுக்கவும் (Scenes 1–4)", type=["png", "jpg", "jpeg"], accept_multiple_files=True)

default_script = """அன்று இரவு ஆரியா தனது பழைய டைரியைத் திறந்தாள். மூன்று வருடங்களுக்கு முன்பு அவள் எழுதிய அந்த ஒரு வரியைப் பார்த்தாள் — ஒருநாள் என் வாழ்க்கையே எனக்கான பதிலாக இருக்கும்! அதன் கீழே இன்று ஒரு புதிய வரியை எழுதினாள் — நான் திரும்பி வந்துவிட்டேன்... ஆனால் யாரிடமும் என்னை நிரூபிக்க அல்ல, எனக்காக வாழ! அவள் டைரியை மூடினாள். அப்போது அவளுடைய போனுக்கு ஒரு புதிய மெசேஜ் வந்தது... Unknown Number: ஆரியா... உன்னுடைய கதை இன்னும் முடியவில்லை! அவள் அந்த மெசேஜைப் பார்த்துச் சிரித்தாள்... இது முடிவா? இல்லை, ஆரம்பமா?"""

tamil_script = st.text_area("📝 தமிழ் கதை வசனத்தை இங்கே டைப் செய்யவும் / ஒட்டவும்:", value=default_script, height=160)

if st.button("🎬 Generate Episode Video (MP4)"):
    if not uploaded_images or not tamil_script.strip():
        st.warning("தயவுசெய்து படங்களையும் தமிழ் வசனத்தையும் உள்ளிடவும்!")
    else:
        with st.spinner("தமிழ் குரல் மற்றும் எபிசோட் வீடியோ உருவாகிறது... 20 வினாடிகள் காத்திருக்கவும்..."):
            try:
                temp_dir = tempfile.mkdtemp()
                audio_path = os.path.join(temp_dir, "narration.mp3")
                tts = gTTS(text=tamil_script, lang='ta', slow=False)
                tts.save(audio_path)

                audio_clip = AudioFileClip(audio_path)
                total_duration = audio_clip.duration
                per_image_duration = total_duration / len(uploaded_images)

                clips = []
                for idx, img_file in enumerate(uploaded_images):
                    pil_img = Image.open(img_file).convert("RGB").resize((720, 1280))
                    img_path = os.path.join(temp_dir, f"scene_{idx}.png")
                    pil_img.save(img_path)

                    clip = (ImageClip(img_path)
                            .set_duration(per_image_duration)
                            .resize(lambda t: 1 + 0.04 * (t / per_image_duration)))
                    clips.append(clip)

                final_video = concatenate_videoclips(clips, method="compose").set_audio(audio_clip)
                output_path = os.path.join(temp_dir, "Aarya_Episode.mp4")
                final_video.write_videofile(output_path, fps=24, codec="libx264", audio_codec="aac", verbose=False, logger=None)

                st.success("✅ உங்கள் எபிசோட் வீடியோ தயாராகிவிட்டது!")
                with open(output_path, "rb") as f:
                    video_bytes = f.read()
                    st.video(video_bytes)
                    st.download_button("⬇️ Download Episode MP4", data=video_bytes, file_name="Aarya_Episode_1.mp4", mime="video/mp4")
            except Exception as e:
                st.error(f"பிழை ஏற்பட்டது: {e}")
