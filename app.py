from flask import Flask, render_template, request, jsonify
from huggingface_hub import InferenceClient
from dotenv import load_dotenv
import os
import base64
import time
from io import BytesIO

load_dotenv()

app = Flask(__name__)

client = InferenceClient(
    provider="auto",
    api_key=os.getenv("HF_TOKEN")
)

MAX_RETRIES = 3
RETRY_DELAY_SECONDS = 2  # doubles each retry: 2s, 4s, 8s


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/generate", methods=["POST"])
def generate_image():

    data = request.get_json()
    prompt = data.get("prompt")

    if not prompt:
        return jsonify({
            "success": False,
            "error": "Prompt is required"
        }), 400

    last_error = None

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            image = client.text_to_image(
                prompt=prompt,
                model="black-forest-labs/FLUX.1-schnell"
            )

            image_buffer = BytesIO()
            image.save(image_buffer, format="PNG")

            image_base64 = base64.b64encode(
                image_buffer.getvalue()
            ).decode("utf-8")

            return jsonify({
                "success": True,
                "image": image_base64
            })

        except Exception as e:
            last_error = e
            error_text = str(e)
           
            # Only retry on temporary/server-side errors (503, overloaded, etc.)
            is_temporary = "503" in error_text or "unavailable" in error_text.lower()

            if is_temporary and attempt < MAX_RETRIES:
                time.sleep(RETRY_DELAY_SECONDS * attempt)
                continue

            break

    # All retries exhausted — return a clean, user-friendly message
    error_message = str(last_error)

    if "503" in error_message or "unavailable" in error_message.lower():
        friendly_error = "The image service is temporarily busy. Please try again in a few seconds."
    else:
        friendly_error = "Something went wrong while generating the image. Please try again."

    return jsonify({
        "success": False,
        "error": friendly_error
    }), 503

if __name__ == "__main__":
    app.run(debug=True)