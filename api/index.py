import math
import os
import pickle
import sys
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, request, send_from_directory

BASE_DIR = Path(__file__).resolve().parent.parent
PUBLIC_DIR = BASE_DIR / "public"
MODEL_DIR = BASE_DIR / "klasifikasi-kelulusan-mahasiswa"
MODEL_PATH = MODEL_DIR / "model_klasifikasi_kelulusan.pkl"

# Muat file .env saat dijalankan lokal (di Vercel environment variable diatur dari dashboard)
load_dotenv(BASE_DIR / ".env")

# Pastikan folder algoritma asli di klasifikasi-kelulusan-mahasiswa dapat diimpor
if str(MODEL_DIR) not in sys.path:
    sys.path.insert(0, str(MODEL_DIR))

app = Flask(__name__, static_folder=str(PUBLIC_DIR), static_url_path="")

FITUR_CONFIG = [
    {
        "nama": "jam_belajar_per_hari",
        "label": "Jam belajar per hari",
        "min": 0,
        "max": 24,
        "integer": False,
        "satuan": "jam",
    },
    {
        "nama": "kehadiran_persen",
        "label": "Kehadiran",
        "min": 0,
        "max": 100,
        "integer": False,
        "satuan": "%",
    },
    {
        "nama": "nilai_tugas",
        "label": "Nilai tugas",
        "min": 0,
        "max": 100,
        "integer": False,
        "satuan": "",
    },
    {
        "nama": "nilai_kuis",
        "label": "Nilai kuis",
        "min": 0,
        "max": 100,
        "integer": False,
        "satuan": "",
    },
    {
        "nama": "nilai_uts",
        "label": "Nilai UTS",
        "min": 0,
        "max": 100,
        "integer": False,
        "satuan": "",
    },
    {
        "nama": "nilai_uas",
        "label": "Nilai UAS",
        "min": 0,
        "max": 100,
        "integer": False,
        "satuan": "",
    },
    {
        "nama": "aktivitas_organisasi",
        "label": "Aktivitas organisasi",
        "min": 0,
        "max": 5,
        "integer": True,
        "satuan": "",
    },
    {
        "nama": "waktu_tidur_jam",
        "label": "Waktu tidur per hari",
        "min": 0,
        "max": 24,
        "integer": False,
        "satuan": "jam",
    },
]

# Muat model sekali saat aplikasi dimulai (tanpa melatih ulang)
with open(MODEL_PATH, "rb") as file_model:
    paket = pickle.load(file_model)

model = paket["model"]
META_MODEL = {
    "algoritma": paket.get("algoritma", "Gaussian Naive Bayes"),
    "parameter": paket.get("parameter", ""),
    "akurasi_persen": paket.get("akurasi_persen"),
    "f1_macro": paket.get("f1_macro"),
}

_supabase_client = None
_supabase_creds = None


def get_supabase_credentials():
    url = (os.getenv("SUPABASE_URL") or "").strip()
    key = (
        os.getenv("SUPABASE_SECRET_KEY")
        or os.getenv("SUPABASE_SERVICE_ROLE_KEY")
        or ""
    ).strip()
    return url, key


def get_supabase_client():
    """Buat atau gunakan ulang client Supabase khusus backend (secret key)."""
    global _supabase_client, _supabase_creds
    url, key = get_supabase_credentials()
    if not url or not key:
        return None

    creds = (url, key)
    if _supabase_client is None or _supabase_creds != creds:
        from supabase import create_client

        _supabase_client = create_client(url, key)
        _supabase_creds = creds
    return _supabase_client


def validasi_input(payload):
    """Validasi 8 input sesuai urutan wajib dan rentang yang ditentukan."""
    if not isinstance(payload, dict):
        return None, None, {"_form": "Format data harus berupa objek JSON."}

    nilai_dict = {}
    nilai_urut = []
    errors = {}

    for spec in FITUR_CONFIG:
        nama = spec["nama"]
        label = spec["label"]
        batas_bawah = spec["min"]
        batas_atas = spec["max"]
        harus_bulat = spec["integer"]

        if nama not in payload:
            errors[nama] = f"{label} wajib diisi."
            continue

        raw = payload[nama]
        if raw is None or isinstance(raw, bool):
            errors[nama] = f"{label} harus berupa angka yang valid."
            continue

        if isinstance(raw, str):
            raw_bersih = raw.strip()
            if raw_bersih == "":
                errors[nama] = f"{label} wajib diisi."
                continue
            try:
                angka = float(raw_bersih)
            except ValueError:
                errors[nama] = f"{label} harus berupa angka yang valid."
                continue
        elif isinstance(raw, (int, float)):
            angka = float(raw)
        else:
            errors[nama] = f"{label} harus berupa angka yang valid."
            continue

        if not math.isfinite(angka):
            errors[nama] = f"{label} harus berupa angka yang valid."
            continue

        if harus_bulat:
            if not angka.is_integer():
                errors[nama] = f"{label} harus berupa bilangan bulat antara {batas_bawah} sampai {batas_atas}."
                continue
            angka_final = int(angka)
        else:
            angka_final = angka

        if angka_final < batas_bawah or angka_final > batas_atas:
            if harus_bulat:
                errors[nama] = f"{label} harus berupa bilangan bulat antara {batas_bawah} sampai {batas_atas}."
            else:
                errors[nama] = f"{label} harus antara {batas_bawah} sampai {batas_atas}."
            continue

        nilai_dict[nama] = angka_final
        nilai_urut.append(angka_final)

    if errors:
        return None, None, errors

    return nilai_dict, nilai_urut, {}


@app.route("/", methods=["GET"])
def serve_index():
    return send_from_directory(PUBLIC_DIR, "index.html")


@app.route("/api/health", methods=["GET"])
def health():
    url, key = get_supabase_credentials()
    return jsonify(
        {
            "status": "ok",
            "model_loaded": model is not None,
            "algoritma": META_MODEL["algoritma"],
            "supabase_configured": bool(url and key),
        }
    )


@app.route("/api/predict", methods=["POST"])
def predict():
    payload = request.get_json(silent=True)
    nilai_dict, nilai_urut, errors = validasi_input(payload)

    if errors:
        pesan_utama = next(iter(errors.values()))
        return (
            jsonify(
                {
                    "ok": False,
                    "error": pesan_utama,
                    "errors": errors,
                }
            ),
            400,
        )

    hasil = str(model.predict_one(nilai_urut))
    peluang_kelas = model.peluang(nilai_urut)
    peluang_lulus = float(peluang_kelas.get("Lulus", 0.0))
    peluang_tidak_lulus = float(peluang_kelas.get("Tidak Lulus", 0.0))

    disimpan = False
    peringatan = None
    data_tersimpan = None

    row_baru = {
        **nilai_dict,
        "hasil": hasil,
        "peluang_lulus": round(peluang_lulus, 2),
    }

    try:
        client = get_supabase_client()
        if client is None:
            peringatan = (
                "Hasil prediksi berhasil dihitung, tetapi riwayat belum disimpan "
                "karena konfigurasi Supabase di server belum lengkap."
            )
        else:
            response = client.table("riwayat_prediksi").insert(row_baru).execute()
            disimpan = True
            if response.data:
                data_tersimpan = response.data[0]
    except Exception:
        app.logger.exception("Gagal menyimpan riwayat prediksi ke Supabase")
        peringatan = (
            "Hasil prediksi berhasil dihitung, tetapi riwayat gagal disimpan "
            "ke database Supabase."
        )

    return jsonify(
        {
            "ok": True,
            "hasil": hasil,
            "peluang_lulus": round(peluang_lulus, 2),
            "peluang_tidak_lulus": round(peluang_tidak_lulus, 2),
            "peluang": {
                "Lulus": round(peluang_lulus, 2),
                "Tidak Lulus": round(peluang_tidak_lulus, 2),
            },
            "input": nilai_dict,
            "disimpan": disimpan,
            "peringatan": peringatan,
            "data_tersimpan": data_tersimpan,
            "meta_model": META_MODEL,
        }
    )


@app.route("/api/history", methods=["GET"])
def history():
    try:
        client = get_supabase_client()
        if client is None:
            return jsonify(
                {
                    "ok": False,
                    "supabase_configured": False,
                    "items": [],
                    "error": (
                        "Riwayat belum tersedia karena SUPABASE_URL dan "
                        "SUPABASE_SECRET_KEY belum diatur di server."
                    ),
                }
            )

        response = (
            client.table("riwayat_prediksi")
            .select(
                "id, created_at, jam_belajar_per_hari, kehadiran_persen, "
                "nilai_tugas, nilai_kuis, nilai_uts, nilai_uas, "
                "aktivitas_organisasi, waktu_tidur_jam, hasil, peluang_lulus"
            )
            .order("created_at", desc=True)
            .limit(10)
            .execute()
        )
        return jsonify(
            {
                "ok": True,
                "supabase_configured": True,
                "items": response.data or [],
                "error": None,
            }
        )
    except Exception:
        app.logger.exception("Gagal mengambil riwayat prediksi dari Supabase")
        return (
            jsonify(
                {
                    "ok": False,
                    "supabase_configured": True,
                    "items": [],
                    "error": (
                        "Tidak dapat mengambil riwayat prediksi dari Supabase saat ini."
                    ),
                }
            ),
            502,
        )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
