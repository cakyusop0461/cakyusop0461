"""KNN (K-Nearest Neighbors).

Idenya simpel: data baru dikasih label yang paling banyak dimiliki
oleh k data latih yang jaraknya paling dekat.

Fitur distandarisasi dulu waktu fit, karena skala fitur beda jauh.
Contohnya kehadiran persen angkanya puluhan, sedangkan jam belajar
hanya satuan. Tanpa standarisasi, jaraknya didominasi fitur yang
angkanya besar.
"""

import math
from collections import Counter


class KNN:
    def __init__(self, k=5):
        self.k = k

    def fit(self, X, y):
        # hitung rata-rata dan simpangan baku tiap fitur dari data latih
        self.rata_rata = []
        self.simpangan_baku = []
        for kolom in zip(*X):
            rata = sum(kolom) / len(kolom)
            varians = sum((nilai - rata) ** 2 for nilai in kolom) / len(kolom)
            self.rata_rata.append(rata)
            self.simpangan_baku.append(math.sqrt(varians) or 1.0)

        # KNN tidak benar-benar "belajar", data latihnya disimpan
        # dalam bentuk yang sudah distandarisasi
        self.X_latih = [self._standarisasi(baris) for baris in X]
        self.y_latih = list(y)
        return self

    def _standarisasi(self, baris):
        return [
            (nilai - rata) / simpangan
            for nilai, rata, simpangan in zip(
                baris, self.rata_rata, self.simpangan_baku
            )
        ]

    def tetangga_terdekat(self, x):
        """Daftar (jarak, label) dari yang paling dekat, sebanyak k."""
        x_standar = self._standarisasi(x)
        semua = []
        for baris, label in zip(self.X_latih, self.y_latih):
            jarak = math.sqrt(
                sum((a - b) ** 2 for a, b in zip(x_standar, baris))
            )
            semua.append((jarak, label))
        semua.sort(key=lambda item: item[0])
        return semua[: self.k]

    def predict_one(self, x):
        tetangga = self.tetangga_terdekat(x)
        suara = Counter(label for _, label in tetangga)
        # kalau suaranya seri, yang menang label tetangga paling dekat
        terbanyak = max(suara.values())
        for _, label in tetangga:
            if suara[label] == terbanyak:
                return label

    def predict(self, X):
        return [self.predict_one(x) for x in X]
