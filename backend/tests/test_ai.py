
from app.ai_service import generate_fallback_joke

for i in range(5):
    joke = generate_fallback_joke("Python Developer")
    print(f"Joke {i + 1}: {joke}")
