import streamlit as st
from gtts import gTTS
from PIL import Image, ImageDraw
if not hasattr(Image, 'ANTIALIAS'):
    Image.ANTIALIAS = Image.Resampling.LANCZOS
from moviepy.editor import ImageClip, AudioFileClip, concatenate_videoclips
import requests
import urllib.parse
import tempfile
import os
import io

st.set_page_config(page_title="Aarya ReelMaker AI 2.0", page_icon="🎬", layout="centered")

st.title("🎬 Aarya ReelMaker AI 2.0: Auto Story-to-Reel Studio")
st.markdown("படங்களைப் பதிவேற்றத் தேவையில்லை! உங்கள் **தமிழ் கதையை** மட்டும் டைப் செய்யுங்கள் — AI தானாகவே 4 வெவ்வேறு காட்சிகள் மற்றும் தமிழ் குரலுடன் முழு **Instagram Reel** வீடியோவாக உருவாக்கித் தரும்!")

default_story = """அன்று இரவு ஆரியா தனது பழைய டைரியைத் திறந்தாள். மூன்று வருடங்களுக்கு முன்பு அவள் எழுதிய அந்த ஒரு வரியைப் பார்த்தாள் — "ஒருநாள் என் வாழ்க்கையே எனக்கான பதிலாக இருக்கும்!" அதன் கீழே இன்று ஒரு புதிய வரியை எழுதினாள் — "நான் திரும்பி வந்துவிட்டேன்... ஆனால் யாரிடமும் என்னை நிரூபிக்க அல்ல, எனக்காக வாழ!" அவள் டைரியை மூடினாள். அப்போது அவளுடைய போனுக்கு ஒரு புதிய மெசேஜ் வந்தது... Unknown Number: "ஆரியா... உன்னுடைய கதை இன்னும் முடியவில்லை!" அவள் அந்த மெசேஜைப் பார்த்துச் சிரித்தாள்... இது முடிவா? இல்லை, ஆரம்பமா? Episode 2-ல பாருங்க!"""

tamil_story = st.text_area("📝 உங்கள் எபிசோட் தமிழ் கதையை இங்கே எழுதவும்:", value=default_story, height=160)

scene_prompts = [
    "3D Pixar style Korean girl black hoodie reading diary night lamp",
    "3D Pixar style Korean girl black blazer writing diary determined face",
    "3D Pixar style Korean girl black top shocked looking at glowing phone",
    "3D Pixar style Korean girl black leather jacket night street smiling back"
]

fallback_colors = [(25, 25, 45), (45, 20, 40), (15, 35, 55), (35, 25, 20)]
scene_labels = ["SCENE 1: THE OLD DIARY", "SCENE 2: A NEW PROMISE", "SCENE 3: UNKNOWN MESSAGE", "SCENE 4: THE BEGINNING..."]

if st.button("✨ Auto-Generate Full Episode Reel (MP4)"):
    if not tamil_story.strip():
        st.warning("தயவுசெய்து தமிழ் கதையை உள்ளிடவும்!")
    else:
        with st.spinner("தமிழ் குரல் மற்றும் எபிசோட் ரீல்ஸ் வீடியோ உருவாகிறது... 25 வினாடிகள் காத்திருக்கவும்..."):
            try:
                temp_dir = tempfile.mkdtemp()
                
                audio_path = os.path.join(temp_dir, "narration.mp3")
                tts = gTTS(text=tamil_story, lang='ta', slow=False)
                tts.save(audio_path)
                audio_clip = AudioFileClip(audio_path)
                per_scene_duration = audio_clip.duration / len(scene_prompts)

                clips = []
                base_url = "https://image." + "pollinations.ai" + "/prompt/"
                for idx, prompt in enumerate(scene_prompts):
                    clean_path = os.path.join(temp_dir, f"scene_{idx}.png")
                    try:
                        encoded = urllib.parse.quote(prompt)
                        resp = requests.get(f"{base_url}{encoded}?width=720&height=1280&seed={200+idx}&nologo=true", timeout=25)
                        pil_img = Image.open(io.BytesIO(resp.content)).convert("RGB").resize((720, 1280))
                    except Exception:
                        pil_img = Image.new("RGB", (720, 1280), fallback_colors[idx])
                        draw = ImageDraw.Draw(pil_img)
                        draw.text((160, 620), scene_labels[idx], fill=(255, 215, 130))
                    
                    pil_img.save(clean_path)

                    clip = (ImageClip(clean_path)
                            .set_duration(per_scene_duration)
                            .resize(lambda t: 1 + 0.05 * (t / per_scene_duration)))
                    clips.append(clip)

                final_video = concatenate_videoclips(clips, method="compose").set_audio(audio_clip)
                output_path = os.path.join(temp_dir, "Aarya_Auto_Episode.mp4")
                final_video.write_videofile(output_path, fps=24, codec="libx264", audio_codec="aac", verbose=False, logger=None)

                st.success("🎉 உங்கள் முழு எபிசோட் ரீல்ஸ் தயாராகிவிட்டது!")
                with open(output_path, "rb") as f:
                    video_bytes = f.read()
                    st.video(video_bytes)
                    st.download_button("⬇️ Download Episode Reel (MP4)", data=video_bytes, file_name="Aarya_Episode_1_Auto.mp4", mime="video/mp4")
            except Exception as e:
                st.error(f"பிழை ஏற்பட்டது: {e}")
