import asyncio
from random import randint
from PIL import Image
import requests
from dotenv import get_key
import os
from time import sleep

# ---------------- CONFIG ----------------
DATA_DIR = "Data"
API_URL = "https://router.huggingface.co/hf-inference/models/stabilityai/stable-diffusion-xl-base-1.0"
HEADERS = {
    "Authorization": f"Bearer {get_key('.env', 'HuggingFaceAPIKey')}"
}

os.makedirs(DATA_DIR, exist_ok=True)

# ---------------- IMAGE OPEN ----------------
def open_images(prompt):
    prompt = prompt.replace(" ", "_")
    for i in range(1, 3):
        path = os.path.join(DATA_DIR, f"{prompt}{i}.jpg")
        img = Image.open(path)
        img.show()
        sleep(1)

# ---------------- API CALL ----------------
async def query(payload):
    response = await asyncio.to_thread(
        requests.post,
        API_URL,
        headers=HEADERS,
        json=payload
    )

    # 🚨 CRITICAL CHECK (THIS WAS YOUR MAIN BUG BEFORE)
    if not response.headers.get("content-type", "").startswith("image"):
        return None

    return response.content

# ---------------- IMAGE GENERATION ----------------
async def generate_images(prompt):
    tasks = []

    for _ in range(2):
        payload = {
            "inputs": f"{prompt}, ultra hd, 4k, high detail, sharpness maximum, seed={randint(0,999999)}"
        }
        tasks.append(asyncio.create_task(query(payload)))

    images = await asyncio.gather(*tasks)

    prompt_clean = prompt.replace(" ", "_")

    for i, img_bytes in enumerate(images):
        if img_bytes is None:
            return False

        path = os.path.join(DATA_DIR, f"{prompt_clean}{i+1}.jpg")
        with open(path, "wb") as f:
            f.write(img_bytes)

    return True

# ---------------- WRAPPER ----------------
def GenerateImages(prompt):
    asyncio.run(generate_images(prompt))
    open_images(prompt)

# ---------------- MAIN LOOP ----------------
while True:
    try:
        with open("Frontend/Files/ImageGeneration.data", "r") as f:
            data = f.read().strip()

        if not data:
            sleep(1)
            continue

        prompt, status = data.split(",")
        prompt = prompt.strip()
        status = status.strip()

        # 🔕 SILENT UNTIL TRUE
        if status != "True":
            sleep(1)
            continue

        # 🔥 NOW GENERATE
        GenerateImages(prompt)

        # RESET
        with open("Frontend/Files/ImageGeneration.data", "w") as f:
            f.write("False,False")

        break

    except:
        pass