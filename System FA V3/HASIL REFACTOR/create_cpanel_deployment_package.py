# create_cpanel_deployment_package.py
"""
Script Pembuat Paket Deployment cPanel Otomatis (Production & Staging)
Sistem Final Assembly & Traceability Nanggala P9
"""

import argparse
import os
import zipfile

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))

INCLUDE_DIRS = [
    "app",
    "bootstrap",
    "config",
    "database",
    "public",
    "resources",
    "routes",
    "vendor",
    "storage",
]

COMMON_FILES = [
    "artisan",
    "composer.json",
    "composer.lock",
    ".env.example",
    ".htaccess",
    "README.md",
    "package.json",
    "tailwind.config.js",
]

TARGET_FILES = {
    "production": [".env.cpanel-production", ".env.cpanel-staging"],
    "staging": [".env.cpanel-staging"],
    "vendor": [],
}

TARGET_COMMON_FILES = {
    "production": COMMON_FILES,
    "staging": COMMON_FILES,
    "vendor": ["composer.json", "composer.lock"],
}

TARGET_INCLUDE_DIRS = {
    "production": INCLUDE_DIRS,
    "staging": INCLUDE_DIRS,
    "vendor": ["vendor"],
}

TARGET_OUTPUT = {
    "production": os.path.join(ROOT_DIR, "SOURCE_CODE_SIAP_DEPLOY_CPANEL.zip"),
    "staging": os.path.join(ROOT_DIR, "SOURCE_CODE_SIAP_DEPLOY_STAGING.zip"),
    "vendor": os.path.join(ROOT_DIR, "UPDATE_VENDOR_LARAVEL13_CPANEL.zip"),
}

# Pola yang dikecualikan (exclude) dari semua target
EXCLUDE_EXTS = {".py", ".sql", ".pdf", ".xlsx", ".zip", ".bak", ".log"}
EXCLUDE_DIRS = {
    ".git",
    ".agents",
    "archive_monolith",
    "scratch",
    "__pycache__",
    "node_modules",
    ".gemini",
    "dist_cpanel",
}


def make_clean_zip(target: str = "production"):
    if target not in TARGET_OUTPUT:
        raise ValueError(f"Target tidak dikenal: {target}. Gunakan 'production' atau 'staging'.")

    zip_output = TARGET_OUTPUT[target]
    include_files = TARGET_COMMON_FILES[target] + TARGET_FILES[target]
    include_dirs = TARGET_INCLUDE_DIRS[target]

    print(f"[INFO] Memulai pembuatan paket deployment cPanel ({target.upper()}): {zip_output}")

    if os.path.exists(zip_output):
        os.remove(zip_output)

    total_files = 0
    total_size = 0

    with zipfile.ZipFile(zip_output, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zipf:
        # 1. Tambahkan file root
        for fname in include_files:
            fpath = os.path.join(ROOT_DIR, fname)
            if os.path.isfile(fpath):
                zipf.write(fpath, fname)
                total_files += 1
                total_size += os.path.getsize(fpath)
                print(f"  [+] File: {fname}")

        # 2. Tambahkan direktori aplikasi
        for dname in include_dirs:
            dpath = os.path.join(ROOT_DIR, dname)
            if not os.path.isdir(dpath):
                continue

            print(f"  [+] Direktori: {dname}/...")
            for root, dirs, files in os.walk(dpath):
                dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]

                rel_root = os.path.relpath(root, ROOT_DIR).replace("\\", "/")
                is_bootstrap_cache = rel_root == "bootstrap/cache"
                is_public_uploads = rel_root == "public/uploads" or rel_root.startswith("public/uploads/")
                is_storage_views = rel_root == "storage/framework/views"
                is_storage_sessions = rel_root == "storage/framework/sessions"
                is_storage_cache_data = rel_root == "storage/framework/cache/data" or rel_root.startswith("storage/framework/cache/data/")
                is_storage_logs = rel_root == "storage/logs"
                is_storage_app = rel_root == "storage/app"

                # Pada target staging, abaikan isi data produksi di public/uploads/
                if target == "staging" and is_public_uploads:
                    continue

                if len(files) == 0:
                    zipf.writestr(rel_root + "/", "")

                for file in files:
                    ext = os.path.splitext(file)[1].lower()
                    rel_file = f"{rel_root}/{file}"

                    # Kecualikan file cache PHP di bootstrap/cache/*.php
                    if is_bootstrap_cache and ext == ".php":
                        continue

                    # Kecualikan file runtime/log di storage
                    if is_storage_logs and ext == ".log":
                        continue
                    if is_storage_views and ext == ".php":
                        continue
                    if is_storage_sessions and file != ".gitignore":
                        continue
                    if is_storage_cache_data and file != ".gitignore":
                        continue
                    if is_storage_app and file == "active_database.json":
                        continue

                    # Kecualikan ekstensi besar / non-aplikasi di luar vendor/
                    if not rel_root.startswith("vendor") and (
                        ext in EXCLUDE_EXTS or file.lower().endswith(".sql.zip")
                    ):
                        continue

                    full_path = os.path.join(root, file)
                    zipf.write(full_path, rel_file)
                    total_files += 1
                    total_size += os.path.getsize(full_path)

        # Pastikan struktur folder runtime kosong tetap tersedia
        required_dirs = []
        if target in ("production", "staging"):
            required_dirs = [
                "bootstrap/cache/",
                "storage/app/public/",
                "storage/framework/cache/data/",
                "storage/framework/sessions/",
                "storage/framework/views/",
                "storage/logs/",
            ]
        if target == "staging":
            required_dirs.append("public/uploads/")

        existing_names = set(zipf.namelist())
        for sdir in required_dirs:
            marker = sdir + ".gitkeep"
            if marker not in existing_names:
                zipf.writestr(marker, "")

    zip_size_mb = os.path.getsize(zip_output) / (1024 * 1024)
    print(f"\n[SUCCESS] Pembuatan paket {target.upper()} selesai!")
    print(f"Total File Dimasukkan : {total_files} berkas")
    print(f"Ukuran Asli           : {total_size / (1024 * 1024):.2f} MB")
    print(f"Ukuran File ZIP Akhir : {zip_size_mb:.2f} MB")
    print(f"Lokasi File ZIP       : {zip_output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Buat paket ZIP deployment cPanel (Production / Staging).")
    parser.add_argument(
        "--target",
        choices=["production", "staging", "vendor", "both"],
        default="production",
        help="Target paket deployment: production, staging, vendor, atau both",
    )
    args = parser.parse_args()

    if args.target == "both":
        make_clean_zip("staging")
        make_clean_zip("production")
    else:
        make_clean_zip(args.target)
