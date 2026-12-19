import random
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from faker import Faker
from sklearn.cluster import AgglomerativeClustering
from sklearn.datasets import make_blobs, make_classification, make_regression
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, mean_squared_error
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

N = 50
FAKER_SEED = 42
RANDOM_SEED = 42
Faker.seed(FAKER_SEED)
random.seed(RANDOM_SEED)
fake = Faker("ru_RU")
folder = Path(__file__).resolve().parent

# задание 1 - генерация товаров магазина электроники с помощью faker
price_ranges = {
    "Смартфон": (10000, 90000),
    "Ноутбук": (35000, 180000),
    "Телевизор": (20000, 130000),
    "Аудио": (1000, 35000)
}
brands = ["Samsung", "Apple", "Xiaomi", "Lenovo", "Sony", "LG", "Asus"]
model_words = ["Про", "Лайт", "Макс", "Мини", "Стандарт", "Ультра",
               "Плюс", "Комфорт", "Классик", "Смарт", "Эко",
               "Прайм", "Эйр", "Нео", "Турбо", "Компакт", "Оптима"]


def generate_products():
    products = []
    categories = list(price_ranges)
    for i in range(N):
        category = categories[i % len(categories)]
        low, high = price_ranges[category]
        popular = random.choice([True, False])
        products.append({
            "product_name": category + " " + fake.word(ext_word_list=model_words),
            "category": category,
            "brand": random.choice(brands),
            "price": random.randint(low, high),
            "warranty_months": random.randint(6, 36),
            "stock": random.randint(0, 100),
            "is_popular": popular,
            "returns": random.randint(0, 3) if popular else random.randint(4, 10)
        })
    return pd.DataFrame(products)


df = generate_products()
print("ЗАДАНИЕ 1. ТОВАРЫ МАГАЗИНА ЭЛЕКТРОНИКИ")
print("Первые 10 строк:")
print(df.head(10).to_string(index=False))
print("Количество записей:", len(df))
print("Типы данных:")
print(df.dtypes.to_string())
print("Описательная статистика:")
print(df.describe(include="all").to_string())

assert len(df) == N
assert (df["price"] > 0).all()
assert df["warranty_months"].between(6, 36).all()
assert df["returns"].between(0, 10).all()
for category, price in zip(df["category"], df["price"]):
    low, high = price_ranges[category]
    assert low <= price <= high
mean_returns = df.groupby("is_popular")["returns"].mean()
assert mean_returns[True] <= mean_returns[False]

csv_path = folder / "electronics.csv"
df.to_csv(csv_path, index=False, encoding="utf-8")
df_loaded = pd.read_csv(csv_path, encoding="utf-8")
assert len(df_loaded) == N
pd.testing.assert_frame_equal(df, df_loaded)
print("Среднее число возвратов у популярных товаров:", round(mean_returns[True], 2))
print("Среднее число возвратов у остальных товаров:", round(mean_returns[False], 2))
print("Все проверки пройдены. Файл сохранён:", csv_path.name)
print("CSV прочитан обратно:", df_loaded.shape)

# задание 2.1 - сравнение классификаторов на синтетических данных
print("\nЗАДАНИЕ 2.1. СРАВНЕНИЕ КЛАССИФИКАТОРОВ")
results = []
for informative in [10, 15, 20]:
    x, y = make_classification(
        n_samples=1500, n_features=25, n_informative=informative,
        n_redundant=2, random_state=RANDOM_SEED
    )
    x_train, x_test, y_train, y_test = train_test_split(
        x, y, test_size=0.3, random_state=RANDOM_SEED, stratify=y
    )
    models = {
        "Логистическая регрессия": make_pipeline(
            StandardScaler(), LogisticRegression(max_iter=1000, solver="liblinear")
        ),
        "Случайный лес": RandomForestClassifier(
            n_estimators=100, random_state=RANDOM_SEED
        ),
        "Многослойный персептрон": make_pipeline(
            StandardScaler(), MLPClassifier(
                hidden_layer_sizes=(30,), max_iter=350,
                early_stopping=True, random_state=RANDOM_SEED
            )
        )
    }
    for name, model in models.items():
        model.fit(x_train, y_train)
        predictions = model.predict(x_test)
        results.append({
            "informative": informative,
            "model": name,
            "accuracy": accuracy_score(y_test, predictions)
        })

classification_results = pd.DataFrame(results)
print(classification_results.round(3).to_string(index=False))
best = classification_results.loc[classification_results["accuracy"].idxmax()]
print("Лучшая точность:", best["model"], "при", best["informative"],
      "информативных признаках:", round(best["accuracy"], 3))

# задание 2.2 - кластеризация четырех групп методом уорда
print("\nЗАДАНИЕ 2.2. КЛАСТЕРИЗАЦИЯ")
blobs, _ = make_blobs(
    n_samples=N, n_features=2,
    centers=[[-2, -1], [-1, 1], [1, -1], [2, 1]],
    cluster_std=0.25, random_state=RANDOM_SEED
)
synthetic_price = 85000 + blobs[:, 0] * 25000
synthetic_stock = 50 + blobs[:, 1] * 25
points = np.column_stack((synthetic_price, synthetic_stock))
scaled_points = StandardScaler().fit_transform(points)
clusters = AgglomerativeClustering(n_clusters=4, linkage="ward").fit_predict(scaled_points)
print("Число кластеров:", len(np.unique(clusters)))
print("Число объектов в каждом кластере:")
print(pd.Series(clusters).value_counts().sort_index().to_string())
plt.figure(figsize=(8, 5))
plt.scatter(points[:, 0], points[:, 1], c=clusters, cmap="viridis", s=55)
plt.xlabel("Цена товара, руб.")
plt.ylabel("Остаток на складе, шт.")
plt.title("Четыре кластера товаров (метод Уорда)")
plt.tight_layout()
plt.savefig(folder / "lr13_clusters.png", dpi=200)
plt.close()

# задание 2.3 - влияние шума на логистическую регрессию
print("\nЗАДАНИЕ 2.3. ВЛИЯНИЕ ШУМА")
fig, axes = plt.subplots(1, 3, figsize=(15, 4))
for ax, noise in zip(axes, [10, 50, 100]):
    x, y = make_regression(
        n_samples=150, n_features=1, noise=noise, random_state=RANDOM_SEED
    )
    threshold = np.median(y)
    y_binary = (y >= threshold).astype(int)
    x_train, x_test, y_train, y_test = train_test_split(
        x, y_binary, test_size=0.3, random_state=RANDOM_SEED,
        stratify=y_binary
    )
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, solver="liblinear"))
    model.fit(x_train, y_train)
    probabilities = model.predict_proba(x_test)[:, 1]
    error = mean_squared_error(y_test, probabilities)
    accuracy = accuracy_score(y_test, model.predict(x_test))
    print("Шум:", noise, "MSE вероятностей:", round(error, 3),
          "Точность классификации:", round(accuracy, 3))
    ax.scatter(x[:, 0], y, c=y_binary, cmap="coolwarm", s=22)
    ax.axhline(threshold, color="gray", linestyle="--")
    ax.set_title("Шум " + str(noise) + ", MSE=" + str(round(error, 3)))
    ax.set_xlabel("Признак X")
    ax.set_ylabel("Непрерывная величина y")
fig.tight_layout()
fig.savefig(folder / "lr13_noise.png", dpi=200)
plt.close(fig)
print("Графики сохранены: lr13_clusters.png, lr13_noise.png")
