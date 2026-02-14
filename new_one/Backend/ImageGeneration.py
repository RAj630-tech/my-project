import asyncio
from random import randint
from PIL import Image
import requests
from dotenv import get_key
import os
from time import sleep


# Function to open and display images based on a given prompt
def open_images(prompt):
    folder_path = r"Data"
    os.makedirs(folder_path, exist_ok=True)  # ✅ ensure folder exists
    prompt = prompt.replace(" ", "_")

    # Generate the filenames for the images
    Files = [f"{prompt}{i}.jpg" for i in range(1, 5)]

    for jpg_file in Files:
        image_path = os.path.join(folder_path, jpg_file)

        try:
            img = Image.open(image_path)
            print(f"Opening image: {image_path}")
            img.show()
            sleep(1)
        except IOError:
            print(f"Unable to open {image_path}")


# API details for the Hugging Face Stable Diffusion model
API_URL = "https://router.huggingface.co/hf-inference/models/stabilityai/stable-diffusion-xl-base-1.0"

headers = {
    "Authorization": f"Bearer {get_key('.env', 'HuggingFaceAPIKey')}"
}


# Async function to send a query to the Hugging Face API
async def query(payload, retries=5):
    for attempt in range(retries):
        try:
            response = await asyncio.to_thread(
                requests.post,
                API_URL,
                headers=headers,
                json=payload,
                timeout=120
            )

            # ✅ If success and response is image
            content_type = (response.headers.get("content-type") or "").lower()
            if response.status_code == 200 and "image" in content_type:
                return response.content

            # ✅ Print error reason (HF often returns JSON errors)
            try:
                err_text = response.text
            except Exception:
                err_text = str(response.content)

            print(f"[HF ERROR] status={response.status_code} type={content_type}")
            print(err_text[:300])

            # ✅ If model loading / rate limit -> wait and retry
            sleep(3 + attempt)

        except Exception as e:
            print(f"[REQUEST FAILED] {e}")
            sleep(3 + attempt)

    return None


# Async function to generate images based on the given prompt
async def generate_images(prompt: str):
    os.makedirs("Data", exist_ok=True)  # ✅ ensure folder exists
    tasks = []

    # Create 4 image generation tasks
    for _ in range(4):
        payload = {
            "inputs": f"{prompt}, quality=4K, sharpness=maximum, Ultra High details, high resolution, seed = {randint(0, 1000000)}"
        }
        task = asyncio.create_task(query(payload))
        tasks.append(task)

    # Wait for all tasks to complete
    image_bytes_list = await asyncio.gather(*tasks)

    # Save the generated images to files
    saved_any = False
    for i, image_bytes in enumerate(image_bytes_list):
        if image_bytes is None:
            print(f"Image {i + 1} failed, skipping...")
            continue

        with open(f"Data\\{prompt.replace(' ', '_')}{i + 1}.jpg", "wb") as f:
            f.write(image_bytes)
        saved_any = True
        print(f"Saved: Data\\{prompt.replace(' ', '_')}{i + 1}.jpg")

    return saved_any


# Wrapper function to generate and open images
def GenerateImages(prompt: str):
    ok = asyncio.run(generate_images(prompt))
    if ok:
        open_images(prompt)
    else:
        print("No images generated. Check API key / rate limit / model loading.")


# Main loop to monitor for image generation requests
while True:
    try:
        # Read the status and prompt from the data file
        with open(r"Frontend\Files\ImageGeneration.data", "r") as f:
            Data: str = f.read().strip()

        if not Data:
            sleep(1)
            continue

        Prompt, Status = Data.split(",", 1)
        Prompt = Prompt.strip()
        Status = Status.strip()

        # If the status indicates an image generation request
        if Status == "True":
            print("Generating Images...")
            GenerateImages(prompt=Prompt)

            # Reset the status in the file after generating images
            with open(r"Frontend\Files\ImageGeneration.data", "w") as f:
                f.write("False,False")

            break

        else:
            sleep(1)

    except Exception as e:
        # ✅ don't hide errors
        print("Loop error:", e)
        sleep(1)
