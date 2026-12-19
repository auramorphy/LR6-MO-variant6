
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from scipy.special import expit
from sklearn.datasets import load_wine, load_breast_cancer
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score, accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

OUT = Path(__file__).resolve().parent / 'ЛР3_вариант2_6_графиков'
OUT.mkdir(exist_ok=True)


def save_plot(fig, filename):
    fig.tight_layout()
    fig.savefig(OUT / filename, dpi=120)
    plt.close(fig)


def quality(y_true, y_pred):
    mse = mean_squared_error(y_true, y_pred)
    return {
        'MAE': round(mean_absolute_error(y_true, y_pred), 5),
        'MSE': round(mse, 5),
        'RMSE': round(float(np.sqrt(mse)), 5),
        'R2': round(r2_score(y_true, y_pred), 5)
    }


def logistic(C, max_iter=2000):
    return LogisticRegression(C=C, solver='liblinear', max_iter=max_iter)


def linear_output(model, X):
    X = np.asarray(X, dtype=float)
    pred = np.einsum('ij,j->i', X, model.coef_, optimize=False) + float(model.intercept_)
    if not np.all(np.isfinite(pred)):
        raise ValueError('Линейная регрессия: получены некорректные значения')
    return pred


def logistic_probability(model, X):
    X = np.asarray(X, dtype=float)
    scores = np.einsum('ij,j->i', X, model.coef_[0], optimize=False) + float(model.intercept_[0])
    if not np.all(np.isfinite(scores)):
        raise ValueError('Логистическая регрессия: получены некорректные значения')
    return expit(scores)


def logistic_class(model, X):
    return (logistic_probability(model, X) >= 0.5).astype(int)


# Линейная регрессия — генерация данных, обучение, проверка

rng = np.random.default_rng(42)
x = rng.normal(size=100)
y = 0.5 + 1.0 * x + rng.normal(0, 0.1, size=100)

indices = rng.permutation(100)
train_idx, test_idx = indices[:70], indices[70:]
x_train, y_train = x[train_idx], y[train_idx]
x_test, y_test = x[test_idx], y[test_idx]

coef_a = float(rng.standard_normal())
coef_b = float(rng.random())
loss_values = []

for ep in range(100):
    prediction = coef_b + coef_a * x_train
    error = prediction - y_train
    loss = np.mean(error ** 2)
    loss_values.append(loss)

    coef_a -= 0.01 * 2 * np.mean(x_train * error)
    coef_b -= 0.01 * 2 * np.mean(error)

    if ep in (0, 99):
        print(f'Эпоха {ep}: MSE={loss:.4f}, a={coef_a:.4f}, b={coef_b:.4f}')

manual_pred = coef_b + coef_a * x_test
order = np.argsort(x_test)


# Линейная регрессия — задание 1

lin = LinearRegression()
lin.fit(x_train.reshape(-1, 1), y_train)
sk_pred = linear_output(lin, x_test.reshape(-1, 1))

q = quality(y_test, sk_pred)
print(f'\nЛинейная регрессия sklearn: a={lin.coef_[0]:.4f}, b={lin.intercept_:.4f}')
print(f'MAE={q["MAE"]:.4f}, MSE={q["MSE"]:.4f}, RMSE={q["RMSE"]:.4f}, R²={q["R2"]:.4f}')

fig, axs = plt.subplots(2, 2, figsize=(11, 8))
axs[0, 0].scatter(x_train, y_train, s=15)
axs[0, 0].set_title('70 обучающих примеров')

axs[0, 1].plot(loss_values)
axs[0, 1].set_title('Ошибка градиентного спуска (100 эпох)')
axs[0, 1].set_xlabel('Эпоха')
axs[0, 1].set_ylabel('MSE')

for ax, pred, title in [
    (axs[1, 0], manual_pred, 'Градиентный спуск'),
    (axs[1, 1], sk_pred, 'sklearn')
]:
    ax.scatter(x_test, y_test, s=15, label='Настоящие значения')
    ax.plot(x_test[order], pred[order], label='Предсказания')
    ax.set_title(title)
    ax.legend(fontsize=8)

save_plot(fig, '01_линейная_регрессия.png')


# Линейная регрессия — задание 2: выброс

y_bad = y_train.copy()
y_bad[0] = 100

bad_model = LinearRegression()
bad_model.fit(x_train.reshape(-1, 1), y_bad)
bad_pred = linear_output(bad_model, x_test.reshape(-1, 1))

q = quality(y_test, bad_pred)
print(f'С выбросом: MSE={q["MSE"]:.4f}, R²={q["R2"]:.4f}')

xx = np.linspace(x.min(), x.max(), 150)
fig, axs = plt.subplots(1, 2, figsize=(11, 4))

for ax in axs:
    ax.scatter(x_train, y_bad, s=12, label='Данные с выбросом')
    ax.plot(xx, linear_output(lin, xx.reshape(-1, 1)), label='Без выброса')
    ax.plot(xx, linear_output(bad_model, xx.reshape(-1, 1)), label='С выбросом')
    ax.set_xlabel('x')
    ax.legend(fontsize=8)

axs[0].set_title('Все данные, включая y = 100')
axs[1].set_ylim(-8, 8)
axs[1].set_title('Масштаб без верхнего выброса')
save_plot(fig, '02_влияние_выброса.png')


# Линейная регрессия — задание 3: Wine

wine = load_wine()
Xw_train, Xw_test, yw_train, yw_test = train_test_split(
    wine.data, wine.target, test_size=0.3, random_state=42, stratify=wine.target
)

train_counts = np.bincount(yw_train, minlength=3)
test_counts = np.bincount(yw_test, minlength=3)

print('\nWine: классы 0/1/2')
print('Обучение:', ', '.join(f'{i}: {n}' for i, n in enumerate(train_counts)))
print('Тест:', ', '.join(f'{i}: {n}' for i, n in enumerate(test_counts)))

print('Первые три обучающих примера (13 признаков):')
for i, sample in enumerate(Xw_train[:3], 1):
    print(f'  {i}:', ', '.join(f'{v:.2f}' for v in sample))

wine_lin = LinearRegression()
wine_lin.fit(Xw_train, yw_train)
wine_pred = linear_output(wine_lin, Xw_test)

q = quality(yw_test, wine_pred)
print(f'Wine: смещение b={wine_lin.intercept_:.4f}')
print('Коэффициенты a (13):', ', '.join(f'{v:.3f}' for v in wine_lin.coef_))
print(f'Wine: MSE={q["MSE"]:.4f}, R²={q["R2"]:.4f}')


# Линейная регрессия — задание 4: преобразование прогнозов в классы

wine_classes = np.clip(np.rint(wine_pred), 0, 2).astype(int)
print(f'Wine: точность классификации={accuracy_score(yw_test, wine_classes)*100:.2f}%')

fig, ax = plt.subplots(figsize=(7, 4))
ax.scatter(Xw_test[:, 0], yw_test, s=18, label='Правильный класс')
ax.scatter(Xw_test[:, 0], wine_pred, s=18, alpha=0.6, label='Прогноз модели')
ax.set_xlabel(wine.feature_names[0])
ax.set_ylabel('Класс / прогноз')
ax.set_title('Wine: реальные и предсказанные значения')
ax.legend()
save_plot(fig, '03_wine.png')


# Логистическая регрессия — задание 1: генерация данных

N_SAMPLES = 100
LOG_SEED = 2
CLASS1_FACTOR = 5.0
LOG_NOISE = 0.4


def make_classes(noise_level):
    generator = np.random.RandomState(LOG_SEED)
    X = generator.normal(size=N_SAMPLES)
    labels = (X > 0).astype(int)
    X[X > 0] *= CLASS1_FACTOR
    X += noise_level * generator.normal(size=N_SAMPLES)
    return X.reshape(-1, 1), labels


# Логистическая регрессия — задание 2: сравнение с линейной

Xlog, ylog = make_classes(LOG_NOISE)
log_model = logistic(C=1e5)
log_model.fit(Xlog, ylog)

linear_for_classes = LinearRegression()
linear_for_classes.fit(Xlog, ylog)
grid = np.linspace(Xlog.min() - 1, Xlog.max() + 1, 250).reshape(-1, 1)

fig, axs = plt.subplots(1, 2, figsize=(11, 4))
t = np.linspace(-6, 6, 121)

axs[0].plot(t, expit(t))
axs[0].set_title('Сигмоида')
axs[0].grid(alpha=0.3)

axs[1].scatter(Xlog[:, 0], ylog, s=12, alpha=0.5)
axs[1].plot(grid[:, 0], logistic_probability(log_model, grid), label='Логистическая')
axs[1].plot(grid[:, 0], linear_output(linear_for_classes, grid), label='Линейная')
axs[1].axhline(0.5, color='gray', linestyle='--')
axs[1].set_title('Сравнение двух регрессий')
axs[1].legend()

save_plot(fig, '04_логистическая_и_линейная.png')

print(f'\nИскусственные данные: точность логистической регрессии='
      f'{accuracy_score(ylog, logistic_class(log_model, Xlog))*100:.2f}%')


# Логистическая регрессия — задание 3: влияние шума

noise_levels = [0.0, LOG_NOISE, 1.5, 4.0]
fig, axs = plt.subplots(2, 2, figsize=(10, 7))

for ax, noise_level in zip(axs.ravel(), noise_levels):
    Xn, yn = make_classes(noise_level)
    model = logistic(C=1e5)
    model.fit(Xn, yn)

    line = np.linspace(Xn.min()-1, Xn.max()+1, 250).reshape(-1, 1)
    ax.scatter(Xn[:, 0], yn, s=12, alpha=0.45)
    ax.plot(line[:, 0], logistic_probability(model, line))
    ax.axhline(0.5, linestyle='--', color='gray')
    ax.set_title(
        f'Шум σ = {noise_level}, точность = '
        f'{accuracy_score(yn, logistic_class(model, Xn)):.2f}'
    )

save_plot(fig, '05_уровни_шума.png')


# Логистическая регрессия — задание 4: регуляризация

fig, axs = plt.subplots(1, 3, figsize=(12, 4), sharey=True)

for ax, C in zip(axs, [1e-3, 1, 1e5]):
    model = logistic(C=C)
    model.fit(Xlog, ylog)
    ax.scatter(Xlog[:, 0], ylog, s=10, alpha=0.4)
    ax.plot(grid[:, 0], logistic_probability(model, grid))
    ax.axhline(0.5, linestyle='--', color='gray')
    ax.set_title(
        f'C = {C:g}, точность = '
        f'{accuracy_score(ylog, logistic_class(model, Xlog)):.2f}'
    )

save_plot(fig, '06_регуляризация.png')


# Логистическая регрессия — задание 5: Breast Cancer

cancer = load_breast_cancer()
Xc_train, Xc_test, yc_train, yc_test = train_test_split(
    cancer.data, cancer.target, test_size=0.3, random_state=42,
    stratify=cancer.target
)

scaler = StandardScaler()
Xc_train = scaler.fit_transform(Xc_train)
Xc_test = scaler.transform(Xc_test)

real_lin = LinearRegression()
real_lin.fit(Xc_train, yc_train)
real_lin_pred = linear_output(real_lin, Xc_test)
lin_cls = (real_lin_pred >= 0.5).astype(int)

real_log = logistic(C=1, max_iter=5000)
real_log.fit(Xc_train, yc_train)
log_cls = logistic_class(real_log, Xc_test)

print('\nBreast Cancer:')
print(f'Линейная: точность={accuracy_score(yc_test, lin_cls)*100:.2f}%, '
      f'MSE={mean_squared_error(yc_test, real_lin_pred):.4f}')
print(f'Логистическая: точность={accuracy_score(yc_test, log_cls)*100:.2f}%, '
      f'MSE={mean_squared_error(yc_test, logistic_probability(real_log, Xc_test)):.4f}')

features = np.asarray(cancer.feature_names)

for name, weights in [
    ('Линейная', real_lin.coef_),
    ('Логистическая', real_log.coef_[0])
]:
    top = np.argsort(np.abs(weights))[::-1][:3]
    print(
        f'Главные признаки ({name.lower()}):',
        ', '.join(str(features[i]) for i in top)
    )

for C in [0.01, 1e5]:
    model = logistic(C=C, max_iter=5000)
    model.fit(Xc_train, yc_train)
    print(
        f'Регуляризация C={C:g}: точность='
        f'{accuracy_score(yc_test, logistic_class(model, Xc_test))*100:.2f}%'
    )

print('\nГрафики сохранены в папку:', OUT)
