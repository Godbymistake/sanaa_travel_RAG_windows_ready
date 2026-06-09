from processing.data_loader import load_data
import os
import numpy as np

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

if load_dotenv:
    load_dotenv()

from generation.generator import (
    generate_answer,
    compare_items
)

from agents.agent_router import detect_task

from embedding.embedder import create_embeddings

from llm_client import Client

from retrieval.search_engine import (
    create_faiss_index,
    search,
    save_index,
    load_index
)

# =====================================
# Gemini Client
# =====================================

client = Client()

# =====================================
# تحميل البيانات
# =====================================

all_texts = load_data()

# =====================================
# تحميل أو إنشاء embeddings
# =====================================

if os.path.exists("vectors.npy") and os.path.exists("faiss.index"):

    print("جاري تحميل الـ embeddings المحفوظة...")

    all_embeddings = np.load("vectors.npy")

    main_index = load_index("faiss.index")

else:

    print("جاري إنشاء embeddings لأول مرة...")

    all_embeddings = create_embeddings(
        all_texts,
        task_type="RETRIEVAL_DOCUMENT"
    )

    np.save("vectors.npy", all_embeddings)

    main_index = create_faiss_index(
        all_embeddings
    )

    save_index(main_index)

    print("تم حفظ الـ embeddings بنجاح 🔥")

# =====================================
# سؤال المستخدم
# =====================================

query = input("اكتب سؤالك: ")

# =====================================
# AI Agent
# =====================================

task = detect_task(
    client,
    query
)

print("\nنوع المهمة:")

print(task)

# =====================================
# embedding للسؤال
# =====================================

query_embedding = create_embeddings(
    [query],
    task_type="RETRIEVAL_QUERY"
)

# =====================================
# البحث
# =====================================

distances, indices = search(
    main_index,
    query_embedding
)

# =====================================
# بناء السياق
# =====================================

context = ""

for i in indices[0]:

    context += all_texts[i]
    context += "\n\n"

# =====================================
# تنفيذ المهمة حسب قرار الـ Agent
# =====================================

if task == "compare":

    answer = compare_items(
        client,
        query,
        context
    )

else:

    answer = generate_answer(
        client,
        query,
        context
    )

# =====================================
# عرض الإجابة
# =====================================

print("\nالإجابة:\n")

print(answer)
