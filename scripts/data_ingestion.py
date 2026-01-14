import os
import time
import asyncio
import pymysql
import pandas as pd
from dotenv import load_dotenv

# --- NOTEBOOK FIX ---
try:
    import nest_asyncio
    nest_asyncio.apply()
except:
    pass

# ================= LOAD ENV VARIABLES =================
load_dotenv()

DATA_DIR = os.getenv("DATA_DIR")
HOST = os.getenv("DB_HOST")
USER = os.getenv("DB_USER")
PASSWORD = os.getenv("DB_PASSWORD")
DATABASE = os.getenv("DB_NAME")

CONCURRENCY_LIMIT = 1
ingestion_results = []

# ================= WORKER =================
async def ingest_heavy_file(file_name, semaphore):
    async with semaphore:
        start_time = time.time()
        file_path = os.path.abspath(os.path.join(DATA_DIR, file_name))
        table_name = file_name.lower().replace(".csv", "").replace(" ", "_").replace("-", "_")

        # Detect delimiter and line ending
        with open(file_path, 'rb') as f:
            chunk = f.read(4096)
            delim = ";" if b";" in chunk else ","
            line_term = "\\r\\n" if b"\r\n" in chunk else "\\n"

        conn = pymysql.connect(
            host=HOST,
            user=USER,
            password=PASSWORD,
            database=DATABASE,
            local_infile=True,
            autocommit=True
        )

        try:
            with conn.cursor() as cur:
                print(f"⏳ Processing: {file_name}...")

                df_sample = pd.read_csv(file_path, nrows=10, sep=delim, encoding="utf-8-sig")
                cols = [f"`{col}` TEXT" for col in df_sample.columns]

                cur.execute(f"DROP TABLE IF EXISTS `{table_name}`")
                cur.execute(f"CREATE TABLE `{table_name}` ({', '.join(cols)})")
                cur.execute("SET SESSION sql_mode = '';")

                clean_path = file_path.replace("\\", "/")
                load_query = f"""
                    LOAD DATA LOCAL INFILE '{clean_path}'
                    IGNORE INTO TABLE `{table_name}`
                    FIELDS TERMINATED BY '{delim}'
                    OPTIONALLY ENCLOSED BY '"'
                    ESCAPED BY '\\\\'
                    LINES TERMINATED BY '{line_term}'
                    IGNORE 1 LINES;
                """

                cur.execute(load_query)
                rows = cur.rowcount
                elapsed = time.time() - start_time

                ingestion_results.append({
                    "table": table_name,
                    "rows": rows,
                    "time": round(elapsed, 2)
                })

                print(f"✅ {table_name}: {rows:,} rows loaded in {elapsed:.2f}s")

        except Exception as e:
            print(f"❌ Error with {table_name}: {e}")
        finally:
            conn.close()

# ================= MAIN =================
async def main():
    if not DATA_DIR or not os.path.exists(DATA_DIR):
        print("❌ DATA_DIR not configured correctly")
        return

    csv_files = [f for f in os.listdir(DATA_DIR) if f.lower().endswith(".csv")]
    print(f"🚀 Starting Total Ingestion into DB: {DATABASE}...")

    semaphore = asyncio.Semaphore(CONCURRENCY_LIMIT)
    tasks = [ingest_heavy_file(f, semaphore) for f in csv_files]
    await asyncio.gather(*tasks)

    print("\n" + "=" * 50)
    print("📊 FINAL INGESTION REPORT")
    print("=" * 50)

    total_rows = sum(res["rows"] for res in ingestion_results)
    for res in ingestion_results:
        print(f"Table: {res['table']:<20} | Rows: {res['rows']:>12,} | Time: {res['time']:>8}s")

    print("=" * 50)
    print(f"🌟 TOTAL ROWS LOADED  : {total_rows:,}")
    print(f"⏱️ TOTAL PIPELINE TIME: {(time.time() - start_total)/60:.2f} minutes")
    print("=" * 50)

if __name__ == "__main__":
    start_total = time.time()
    asyncio.run(main())
