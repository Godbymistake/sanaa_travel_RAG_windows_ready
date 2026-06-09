import pandas as pd


# =========================
# تنظيف البيانات
# =========================

def clean_dataframe(df):

    # تعبئة القيم الفارغة
    df = df.fillna("")

    # حذف الصفوف المكررة
    df = df.drop_duplicates()

    # تنظيف أسماء الأعمدة
    df.columns = df.columns.str.strip()

    # تنظيف النصوص داخل الخلايا
    df = df.map(lambda x: x.strip() if isinstance(x, str) else x)

    return df


# =========================
# تحويل النصوص إلى Chunks
# =========================

def chunk_text(text, chunk_size=300):

    chunks = []

    for i in range(0, len(text), chunk_size):

        chunk = text[i:i + chunk_size]

        chunks.append(chunk)

    return chunks


# =========================
# تحويل الصفوف إلى Documents
# =========================

def create_documents(df, category_name):

    documents = []

    for _, row in df.iterrows():

        text = f"""
الفئة: {category_name}

الاسم: {row.get('Name', '')}

الوصف: {row.get('Description', '')}

الموقع: {row.get('Location', '')}

السعر: {row.get('Price', '')}

التقييم: {row.get('Rating', '')}
"""

        documents.append(text.strip())

    return documents


# =========================
# تحميل البيانات
# =========================

def load_data():

    file_path = "sanaa_tourism_dataset_template (2).xlsx"

    # قراءة الشيتات
    tourist_places = pd.read_excel(
        file_path,
        sheet_name="Tourist_Places"
    )

    hotels = pd.read_excel(
        file_path,
        sheet_name="Hotels"
    )

    restaurants = pd.read_excel(
        file_path,
        sheet_name="Restaurants"
    )

    # تنظيف البيانات
    tourist_places = clean_dataframe(tourist_places)
    hotels = clean_dataframe(hotels)
    restaurants = clean_dataframe(restaurants)

    # تحويل البيانات إلى Documents
    tourist_docs = create_documents(
        tourist_places,
        "مكان سياحي"
    )

    hotel_docs = create_documents(
        hotels,
        "فندق"
    )

    restaurant_docs = create_documents(
        restaurants,
        "مطعم"
    )

    # دمج الوثائق
    all_documents = (
        tourist_docs +
        hotel_docs +
        restaurant_docs
    )

    # Chunking
    chunked_documents = []

    for doc in all_documents:

        chunks = chunk_text(doc)

        chunked_documents.extend(chunks)

    print("Total Chunks:", len(chunked_documents))

    return chunked_documents