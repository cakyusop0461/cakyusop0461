"""Perceptron.

Model klasifikasi dua kelas yang paling dasar. Tiap fitur dikasih
bobot, skornya dihitung dari jumlah bobot kali fitur ditambah bias:

    skor = w1*x1 + w2*x2 + ... + wn*xn + b

Kalau skornya >= 0 prediksinya kelas positif, kalau negatif kelas
satunya. Waktu training, bobot hanya diubah kalau prediksinya salah:

    w = w + learning_rate * label * x
    b = b + learning_rate * label

dengan label +1 untuk kelas positif dan -1 untuk kelas satunya.
Proses itu diulang beberapa epoch sampai datanya habis dipelajari.

Fitur distandarisasi dulu waktu fit, karena skala fitur beda jauh.
Bobot yang dipakai untuk prediksi adalah rata-rata bobot selama
training (averaged perceptron), biar hasilnya lebih stabil kalau
datanya tidak bisa dipisahkan sempurna oleh satu garis.
"""

import math
import random


class Perceptron:
    def __init__(self, learning_rate=0.1, epochs=100, random_state=42):
        self.learning_rate = learning_rate
        self.epochs = epochs
        self.random_state = random_state

    def fit(self, X, y):
        self.kelas = sorted(set(y), key=str)
        if len(self.kelas) != 2:
            raise ValueError("Perceptron ini untuk dua kelas saja")
        # kelas positifnya Lulus kalau ada, selain itu kelas terakhir
        self.kelas_positif = "Lulus" if "Lulus" in self.kelas else self.kelas[-1]
        self.kelas_negatif = [k for k in self.kelas if k != self.kelas_positif][0]

        # standarisasi fitur dari data latih
        self.rata_rata = []
        self.simpangan_baku = []
        for kolom in zip(*X):
            rata = sum(kolom) / len(kolom)
            varians = sum((nilai - rata) ** 2 for nilai in kolom) / len(kolom)
            self.rata_rata.append(rata)
            self.simpangan_baku.append(math.sqrt(varians) or 1.0)

        X_standar = [self._standarisasi(baris) for baris in X]
        label_angka = [1 if label == self.kelas_positif else -1 for label in y]

        jumlah_fitur = len(X[0])
        bobot = [0.0] * jumlah_fitur
        bias = 0.0
        total_bobot = [0.0] * jumlah_fitur
        total_bias = 0.0
        langkah = 0

        indeks = list(range(len(X)))
        acak = random.Random(self.random_state)
        for _ in range(self.epochs):
            acak.shuffle(indeks)
            for i in indeks:
                x = X_standar[i]
                target = label_angka[i]
                skor = sum(w * nilai for w, nilai in zip(bobot, x)) + bias
                if target * skor <= 0:
                    # prediksi salah, bobotnya digeser ke arah yang benar
                    for j in range(jumlah_fitur):
                        bobot[j] += self.learning_rate * target * x[j]
                    bias += self.learning_rate * target
                for j in range(jumlah_fitur):
                    total_bobot[j] += bobot[j]
                total_bias += bias
                langkah += 1

        # bobot rata-rata selama training
        self.bobot = [nilai / langkah for nilai in total_bobot]
        self.bias = total_bias / langkah
        return self

    def _standarisasi(self, baris):
        return [
            (nilai - rata) / simpangan
            for nilai, rata, simpangan in zip(
                baris, self.rata_rata, self.simpangan_baku
            )
        ]

    def skor(self, x):
        x_standar = self._standarisasi(x)
        return sum(w * nilai for w, nilai in zip(self.bobot, x_standar)) + self.bias

    def predict_one(self, x):
        return self.kelas_positif if self.skor(x) >= 0 else self.kelas_negatif

    def predict(self, X):
        return [self.predict_one(x) for x in X]
