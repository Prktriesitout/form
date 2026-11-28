from dotenv import load_dotenv 
from openai import OpenAI 
import os 
import random 


load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

FALLBACK_JOKES = [
    "Why did the {designation} bring a ladder to work? To reach new career heights!",
    "What's a {designation}'s favorite exercise? Running with deadlines!",
    "Why was the {designation} always calm? They knew how to handle the pressure!",
    "Why did the {designation} get promoted? They were outstanding in their field!",
    "What's the {designation}'s superpower? Making Monday look productive!"
]

def generate_fallback_joke(designation: str):
    joke = random.choice(FALLBACK_JOKES)
    return joke.format(designation=designation)

def generate_joke(designation: str):
    try:
        if not OPENAI_API_KEY:
            raise ValueError("OpenAI API key is missing")

        client = OpenAI(
            api_key=OPENAI_API_KEY,
            timeout=15.0,
            max_retries=0,
        )

        response = client.responses.create(
            model=OPENAI_MODEL,
            instructions=(
                "You are a friendly comedy assistant. "
                "Generate one short, clean, funny joke related "
                "to the user's professional designation. "
                "Keep it under 35 words."
            ),
            input=f"Generate a joke for this designation: {designation}"
        )

        joke = response.output_text.strip()

        if not joke:
            raise ValueError("Empty AI response")

        return {
            "joke": joke,
            "source": "openai"
        }

    except Exception as error:
        print(f"OpenAI failed: {error}")

        return {
            "joke": generate_fallback_joke(designation),
            "source": "fallback"
        }