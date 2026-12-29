"""Algoritma klasifikasi, satu file satu algoritma."""

from .knn import KNN
from .naive_bayes import GaussianNaiveBayes
from .perceptron import Perceptron

__all__ = ["KNN", "GaussianNaiveBayes", "Perceptron"]
