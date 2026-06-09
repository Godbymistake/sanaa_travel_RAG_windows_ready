import os
import time
from google import genai
from google.genai import types
import numpy as np

client = genai.Client(
    api_key=os.environ.get(
        "GEMINI_API_KEY",
        "AIzaSyAHa2ts7dAWbDJ1WXSzj-LrmR6f1BFvhoc"
    )
)


EMBEDDING_MODEL = "gemini-embedding-001"

# =====================================
# إنشاء Embeddings
# =====================================

def create_embeddings(texts, task_type="RETRIEVAL_DOCUMENT"):

    all_embeddings = []

    batch_size = 5

    for i in range(0, len(texts), batch_size):

        batch = texts[i:i + batch_size]
        retries = 0
        max_retries = 3

        while retries < max_retries:

            try:

                response = client.models.embed_content(
                    model=EMBEDDING_MODEL,
                    contents=batch,
                    config=types.EmbedContentConfig(
                        task_type=task_type
                    )
                )

                batch_embeddings = [
                    embedding.values
                    for embedding in response.embeddings
                ]

                all_embeddings.extend(batch_embeddings)

                print(f"تم إنهاء Batch رقم {i // batch_size + 1}")

                # انتظار بسيط لتجنب Rate Limit
                time.sleep(15)
                break

            except Exception as e:

                retries += 1
                print(f"Embedding error attempt {retries}/{max_retries}", flush=True)
                print(str(e), flush=True)

                if retries >= max_retries:
                    raise RuntimeError(f"Embedding failed after {max_retries} attempts: {e}")

                time.sleep(10)

    embeddings = np.array(
        all_embeddings,
        dtype=np.float32
    )

    # =====================================
    # Normalization
    # =====================================

    norms = np.linalg.norm(
        embeddings,
        axis=1,
        keepdims=True
    )

    embeddings = embeddings / norms

    return embeddings