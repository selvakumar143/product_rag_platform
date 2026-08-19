from .factory import get_llm_provider


def generate_summary(product, search_context=""):
    prompt = f"""
Generate a concise, factual e-commerce product summary.

Use ONLY the supplied information.
Never invent price, size, color, availability,
shipping, returns or product features.

Product:
{product.title}

Brand:
{product.vendor}

Product Type:
{product.product_type}

Description:
{product.clean_text}

Tags:
{product.tags_json}

Additional retrieved context:
{search_context}

Return:

Summary:
2-3 sentences.

Key Benefits:
- benefit 1
- benefit 2
- benefit 3

Best For:
- use case 1
- use case 2
""".strip()

    provider = get_llm_provider()

    return provider.generate(
        prompt,
        system_prompt=(
            "You are a grounded e-commerce product assistant."
        ),
    )


# Keep the original name too, just in case other files use it
generate_local_summary = generate_summary
