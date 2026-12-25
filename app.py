import streamlit as st
from gtts import gTTS
from PIL import Image
if not hasattr(Image, 'ANTIALIAS'):
    Image.ANTIALIAS = Image.Resampling.LANCZOS
from moviepy.editor import ImageClip, AudioFileClip, concatenate_videoclips
import requests
import urllib.parse
import tempfile
import os

st.set_page_config(page_title="Aarya ReelMaker AI 2.0", page_icon="🎬", layout="centered")

st.title("🎬 Aarya ReelMaker AI 2.0: Auto Story-to-Reel Studio")
st.markdown("படங்களைப் பதிவேற்றத் தேவையில்லை! உங்கள் **தமிழ் கதையை** மட்டும் டைப் செய்யுங்கள் — AI தானாகவே 4 வெவ்வேறு காட்சிகள், ஆரியாவின் உடை மாற்றங்கள் மற்றும் தமிழ் குரலுடன் முழு **Instagram Reel** வீடியோவாக உருவாக்கித் தரும்!")

default_story = """அன்று இரவு ஆரியா தனது பழைய டைரியைத் திறந்தாள். மூன்று வருடங்களுக்கு முன்பு அவள் எழுதிய அந்த ஒரு வரியைப் பார்த்தாள் — ஒருநாள் என் வாழ்க்கையே எனக்கான பதிலாக இருக்கும்! அதன் கீழே இன்று ஒரு புதிய வரியை எழுதினாள் — நான் திரும்பி வந்துவிட்டேன்... ஆனால் யாரிடமும் என்னை நிரூபிக்க அல்ல, எனக்காக வாழ! அவள் டைரியை மூடினாள். அப்போது அவளுடைய போனுக்கு ஒரு புதிய மெசேஜ் வந்தது... Unknown Number: ஆரியா... உன்னுடைய கதை இன்னும் முடியவில்லை! அவள் அந்த மெசேஜைப் பார்த்துச் சிரித்தாள்... இது முடிவா? இல்லை, ஆரம்பமா?"""

tamil_story = st.text_area("📝 உங்கள் எபிசோட் தமிழ் கதையை இங்கே எழுதவும்:", value=default_story, height=160)

scene_prompts = [
    "Cinematic 3D Pixar animation style, 9:16 vertical, 19-year-old Korean-inspired girl Aarya with long straight dark hair wearing a stylish black hoodie, looking wistfully at an open vintage leather diary by a rainy window at night, warm golden lamp light, emotional face expression",
    "Cinematic 3D Pixar animation style, 9:16 vertical, the exact same 19-year-old Korean-inspired girl Aarya with long straight dark hair wearing a sleek black blazer, sitting at a wooden desk writing firmly in her diary with fierce determination in her eyes, warm fairy lights",
    "Cinematic 3D Pixar animation style, 9:16 vertical, close-up face reaction of the exact same 19-year-old Korean-inspired girl Aarya wearing a black casual knit top, holding a glowing smartphone in a dark room, eyes widened in subtle shock reading a mysterious message, dramatic blue and warm lighting",
    "Cinematic 3D Pixar animation style, 9:16 vertical, the exact same 19-year-old Korean-inspired girl Aarya wearing a stylish black leather jacket walking on a quiet city street under warm streetlamps at night, looking back over her shoulder with a mysterious confident smile"
]

if st.button("✨ Auto-Generate Full Episode Reel (MP4)"):
    if not tamil_story.strip():
        st.warning("தயவுசெய்து தமிழ் கதையை உள்ளிடவும்!")
    else:
        with st.spinner("AI தானாகவே 4 காட்சிப் படங்கள், தமிழ் குரல் மற்றும் வீடியோவை உருவாக்குகிறது... 40 வினாடிகள் காத்திருக்கவும்..."):
            try:
                temp_dir = tempfile.mkdtemp()
                
                # 1. Generate Tamil Narration Audio
                audio_path = os.path.join(temp_dir, "narration.mp3")
                tts = gTTS(text=tamil_story, lang='ta', slow=False)
                tts.save(audio_path)
                audio_clip = AudioFileClip(audio_path)
                per_scene_duration = audio_clip.duration / len(scene_prompts)

                # 2. Auto-Generate 4 AI Scene Images with Different Outfits & Reactions
                clips = []
                for idx, prompt in enumerate(scene_prompts):
                    encoded_prompt = urllib.parse.quote(prompt)
                    img_url = f"https://pollinations.ai{encoded_prompt}?width=720&height=1280&seed={100+idx}&nologo=true"
                    img_data = requests.get(img_url, timeout=60).content
                    
                    raw_path = os.path.join(temp_dir, f"raw_{idx}.jpg")
                    with open(raw_path, "wb") as f:
                        f.write(img_data)

                    pil_img = Image.open(raw_path).convert("RGB").resize((720, 1280))
                    clean_path = os.path.join(temp_dir, f"scene_{idx}.png")
                    pil_img.save(clean_path)

                    clip = (ImageClip(clean_path)
                            .set_duration(per_scene_duration)
                            .resize(lambda t: 1 + 0.05 * (t / per_scene_duration)))
                    clips.append(clip)

                # 3. Combine into Final MP4 Reel
                final_video = concatenate_videoclips(clips, method="compose").set_audio(audio_clip)
                output_path = os.path.join(temp_dir, "Aarya_Auto_Episode.mp4")
                final_video.write_videofile(output_path, fps=24, codec="libx264", audio_codec="aac", verbose=False, logger=None)

                st.success("🎉 படங்கள் பதிவேற்றாமலேயே உங்கள் முழு எபிசோட் ரீல்ஸ் தயாராகிவிட்டது!")
                with open(output_path, "rb") as f:
                    video_bytes = f.read()
                    st.video(video_bytes)
                    st.download_button("⬇️ Download Episode Reel (MP4)", data=video_bytes, file_name="Aarya_Episode_1_Auto.mp4", mime="video/mp4")
            except Exception as e:
                st.error(f"பிழை ஏற்பட்டது: {e}")
