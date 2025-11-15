import os
import asyncio
from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import inspect # Kita akan gunakan inspector

# Fungsi utama untuk menjalankan tes
async def check_db_structure():
    # 1. Muat file .env
    load_dotenv()
    
    # 2. Ambil URL database dari environment
    DATABASE_URL = os.environ.get("DB_URL")
    
    if not DATABASE_URL:
        print("Error: DB tidak ditemukan di file .env")
        return

    print(f"Mencoba menghubungkan ke Neon (PostgreSQL)...")
    
    try:
        # 3. Buat engine database
        engine = create_async_engine(DATABASE_URL)

        # 4. Coba lakukan koneksi dan gunakan Inspector
        async with engine.connect() as conn:
            
            print("\n✅Koneksi Berhasil!")
            print("Membaca struktur database Anda...")

            # 5. Buat inspector dari koneksi
            # Inspector adalah alat SQLAlchemy untuk 'melihat'
            # apa yang ada di dalam database.
            def get_schema(sync_conn):
                return inspect(sync_conn)

            # Inspector perlu dijalankan dalam mode sync,
            # jadi kita gunakan conn.run_sync
            inspector = await conn.run_sync(get_schema)
            
            # Ambil semua nama tabel
            tables = await conn.run_sync(lambda sync_conn: inspector.get_table_names())
            print(f"\n--- Daftar Tabel Ditemukan ---")
            print(tables)

            # 6. Ambil dan tampilkan struktur tabel 'documents'
            if "documents" in tables:
                print(f"\n--- Struktur Tabel 'documents' ---")
                columns = await conn.run_sync(lambda sync_conn: inspector.get_columns("documents"))
                
                for col in columns:
                    print(f"  > Nama: {col['name']}")
                    print(f"    Tipe: {col['type']}")
                    print(f"    Boleh Null?: {col['nullable']}")
                    print(f"    Default: {col['default']}")
                    print("-" * 20)
                
                print("\nTes struktur database berhasil!")
            else:
                print("\nPeringatan: Tabel 'documents' tidak ditemukan.")

    except Exception as e:
        print("\nGAGAL!")
        print("Koneksi atau inspeksi database gagal. Cek error di bawah ini:")
        print(e)
    finally:
        # Selalu tutup engine setelah selesai
        if 'engine' in locals():
            await engine.dispose()

# Cara menjalankan fungsi async
if __name__ == "__main__":
    asyncio.run(check_db_structure())