"""Image Agent: generates a featured image for the article."""
import os
import io
import base64
from urllib.parse import quote
import httpx
from PIL import Image
from utils.ollama_llm import get_llm


IMAGE_PROMPT_SYSTEM = """You are an expert at writing image generation prompts.
Given a blog article title and content, write a concise, vivid image generation prompt (max 100 words).
The prompt should describe a clean, professional, modern tech illustration suitable for a blog header image.
Avoid text, logos, or people. Focus on abstract concepts, architecture diagrams, or clean workspace vibes.
Output ONLY the prompt text, nothing else."""


def generate_image_prompt(title: str, article: str) -> str:
    """Use LLM to generate an image prompt from the article."""
    llm = get_llm(temperature=0.8)
    prompt = f"""Title: {title}

Article excerpt:
{article[:800]}

Write a concise image generation prompt for a professional blog header image."""

    response = llm.invoke([
        ("system", IMAGE_PROMPT_SYSTEM),
        ("human", prompt)
    ])
    return response.content.strip()[:500]


def fetch_image(prompt: str, width: int = 1024, height: int = 576, seed: int = 42) -> bytes:
    """
    Fetch an image from Pollinations.ai (free, no API key).
    Returns raw JPEG bytes.
    """
    encoded_prompt = quote(prompt[:1000])
    url = (
        f"https://image.pollinations.ai/prompt/{encoded_prompt}"
        f"?width={width}&height={height}&seed={seed}&nologo=true&enhance=true"
    )

    print(f"   🎨 Generating image from Pollinations.ai...")
    response = httpx.get(url, timeout=120, follow_redirects=True)
    response.raise_for_status()
    return response.content


def compress_image(image_bytes: bytes, max_size_kb: int = 300) -> bytes:
    """
    Compress image to be under max_size_kb.
    Tries reducing quality and dimensions progressively.
    """
    img = Image.open(io.BytesIO(image_bytes))

    # Convert to RGB if necessary (handles PNG with alpha, etc.)
    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")

    # Start with original dimensions, quality 90
    quality = 90
    max_dimension = 1600

    while True:
        # Resize if too large
        if max(img.size) > max_dimension:
            ratio = max_dimension / max(img.size)
            new_size = (int(img.size[0] * ratio), int(img.size[1] * ratio))
            img = img.resize(new_size, Image.LANCZOS)

        buffer = io.BytesIO()
        img.save(buffer, format="JPEG", quality=quality, optimize=True)
        size_kb = len(buffer.getvalue()) / 1024

        if size_kb <= max_size_kb:
            print(f"   ✅ Image compressed to {size_kb:.1f}KB ({img.size[0]}x{img.size[1]})")
            return buffer.getvalue()

        # Reduce quality first, then dimensions
        if quality > 50:
            quality -= 10
        else:
            max_dimension = int(max_dimension * 0.8)

        # Safety break
        if max_dimension < 400:
            print(f"   ⚠️  Could not compress below {max_size_kb}KB, returning smallest possible")
            return buffer.getvalue()


def save_image(image_bytes: bytes, slug: str, output_dir: str = "public/images/posts") -> str:
    """Save image to local directory, creating folders if needed."""
    os.makedirs(output_dir, exist_ok=True)
    filepath = os.path.join(output_dir, f"{slug}.jpg")
    with open(filepath, "wb") as f:
        f.write(image_bytes)
    return filepath


def image_agent(state: dict) -> dict:
    """
    Generate a featured image for the article.
    Returns updated state with image paths.
    """
    print("\n" + "=" * 55)
    print("🎨 IMAGE AGENT")
    print("=" * 55)

    title = state["title"]
    article = state["article"]

    if not title:
        print("   ⚠️  No title found, skipping image generation")
        return {"image_local_path": None, "image_size_kb": None}

    # 1. Generate prompt
    print("   Generating image prompt...")
    image_prompt = generate_image_prompt(title, article)
    print(f"   Prompt: {image_prompt[:80]}...")

    # 2. Fetch image
    try:
        image_bytes = fetch_image(image_prompt)
        print(f"   Downloaded: {len(image_bytes) / 1024:.1f}KB")

        # 3. Compress to < 300KB
        compressed = compress_image(image_bytes, max_size_kb=300)

        # 4. Save locally
        from agents.publisher import _slugify
        slug = _slugify(title).replace(".md", "")
        local_path = save_image(compressed, slug)
        size_kb = len(compressed) / 1024

        print(f"   💾 Saved to: {local_path}")

        return {
            "image_prompt": image_prompt,
            "image_local_path": local_path,
            "image_size_kb": round(size_kb, 1)
        }

    except Exception as e:
        print(f"   ❌ Image generation failed: {e}")
        return {
            "image_prompt": image_prompt if 'image_prompt' in locals() else "",
            "image_local_path": None,
            "image_size_kb": None,
            "errors": [f"Image generation failed: {e}"]
        }
