"""Gaussian Naive Bayes.

Idenya: hitung peluang data masuk ke tiap kelas, pilih yang paling
besar. Disebut "naive" karena tiap fitur dianggap tidak saling
mempengaruhi. Versi Gaussian dipakai kalau fiturnya angka,
peluangnya dihitung dari rata-rata (mean) dan varians tiap fitur
di tiap kelas.
"""

import math


class GaussianNaiveBayes:
    def __init__(self, var_smoothing=1e-9):
        # angka kecil yang ditambahkan ke varians biar tidak membagi nol
        self.var_smoothing = var_smoothing

    def fit(self, X, y):
        self.kelas = sorted(set(y), key=str)
        self.prior = {}
        self.mean = {}
        self.varians = {}

        for kelas in self.kelas:
            baris_kelas = [baris for baris, label in zip(X, y) if label == kelas]
            self.prior[kelas] = len(baris_kelas) / len(X)
            self.mean[kelas] = []
            self.varians[kelas] = []
            for kolom in zip(*baris_kelas):
                rata_rata = sum(kolom) / len(kolom)
                varians = sum((nilai - rata_rata) ** 2 for nilai in kolom) / len(kolom)
                self.mean[kelas].append(rata_rata)
                self.varians[kelas].append(varians + self.var_smoothing)
        return self

    def hitung_log_peluang(self, x):
        """Skor log peluang x untuk tiap kelas. Yang terbesar yang menang.

        Pakai log supaya hasil kali peluang kecil tidak jadi nol
        karena keterbatasan angka desimal komputer.
        """
        skor = {}
        for kelas in self.kelas:
            total = math.log(self.prior[kelas])
            for nilai, rata_rata, varians in zip(
                x, self.mean[kelas], self.varians[kelas]
            ):
                total += -0.5 * math.log(2 * math.pi * varians)
                total += -((nilai - rata_rata) ** 2) / (2 * varians)
            skor[kelas] = total
        return skor

    def peluang(self, x):
        """Peluang tiap kelas dalam persen, jumlahnya 100%."""
        skor = self.hitung_log_peluang(x)
        terbesar = max(skor.values())
        eksponensial = {
            kelas: math.exp(nilai - terbesar) for kelas, nilai in skor.items()
        }
        total = sum(eksponensial.values())
        return {kelas: nilai / total * 100 for kelas, nilai in eksponensial.items()}

    def predict_one(self, x):
        skor = self.hitung_log_peluang(x)
        return max(skor, key=skor.get)

    def predict(self, X):
        return [self.predict_one(x) for x in X]
