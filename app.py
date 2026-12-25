import streamlit as st
from gtts import gTTS
from PIL import Image, ImageDraw, ImageFont
if not hasattr(Image, 'ANTIALIAS'):
    Image.ANTIALIAS = Image.Resampling.LANCZOS
from moviepy.editor import ImageClip, AudioFileClip, concatenate_videoclips
import requests
import tempfile
import os

st.set_page_config(page_title="Aarya ReelMaker Pro", page_icon="🎬", layout="centered")

st.title("🎬 Aarya ReelMaker Pro (Zero-Edit Reels Studio)")
st.markdown("CapCut தேவையில்லை! படங்களையும் தமிழ் கதையையும் போடுங்கள் — **மஞ்சள் தமிழ் எழுத்துக்கள் (Subtitles)** மற்றும் தமிழ் குரலுடன் நேரடியாக Instagram Reel உருவாக்கித் தரும்!")

uploaded_images = st.file_uploader("📸 4 காட்சிப் படங்களை வரிசையாகத் தேர்ந்தெடுக்கவும்:", type=["png", "jpg", "jpeg"], accept_multiple_files=True)

default_script = """மூன்று வருடங்களுக்கு முன்பு நான் ஒரு இளவரசி போல வாழ்ந்தேன்.
அப்பா, அம்மா, இரண்டு தம்பிகள் என எங்களது அழகான உலகம்.
ஆனால் எதிர்பாராத ஒரு தொழில் நஷ்டம், ஒரே இரவில் எங்க மொத்த வாழ்க்கையையுமே புரட்டிப் போட்டது.
பிரிந்த எங்க குடும்பத்தை நான் மறுபடியும் ஒண்ணா சேர்ப்பேனா? Episode 4-ல பாருங்க!"""

tamil_story = st.text_area("📝 தமிழ் கதையை வரி வரியாக இங்கே ஒட்டவும்:", value=default_script, height=160)

def get_tamil_font(temp_dir):
    font_path = os.path.join(temp_dir, "NotoSansTamil-Bold.ttf")
    if not os.path.exists(font_path):
        url = "https://github.com"
        r = requests.get(url, timeout=20)
        with open(font_path, "wb") as f:
            f.write(r.content)
    return ImageFont.truetype(font_path, 42)

def draw_subtitle_on_image(img, text, font):
    draw = ImageDraw.Draw(img)
    words = text.split()
    lines, current = [], []
    for w in words:
        if len(" ".join(current + [w])) <= 22:
            current.append(w)
        else:
            lines.append(" ".join(current))
            current = [w]
    if current:
        lines.append(" ".join(current))
    
    y_text = 750
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        text_w = bbox[2] - bbox[0]
        x_text = (720 - text_w) // 2
        draw.text((x_text + 3, y_text + 3), line, font=font, fill=(0, 0, 0))
        draw.text((x_text, y_text), line, font=font, fill=(255, 220, 0))
        y_text += 55
    return img

if st.button("🎬 Generate Ready-to-Post Reel (MP4)"):
    lines = [l.strip() for l in tamil_story.strip().split("\n") if l.strip()]
    if not uploaded_images or not lines:
        st.warning("தயவுசெய்து படங்களையும் தமிழ் கதையையும் உள்ளிடவும்!")
    else:
        with st.spinner("மஞ்சள் தமிழ் எழுத்துக்கள் & குரலுடன் வீடியோ உருவாகிறது... 25 வினாடிகள் காத்திருக்கவும்..."):
            try:
                temp_dir = tempfile.mkdtemp()
                font = get_tamil_font(temp_dir)
                clips = []

                for idx, line in enumerate(lines):
                    audio_path = os.path.join(temp_dir, f"voice_{idx}.mp3")
                    tts = gTTS(text=line, lang='ta', slow=False)
                    tts.save(audio_path)
                    a_clip = AudioFileClip(audio_path)

                    img_file = uploaded_images[idx % len(uploaded_images)]
                    pil_img = Image.open(img_file).convert("RGB").resize((720, 1280))
                    pil_img = draw_subtitle_on_image(pil_img, line, font)

                    frame_path = os.path.join(temp_dir, f"frame_{idx}.png")
                    pil_img.save(frame_path)

                    v_clip = (ImageClip(frame_path)
                              .set_duration(a_clip.duration)
                              .set_audio(a_clip)
                              .resize(lambda t: 1 + 0.04 * (t / a_clip.duration)))
                    clips.append(v_clip)

                final_video = concatenate_videoclips(clips, method="compose")
                output_path = os.path.join(temp_dir, "Aarya_Ready_Reel.mp4")
                final_video.write_videofile(output_path, fps=24, codec="libx264", audio_codec="aac", verbose=False, logger=None)

                st.success("🎉 CapCut இல்லாமலேயே உங்கள் இன்ஸ்டாகிராம் ரீல்ஸ் தயாராகிவிட்டது!")
                with open(output_path, "rb") as f:
                    video_bytes = f.read()
                    st.video(video_bytes)
                    st.download_button("⬇️ Download Ready Reel (MP4)", data=video_bytes, file_name="Aarya_Episode_Reel.mp4", mime="video/mp4")
            except Exception as e:
                st.error(f"பிழை ஏற்பட்டது: {e}")
