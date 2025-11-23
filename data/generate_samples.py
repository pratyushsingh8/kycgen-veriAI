# data/generate_samples.py
from PIL import Image, ImageDraw, ImageFont
import os, random
OUT_DIR = "data/sample_ids"
os.makedirs(OUT_DIR, exist_ok=True)
names = ["Asha Patel","Ravi Kumar","Neha Singh","Arjun Rao","Divya Iyer","Karan Shah","Priya N","Sana Khan","Vikram P","Anita Roy"]
try:
    font = ImageFont.truetype("DejaVuSans.ttf", 24)
except:
    from PIL import ImageFont
    font = ImageFont.load_default()
for i, name in enumerate(names):
    w,h = 600,350
    img = Image.new("RGB",(w,h),(255,255,240))
    d = ImageDraw.Draw(img)
    text = f"Name: {name}\nDOB: 199{random.randint(0,9)}-0{random.randint(1,9)}-{random.randint(10,28)}\nID: ID{100000+i}"
    d.text((20,30), text, fill=(10,10,10), font=font)
    id_fname = f"id_{i+1}.jpg"
    img.save(os.path.join(OUT_DIR, id_fname), quality=85)
    selfie = Image.new("RGB",(300,300),(int(random.random()*200),int(random.random()*200),int(random.random()*200)))
    d2 = ImageDraw.Draw(selfie)
    initials = "".join([p[0] for p in name.split()][:2]).upper()
    d2.text((110,120), initials, fill=(255,255,255), font=font)
    selfie_fname = f"selfie_{i+1}.jpg"
    selfie.save(os.path.join(OUT_DIR, selfie_fname), quality=85)
print("Generated samples in data/sample_ids/")
