"""Отдельная загрузка Banknote Authentication в data/.
Запуск из корня: python src/download_data.py --variant V6
"""
from pathlib import Path
from urllib.request import urlretrieve
import argparse
parser=argparse.ArgumentParser()
parser.add_argument('--variant',default='V6')
args=parser.parse_args()
if args.variant.upper()!='V6':
    raise SystemExit('В комплекте реализован вариант V6.')
root=Path(__file__).resolve().parents[1]
target=root/'data'/'data_banknote_authentication.txt'
target.parent.mkdir(exist_ok=True)
url='https://archive.ics.uci.edu/ml/machine-learning-databases/00267/data_banknote_authentication.txt'
urlretrieve(url,target)
print('Загружен оригинальный датасет UCI:',target)
