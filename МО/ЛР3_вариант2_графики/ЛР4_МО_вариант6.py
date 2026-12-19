
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score,
                             classification_report, confusion_matrix,
                             ConfusionMatrixDisplay, roc_auc_score)
from sklearn.model_selection import train_test_split
from sklearn.multiclass import OneVsRestClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.svm import SVC

warnings.filterwarnings('ignore', category=RuntimeWarning, message='.*encountered in matmul')
folder = Path(__file__).resolve().parent
out = folder / 'ЛР4_графики'
out.mkdir(exist_ok=True)


def save(name):
    plt.tight_layout()
    plt.savefig(out / name, dpi=130)
    plt.close()


def knn(k, p=2, weights='uniform'):
    return Pipeline([('scale', StandardScaler()),
                     ('model', KNeighborsClassifier(n_neighbors=k, p=p, weights=weights))])


def svm(kernel, c=1, gamma='scale'):
    return Pipeline([('scale', StandardScaler()),
                     ('model', SVC(kernel=kernel, C=c, gamma=gamma))])


# часть 1. бинарная классификация

df = pd.read_csv(folder / 'medical_diagnosis_knn_svm.csv')
X = df.drop(columns=['patient_id', 'diagnosis'])
y = df['diagnosis']

print('\n========== ЧАСТЬ 1. БИНАРНАЯ КЛАССИФИКАЦИЯ ==========')
print(f'Данные: {len(df)} наблюдений, {X.shape[1]} признаков, пропусков: {df.isna().sum().sum()}')
print(f'Классы: benign — {(y == "benign").sum()}, malignant — {(y == "malignant").sum()}')

ranges = X.max() - X.min()
print(f'Пример масштабов: mean_area={ranges["mean_area"]:.1f}, mean_smoothness={ranges["mean_smoothness"]:.3f}')

X_tv, X_test, y_tv, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42
)

X_train, X_val, y_train, y_val = train_test_split(
    X_tv, y_tv, test_size=0.25, stratify=y_tv, random_state=42
)

print(f'Разбиение: обучение {len(y_train)}, проверка {len(y_val)}, тест {len(y_test)}')


# часть 1. задание 1, вариант 6

print('\n1. kNN: сравнение k=3, 7 и 15')

train_f1, val_f1 = [], []

for k in range(1, 26, 2):
    model = knn(k)
    model.fit(X_train, y_train)

    train_f1.append(
        f1_score(y_train, model.predict(X_train), pos_label='malignant')
    )
    val_f1.append(
        f1_score(y_val, model.predict(X_val), pos_label='malignant')
    )

    if k in [3, 7, 15]:
        print(f'   k={k:2}: F1 обучение={train_f1[-1]:.3f}, проверка={val_f1[-1]:.3f}')

plt.figure(figsize=(7, 4))
plt.plot(range(1, 26, 2), train_f1, 'o-', label='Train F1')
plt.plot(range(1, 26, 2), val_f1, 's-', label='Validation F1')
plt.xlabel('k')
plt.ylabel('F1')
plt.legend()
plt.grid()
save('01_knn.png')

best_knn_f1 = -1

for k in [3, 5, 7, 9, 11, 13, 15]:
    for p in [1, 2]:
        for weight in ['uniform', 'distance']:
            model = knn(k, p, weight)
            model.fit(X_train, y_train)

            score = f1_score(
                y_val, model.predict(X_val), pos_label='malignant'
            )

            if score > best_knn_f1:
                best_knn_f1 = score
                best_knn_params = (k, p, weight)

print(f'   Лучший kNN: k={best_knn_params[0]}, p={best_knn_params[1]}, веса={best_knn_params[2]}, F1={best_knn_f1:.3f}')


print('\n2. SVM: подбор параметров')

best_lin_f1 = -1

for c in [0.1, 1, 10, 100]:
    model = svm('linear', c)
    model.fit(X_train, y_train)

    score = f1_score(
        y_val, model.predict(X_val), pos_label='malignant'
    )

    print(f'   Линейная: C={c:<5} F1={score:.3f}, опорных векторов={model.named_steps["model"].n_support_.sum()}')

    if score > best_lin_f1:
        best_lin_f1, best_lin_c = score, c

best_rbf_f1 = -1

for c in [0.1, 1, 10, 100]:
    for gamma in ['scale', 0.01, 0.1, 1]:
        model = svm('rbf', c, gamma)
        model.fit(X_train, y_train)

        score = f1_score(
            y_val, model.predict(X_val), pos_label='malignant'
        )

        if score > best_rbf_f1:
            best_rbf_f1, best_rbf_params = score, (c, gamma)

print(f'   Лучшая RBF: C={best_rbf_params[0]}, gamma={best_rbf_params[1]}, F1={best_rbf_f1:.3f}')


# часть 1. границы kNN и SVM

cols = ['mean_radius', 'mean_texture']

g1, g2 = np.meshgrid(
    np.linspace(X[cols[0]].min()-1, X[cols[0]].max()+1, 120),
    np.linspace(X[cols[1]].min()-1, X[cols[1]].max()+1, 120)
)

points = pd.DataFrame({
    cols[0]: g1.ravel(),
    cols[1]: g2.ravel()
})

fig, axes = plt.subplots(1, 2, figsize=(10, 4))

for ax, model, title in [
    (axes[0], knn(7), 'kNN'),
    (axes[1], svm('rbf', 10), 'SVM RBF')
]:
    model.fit(X_train[cols], y_train)

    regions = (
        model.predict(points) == 'malignant'
    ).astype(int).reshape(g1.shape)

    ax.contourf(g1, g2, regions, alpha=0.2)

    for cl in ['benign', 'malignant']:
        mask = y_train == cl
        ax.scatter(
            X_train.loc[mask, cols[0]],
            X_train.loc[mask, cols[1]],
            s=9, label=cl
        )

    ax.set_title(title)
    ax.legend()

save('02_границы.png')


# часть 1. тестирование

models = {
    'kNN': knn(*best_knn_params),
    'SVM linear': svm('linear', best_lin_c),
    'SVM RBF': svm('rbf', *best_rbf_params)
}

results = []

for name, model in models.items():
    model.fit(X_tv, y_tv)
    pred = model.predict(X_test)

    results.append([
        name,
        accuracy_score(y_test, pred),
        precision_score(y_test, pred, pos_label='malignant'),
        recall_score(y_test, pred, pos_label='malignant'),
        f1_score(y_test, pred, pos_label='malignant')
    ])

print('\n3. Результаты на тестовой выборке')

for name, acc, precision, recall, f1 in results:
    print(f'   {name:<11}: точность={acc*100:5.1f}%, Precision={precision:.3f}, Recall={recall:.3f}, F1={f1:.3f}')

best_name = max(results, key=lambda row: row[-1])[0]
best_pred = models[best_name].predict(X_test)

cm = confusion_matrix(
    y_test, best_pred, labels=['malignant', 'benign']
)

print(f'   Лучшая модель: {best_name}')
print(f'   Malignant: правильно {cm[0, 0]} из {cm[0].sum()}, пропущено {cm[0, 1]}')
print(f'   Benign: правильно {cm[1, 1]} из {cm[1].sum()}, ложных тревог {cm[1, 0]}')

ConfusionMatrixDisplay.from_predictions(
    y_test, best_pred, labels=['malignant', 'benign']
)

save('03_матрица_бинарная.png')


# часть 2. задание 1

phone = pd.read_csv(
    folder / 'mobile_price_segment_sample.csv'
).drop_duplicates()

X = phone.drop(columns=['phone_id', 'price_segment'])
y = phone['price_segment']

classes = ['budget', 'standard', 'premium', 'flagship']

print('\n========== ЧАСТЬ 2. МНОГОКЛАССОВАЯ КЛАССИФИКАЦИЯ ==========')
print(f'Данные: {len(phone)} смартфонов, пропусков: {phone.isna().sum().sum()}')
print('Классы:', ', '.join(f'{cl}={int((y == cl).sum())}' for cl in classes))

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, stratify=y, random_state=42
)

numbers = [
    'ram_gb', 'storage_gb', 'battery_mah',
    'screen_size', 'camera_mp', 'processor_score', 'weight_g'
]

categories = ['brand_tier', 'os', 'has_5g']

preprocess = ColumnTransformer([
    ('num', Pipeline([
        ('fill', SimpleImputer(strategy='median')),
        ('scale', StandardScaler())
    ]), numbers),

    ('cat', Pipeline([
        ('fill', SimpleImputer(strategy='most_frequent')),
        ('encode', OneHotEncoder(handle_unknown='ignore'))
    ]), categories)
])


# часть 2. задание 2, вариант 6

models = {}
summary = []

for kind in ['Softmax', 'OvR']:
    for l1 in [False, True]:
        args = {
            'C': 1,
            'max_iter': 3000,
            'random_state': 42,
            'solver': 'saga' if l1 else 'lbfgs'
        }

        if l1:
            if tuple(map(int, sklearn.__version__.split('.')[:2])) >= (1, 8):
                args['l1_ratio'] = 1.0
            else:
                args['penalty'] = 'l1'

        log = LogisticRegression(**args)

        if kind == 'OvR':
            log = OneVsRestClassifier(log)

        model = Pipeline([
            ('preprocess', preprocess),
            ('model', log)
        ])

        model.fit(X_train, y_train)

        pred = model.predict(X_test)
        prob = model.predict_proba(X_test)

        auc = roc_auc_score(
            y_test, prob, labels=model.classes_,
            average='macro', multi_class='ovr'
        )

        name = kind + (' L1' if l1 else ' L2')
        models[name] = model

        summary.append([
            name,
            accuracy_score(y_test, pred),
            f1_score(y_test, pred, average='macro'),
            f1_score(y_test, pred, average='weighted'),
            auc
        ])

print('\n1. Сравнение Softmax и OvR (базовая L2 и вариант 6 L1)')
print(pd.DataFrame(
    summary,
    columns=['Модель', 'Accuracy', 'Macro F1', 'Weighted F1', 'ROC-AUC']
).round(3).to_string(index=False))

soft = models['Softmax L1']
ovr = models['OvR L1']

a = soft.predict(X_test)
b = ovr.predict(X_test)

pa = soft.predict_proba(X_test)
pb = ovr.predict_proba(X_test)

print('\n2. Вероятности Softmax для первых трёх смартфонов')

for i, values in enumerate(pa[:3], 1):
    print(
        f'   Смартфон {i}: ' +
        ', '.join(f'{cl}={v*100:.1f}%' for cl, v in zip(soft.classes_, values))
    )

report_soft = classification_report(
    y_test, a, output_dict=True, zero_division=0
)

report_ovr = classification_report(
    y_test, b, output_dict=True, zero_division=0
)

print('\n3. Качество по классам (Precision / Recall / F1)')
print('   Класс      Softmax                 OvR')

for cl in classes:
    s = report_soft[cl]
    o = report_ovr[cl]

    print(
        f'   {cl:<10} '
        f'{s["precision"]:.2f}/{s["recall"]:.2f}/{s["f1-score"]:.2f}       '
        f'{o["precision"]:.2f}/{o["recall"]:.2f}/{o["f1-score"]:.2f}'
    )

fig, axes = plt.subplots(1, 2, figsize=(11, 4))

for ax, pred, title in [
    (axes[0], a, 'Softmax L1'),
    (axes[1], b, 'OvR L1')
]:
    ConfusionMatrixDisplay.from_predictions(
        y_test, pred, labels=classes,
        ax=ax, colorbar=False, xticks_rotation=30
    )

    ax.set_title(title)

save('04_матрицы_смартфоны.png')


# часть 2. задание 3

cm = confusion_matrix(y_test, a, labels=classes)

errors = [
    (classes[i], classes[j], cm[i, j])
    for i in range(4)
    for j in range(4)
    if i != j and cm[i, j] > 0
]

print('\n4. Самые частые ошибки Softmax')

for before, after, count in sorted(errors, key=lambda t: -t[2])[:3]:
    print(f'   {before} -> {after}: {int(count)} случаев')


# часть 2. задание 4

mask = a != b
truth = y_test.to_numpy()

margin_a = (
    np.sort(pa, axis=1)[:, -1] -
    np.sort(pa, axis=1)[:, -2]
)

margin_b = (
    np.sort(pb, axis=1)[:, -1] -
    np.sort(pb, axis=1)[:, -2]
)

diff = X_test.loc[mask].copy()

diff.insert(0, 'Фактический', truth[mask])
diff.insert(1, 'Softmax', a[mask])
diff.insert(2, 'OvR', b[mask])

diff['P Softmax'] = pa.max(axis=1)[mask]
diff['P OvR'] = pb.max(axis=1)[mask]
diff['Разница Softmax'] = margin_a[mask]
diff['Разница OvR'] = margin_b[mask]

diff.to_csv(
    out / 'расхождения.csv',
    index=False,
    encoding='utf-8-sig'
)

print('\n5. Сравнение прогнозов двух моделей')
print(f'   Разных прогнозов: {mask.sum()}')
print(f'   Прав только Softmax: {np.sum(mask & (a == truth))}')
print(f'   Прав только OvR: {np.sum(mask & (b == truth))}')
print(f'   Ошибаются обе: {np.sum(mask & (a != truth) & (b != truth))}')

names = soft.named_steps[
    'preprocess'
].get_feature_names_out()

coefs = soft.named_steps['model'].coef_

print('\n6. Признаки с большими коэффициентами Softmax')

for cl, coef in zip(soft.classes_, coefs):
    top = np.argsort(abs(coef))[-3:][::-1]

    print(
        '   Признаки', cl + ':',
        ', '.join(names[i].split('__')[-1] for i in top)
    )

print('\nГрафики и таблица:', out)
