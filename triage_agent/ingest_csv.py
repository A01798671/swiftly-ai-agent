"""
ingest_csv.py
Run once to populate the Oracle 23ai knowledge base from Bitext dataset.
Usage:
    python ingest_csv.py --csv Bitext_Sample_Customer_Support_Training_Dataset_27K_responses-v11.CSV
"""

import os
import csv
import array
import argparse

import oci
import oracledb
from dotenv import load_dotenv

load_dotenv(override=True)

MAX_CHARS = 1500

OCI_COMPARTMENT = os.getenv("OCI_COMPARTMENT_ID")
OCI_ENDPOINT    = os.getenv("OCI_ENDPOINT")
OCI_PROFILE     = os.getenv("OCI_CONFIG_PROFILE", "DEFAULT")
EMBED_MODEL     = os.getenv("OCI_EMBED_MODEL_ID", "cohere.embed-english-v3.0")


def get_genai_client():
    try:
        signer = oci.auth.signers.InstancePrincipalsSecurityTokenSigner()
        return oci.generative_ai_inference.GenerativeAiInferenceClient(
            config={}, signer=signer, service_endpoint=OCI_ENDPOINT)
    except Exception:
        config = oci.config.from_file(profile_name=OCI_PROFILE)
        return oci.generative_ai_inference.GenerativeAiInferenceClient(
            config=config, service_endpoint=OCI_ENDPOINT)


def embed_batch(client, texts: list[str]) -> list[list[float]]:
    details = oci.generative_ai_inference.models.EmbedTextDetails(
        inputs=texts,
        serving_mode=oci.generative_ai_inference.models.OnDemandServingMode(
            model_id=EMBED_MODEL),
        compartment_id=OCI_COMPARTMENT,
        input_type="SEARCH_DOCUMENT",
    )
    return client.embed_text(details).data.embeddings


def get_db_pool():
    return oracledb.create_pool(
        user            = os.environ["DB_USER"],
        password        = os.environ["DB_PASSWORD"],
        dsn             = os.environ["DB_DSN"],
        config_dir      = os.environ["TNS_ADMIN"],
        wallet_location = os.environ["TNS_ADMIN"],
        wallet_password = os.environ.get("DB_WALLET_PASSWORD") or os.environ["DB_PASSWORD"],
        min=1, max=4, increment=1,
    )


def ingest(csv_path: str):
    print(f"Reading {csv_path}...")
    rows = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader):
            content  = row.get("response", "").strip()[:MAX_CHARS]
            if not content:
                continue

            title    = str(row.get("instruction", f"article_{i}")).strip()[:400]
            category = str(row.get("category", "general")).strip().lower()
            intent   = str(row.get("intent", "")).strip()

            # Build enriched text to embed
            enriched = (
                f"Question: {title}\n"
                f"Category: {category} | Intent: {intent}\n"
                f"Answer: {content}"
            )[:MAX_CHARS]

            rows.append({
                "id":       f"bitext_{i}",
                "title":    title,
                "content":  enriched,
                "category": category,
            })

    print(f"  {len(rows)} rows to embed")

    client = get_genai_client()
    pool   = get_db_pool()

    # Embed in batches of 96 (Cohere API limit)
    BATCH = 96
    all_embeddings = []
    for start in range(0, len(rows), BATCH):
        batch = rows[start:start + BATCH]
        texts = [r["content"] for r in batch]
        vecs  = embed_batch(client, texts)
        all_embeddings.extend(vecs)
        print(f"  embedded {min(start + BATCH, len(rows))}/{len(rows)}")

    print("Inserting into database...")
    db_rows = [
        (r["id"], r["title"], r["content"], r["category"],
         array.array("f", vec))
        for r, vec in zip(rows, all_embeddings)
    ]
    print(f"Prepared {len(db_rows)} rows for database insertion.")

    with pool.acquire() as conn:
        cur = conn.cursor()
        print("Clearing old data...")
        cur.execute("DELETE FROM support_kb")
        conn.commit()

        print("Inserting new data...")
        CHUNK = 200
        for start in range(0, len(db_rows), CHUNK):
            chunk = db_rows[start:start + CHUNK]
            cur.executemany(
                """INSERT INTO support_kb (id, title, content, category, embedding)
                   VALUES (:1, :2, :3, :4, :5)""",
                chunk,
            )
            conn.commit()
            print(f"  inserted {min(start + CHUNK, len(db_rows))}/{len(db_rows)}")

    print(f"Done. {len(db_rows)} rows inserted into support_kb.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", required=True, help="Path to CSV file")
    args = parser.parse_args()
    ingest(args.csv)