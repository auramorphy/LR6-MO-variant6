import numpy as np
import matplotlib.pyplot as plt
from scipy.spatial.distance import cdist
from scipy.cluster.hierarchy import dendrogram, linkage
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from pathlib import Path

folder = Path(__file__).resolve().parent / 'ЛР5_графики'
folder.mkdir(exist_ok=True)

# задание 1. генерация трёх кластеров

np.random.seed(6)
centers_true = np.array([[-1, 3], [2, 0], [4, -2]])
X = np.vstack([np.random.normal(center, 0.5, (50, 2)) for center in centers_true])

print('========== ЛР5. КЛАСТЕРНЫЙ АНАЛИЗ. ВАРИАНТ 6 ==========')
print('\nЗадание 1. Генерация данных')
print('150 точек, 3 кластера по 50 точек')
print('Центры: (-1; 3), (2; 0), (4; -2)')

plt.figure(figsize=(7, 5))
for i in range(3):
    plt.scatter(X[i * 50:(i + 1) * 50, 0], X[i * 50:(i + 1) * 50, 1], label=f'Группа {i + 1}')
plt.scatter(centers_true[:, 0], centers_true[:, 1], marker='X', s=130, label='Заданные центры')
plt.title('Задание 1. Исходные данные')
plt.xlabel('x1')
plt.ylabel('x2')
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig(folder / '01_исходные_данные.png', dpi=140)
plt.close()


# задание 2. метод k-средних вручную

def manual_kmeans(X, k, iterations=3):
    np.random.seed(42)
    centroids = np.random.normal(0, 1, (k, 2))
    history = [centroids.copy()]

    for i in range(iterations):
        labels = cdist(X, centroids).argmin(axis=1)
        for j in range(k):
            points = X[labels == j]
            if len(points) > 0:
                centroids[j] = points.mean(axis=0)
        history.append(centroids.copy())

    labels = cdist(X, centroids).argmin(axis=1)
    return labels, centroids, history


labels, centers_manual, history = manual_kmeans(X, 3)

fig, axes = plt.subplots(2, 2, figsize=(10, 8))
for step, ax in enumerate(axes.flat):
    centers = history[step]
    groups = cdist(X, centers).argmin(axis=1)
    ax.scatter(X[:, 0], X[:, 1], c=groups, cmap='viridis', s=14)
    ax.scatter(centers[:, 0], centers[:, 1], marker='*', s=200, c='red')
    ax.set_title(f'Шаг {step}')
    ax.grid(True)
plt.tight_layout()
plt.savefig(folder / '02_kmeans_по_шагам.png', dpi=140)
plt.close()

print('\nЗадание 2. Ручной k-means (3 итерации)')
for i, center in enumerate(centers_manual, 1):
    print(f'Центроид {i}: ({center[0]:.2f}; {center[1]:.2f})')

fig, axes = plt.subplots(1, 2, figsize=(10, 4))
for ax, k in zip(axes, [2, 4]):
    groups, centers, steps = manual_kmeans(X, k)
    ax.scatter(X[:, 0], X[:, 1], c=groups, cmap='viridis', s=14)
    ax.scatter(centers[:, 0], centers[:, 1], marker='*', s=200, c='red')
    ax.set_title(f'Неверное число кластеров: k={k}')
    ax.grid(True)
plt.tight_layout()
plt.savefig(folder / '03_неверное_число_кластеров.png', dpi=140)
plt.close()
print('Также проверено неверное число кластеров: k=2 и k=4')


# задание 3. метод локтя и коэффициент силуэта

ks = range(1, 11)
wcss = []
silhouette = []

for k in ks:
    model = KMeans(n_clusters=k, n_init=10, random_state=42)
    labels = model.fit_predict(X)
    wcss.append(model.inertia_)
    if k >= 2:
        silhouette.append(silhouette_score(X, labels))

best_k = np.argmax(silhouette) + 2

fig, axes = plt.subplots(1, 2, figsize=(10, 4))
axes[0].plot(list(ks), wcss, 'o-')
axes[0].set_title('Метод локтя')
axes[0].set_xlabel('Количество кластеров k')
axes[0].set_ylabel('WCSS')
axes[1].plot(list(range(2, 11)), silhouette, 'o-')
axes[1].set_title('Коэффициент силуэта')
axes[1].set_xlabel('Количество кластеров k')
axes[1].set_ylabel('Silhouette')
for ax in axes:
    ax.grid(True)
plt.tight_layout()
plt.savefig(folder / '04_локоть_и_силуэт.png', dpi=140)
plt.close()

model = KMeans(n_clusters=best_k, n_init=10, random_state=42)
labels_final = model.fit_predict(X)
centers_final = model.cluster_centers_

plt.figure(figsize=(7, 5))
plt.scatter(X[:, 0], X[:, 1], c=labels_final, cmap='viridis', s=20)
plt.scatter(centers_final[:, 0], centers_final[:, 1], marker='X', s=150, label='Найденные центры')
plt.scatter(centers_true[:, 0], centers_true[:, 1], marker='P', s=120, label='Заданные центры')
plt.title(f'Задание 3. K-means: k={best_k}')
plt.xlabel('x1')
plt.ylabel('x2')
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig(folder / '05_итоговый_kmeans.png', dpi=140)
plt.close()

print('\nЗадание 3. Подбор количества кластеров')
print(f'Лучшее k по силуэту: {best_k}, силуэт: {max(silhouette):.3f}')
print('По графику локтя наиболее заметный излом: k=3')
for i, center in enumerate(centers_final, 1):
    print(f'Найденный центр {i}: ({center[0]:.2f}; {center[1]:.2f})')


# задание 4. иерархическая кластеризация

Z = linkage(X, method='ward')
plt.figure(figsize=(10, 5))
dendrogram(Z, truncate_mode='lastp', p=30, show_contracted=True, leaf_rotation=90, leaf_font_size=9)
plt.title('Задание 4. Дендрограмма (метод Уорда)')
plt.xlabel('Группы точек')
plt.ylabel('Расстояние объединения')
plt.grid(True, axis='y')
plt.tight_layout()
plt.savefig(folder / '06_дендрограмма.png', dpi=140)
plt.close()
print('\nЗадание 4. Дендрограмма построена методом Уорда')


# задание 5. нейронная сеть Кохонена

K = 7
N = 5
std = 0.05
new_point = np.array([0.6, 0.9])
centers_kohonen = np.array([
    [0.10, 0.15], [0.35, 0.20], [0.70, 0.15],
    [0.15, 0.55], [0.45, 0.52], [0.80, 0.58], [0.58, 0.82]
])

rng = np.random.default_rng(6)
P = np.vstack([rng.normal(center, std, (N, 2)) for center in centers_kohonen])

rng = np.random.default_rng(42)
W = P[rng.choice(len(P), K, replace=False)].copy()

for epoch in range(50):
    eta = 0.1 * (1 - epoch / 50)
    for point in P:
        j = np.linalg.norm(W - point, axis=1).argmin()
        W[j] += eta * (point - W[j])

winner = np.linalg.norm(W - new_point, axis=1).argmin()

plt.figure(figsize=(7, 5))
plt.scatter(P[:, 0], P[:, 1], marker='^', label='Данные')
plt.scatter(W[:, 0], W[:, 1], marker='o', s=100, label='Веса нейронов')
plt.scatter(new_point[0], new_point[1], marker='+', s=180, label='Новый вектор')
plt.scatter(W[winner, 0], W[winner, 1], s=250, facecolors='none', edgecolors='black', label='Нейрон-победитель')
plt.title('Задание 5. Слой Кохонена')
plt.xlabel('x1')
plt.ylabel('x2')
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig(folder / '07_сеть_кохонена.png', dpi=140)
plt.close()

print('\nЗадание 5. Сеть Кохонена')
print('7 нейронов, 35 точек, 50 эпох, начальная скорость 0.1')
print('Найденные центры (веса):')
for i, center in enumerate(W, 1):
    print(f'Нейрон {i}: ({center[0]:.3f}; {center[1]:.3f})')
print(f'Новый вектор: (0.6; 0.9). Победил нейрон {winner + 1}')
print('\nГрафики сохранены в папку:', folder)
