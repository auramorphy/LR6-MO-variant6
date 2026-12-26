from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shap

from ucimlrepo import fetch_ucirepo
from sklearn.model_selection import train_test_split, cross_validate
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeClassifier, plot_tree
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, classification_report, confusion_matrix,
    ConfusionMatrixDisplay
)
from xgboost import XGBClassifier
from catboost import CatBoostClassifier


ROOT = Path(__file__).resolve().parent
FIGURES = ROOT / "figures"
FIGURES.mkdir(exist_ok=True)


def save_plot(name):
    plt.tight_layout()
    plt.savefig(FIGURES / name, dpi=150, bbox_inches="tight")
    plt.close()


# ЗАДАНИЕ 0. ЗАГРУЗКА И АНАЛИЗ ДАННЫХ

data = fetch_ucirepo(id=267)
X = data.data.features.copy()
y = data.data.targets.iloc[:, 0].astype(int)

X.columns = ["variance", "skewness", "curtosis", "entropy"]
X = X.astype(float)

df = X.copy()
df["class"] = y

class_counts = y.value_counts().sort_index()
imbalance = class_counts.min() / class_counts.max()

print("=" * 66)
print("  ЛР №6. ДЕРЕВЬЯ РЕШЕНИЙ И АНСАМБЛИ — ВАРИАНТ 6")
print("=" * 66)

print("\n[0] ИСХОДНЫЕ ДАННЫЕ")
print(f"  Банкноты: {len(df)} | Признаки: {X.shape[1]} | Цель: class (0 или 1)")
print("  Признаки: " + ", ".join(X.columns))
print("  Категориальных признаков нет, все четыре признака числовые.")
print("  Типы данных:")
print(df.dtypes.to_string())
print("\n  Пример первых 5 записей:")
print(df.head().to_string(index=False))
print("\n  Пропуски по столбцам (количество и процент):")
print(pd.DataFrame({
    "Количество": df.isna().sum(),
    "Доля, %": (df.isna().mean() * 100).round(2)
}).to_string())
print(f"\n  Подлинные (класс 0): {class_counts[0]} ({class_counts[0] / len(y):.1%})")
print(f"  Поддельные (класс 1): {class_counts[1]} ({class_counts[1] / len(y):.1%})")
print(f"  Коэффициент баланса: {imbalance:.3f} (выраженного дисбаланса нет)")


# ЗАДАНИЕ 1. РАЗВЕДОЧНЫЙ АНАЛИЗ ДАННЫХ

plt.figure(figsize=(6, 4))
plt.bar(["Подлинная", "Поддельная"], [class_counts[0], class_counts[1]])
plt.title("Распределение классов")
plt.ylabel("Количество")
save_plot("01_распределение_классов.png")

fig, axes = plt.subplots(2, 2, figsize=(9, 6))
for ax, column in zip(axes.flat, X.columns):
    ax.hist(X[column], bins=25, edgecolor="black")
    ax.set_title(column)
    ax.set_ylabel("Количество")
fig.suptitle("Распределение числовых признаков")
save_plot("02_гистограммы.png")

fig, axes = plt.subplots(2, 2, figsize=(9, 6))
for ax, column in zip(axes.flat, X.columns):
    ax.boxplot([X.loc[y == 0, column], X.loc[y == 1, column]])
    ax.set_xticks([1, 2], ["Подлинная", "Поддельная"])
    ax.set_title(column)
fig.suptitle("Признаки в зависимости от класса")
save_plot("03_признаки_по_классам.png")

print("\n[1] АНАЛИЗ ПРИЗНАКОВ")
print("  Построены 3 графика: распределение классов, гистограммы и boxplot.")
print("  Все они сохранены в папке figures.")


# ЗАДАНИЕ 2. РАЗДЕЛЕНИЕ ДАННЫХ

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42
)

print("\n[2] ПОДГОТОВКА ДАННЫХ")
print(f"  Для обучения: {len(X_train)} банкнот (80%)")
print(f"  Для проверки: {len(X_test)} банкнот (20%)")
print("  Классы сохраняют исходные пропорции (stratify=y).")
print("  Масштабирование не требуется: все модели основаны на деревьях.")
print("  SMOTE не нужен: сильного дисбаланса классов нет.")

# ЗАДАНИЕ 3. ДЕРЕВЬЯ РЕШЕНИЙ

trees = {
    "Дерево Gini": DecisionTreeClassifier(
        criterion="gini", max_depth=3, random_state=42
    ),
    "Дерево Entropy": DecisionTreeClassifier(
        criterion="entropy", max_depth=3, random_state=42
    ),
    "Дерево без ограничения глубины": DecisionTreeClassifier(
        min_samples_leaf=10, random_state=42
    )
}

ensembles = {
    "Extra Trees": ExtraTreesClassifier(
        n_estimators=200, bootstrap=True, oob_score=True,
        random_state=42, n_jobs=-1
    ),
    "XGBoost": XGBClassifier(
        n_estimators=100, max_depth=3, learning_rate=0.1,
        eval_metric="logloss", random_state=42, n_jobs=1
    ),
    "CatBoost": CatBoostClassifier(
        iterations=100, depth=4, learning_rate=0.1,
        verbose=False, random_seed=42, thread_count=1,
        allow_writing_files=False
    )
}

models = {
    name: Pipeline([("model", model)])
    for name, model in {**trees, **ensembles}.items()
}

tree = models["Дерево Gini"]


# ЗАДАНИЕ 4. ОБУЧЕНИЕ И СРАВНЕНИЕ МОДЕЛЕЙ

cv_results = {}

# Пятикратная кросс-валидация только на обучающей выборке.
for name, model in ensembles.items():
    scores = cross_validate(
        Pipeline([("model", model)]),
        X_train,
        y_train,
        cv=5,
        scoring=["roc_auc", "f1", "recall"]
    )
    cv_results[name] = {
        "ROC-AUC": scores["test_roc_auc"].mean(),
        "F1": scores["test_f1"].mean(),
        "Recall": scores["test_recall"].mean()
    }

results = []
tree_results = []
reports = {}
matrices = {}

# Обучение и проверка всех шести моделей.
for name, model in models.items():
    model.fit(X_train, y_train)
    prediction = model.predict(X_test)
    probability = model.predict_proba(X_test)[:, 1]

    reports[name] = classification_report(
        y_test,
        prediction,
        labels=[0, 1],
        output_dict=True,
        zero_division=0
    )
    matrices[name] = confusion_matrix(y_test, prediction)

    accuracy = accuracy_score(y_test, prediction)
    precision = precision_score(y_test, prediction)
    recall = recall_score(y_test, prediction)
    f1 = f1_score(y_test, prediction)
    test_auc = roc_auc_score(y_test, probability)

    if name in trees:
        tree_results.append({
            "Модель": name,
            "Accuracy": accuracy,
            "Precision": precision,
            "Recall": recall,
            "F1": f1
        })

    oob_auc = None
    if name == "Extra Trees":
        oob_probability = model.named_steps[
            "model"
        ].oob_decision_function_[:, 1]
        valid = np.isfinite(oob_probability)
        oob_auc = roc_auc_score(
            y_train.iloc[valid], oob_probability[valid]
        )

    results.append({
        "Модель": name,
        "OOB ROC-AUC": oob_auc,
        "CV ROC-AUC": cv_results.get(name, {}).get("ROC-AUC"),
        "Test ROC-AUC": test_auc,
        "Test F1": f1,
        "Test Recall": recall
    })

# Визуализация дерева глубиной 3 из задания 3.
plt.figure(figsize=(14, 7))
plot_tree(
    tree.named_steps["model"],
    feature_names=list(X.columns),
    class_names=["Подлинная", "Поддельная"],
    filled=True,
    rounded=True
)
plt.title("Дерево решений Gini, глубина 3")
save_plot("04_дерево_решений.png")

print("\n[3] ДЕРЕВЬЯ РЕШЕНИЙ — СРАВНЕНИЕ")
print("  Accuracy — доля правильных прогнозов; F1 — баланс точности и полноты.")
print(pd.DataFrame(tree_results).round(3).to_string(index=False))

print("\n[4] ВСЕ МОДЕЛИ — СРАВНЕНИЕ")
print("  CV ROC-AUC — оценка по 5 частям обучающих данных.")
print("  Test F1 и Test Recall — качество поиска поддельных банкнот на тесте.")
print("  OOB рассчитывается только для Extra Trees; прочерк — не применяется.")
print(pd.DataFrame(results).round(3).fillna("—").to_string(index=False))

print("\n  КАЧЕСТВО ПО КЛАССАМ И ОШИБКИ")
print("  FP: подлинную банкноту приняли за подделку.")
print("  FN: поддельную банкноту приняли за подлинную (опасная ошибка).")
for name in models:
    report = reports[name]
    tn, fp, fn, tp = matrices[name].ravel()
    print(f"\n  {name}:")
    print(f"    Подлинные:  Precision {report['0']['precision']:.3f} | Recall {report['0']['recall']:.3f} | F1 {report['0']['f1-score']:.3f}")
    print(f"    Поддельные: Precision {report['1']['precision']:.3f} | Recall {report['1']['recall']:.3f} | F1 {report['1']['f1-score']:.3f}")
    print(f"    Ошибки: FP={fp}, FN={fn} | Верных ответов: {tn + tp} из {len(y_test)}")

ConfusionMatrixDisplay.from_estimator(
    tree, X_test, y_test,
    display_labels=["Подлинная", "Поддельная"],
    cmap="Blues"
)
plt.title("Матрица ошибок — дерево решений")
save_plot("05_матрица_дерева.png")


# ЗАДАНИЕ 5. ВАЖНОСТЬ ПРИЗНАКОВ И SHAP

best_name = max(ensembles, key=lambda name: cv_results[name]["ROC-AUC"])
best_model = models[best_name].named_steps["model"]

print("\n[5] ЛУЧШАЯ АНСАМБЛЕВАЯ МОДЕЛЬ И ВАЖНОСТЬ ПРИЗНАКОВ")
print("  Выбор по среднему CV ROC-AUC:", best_name)
tn, fp, fn, tp = matrices[best_name].ravel()
print(f"  Проверка на тесте: {tn + tp} верно из {len(y_test)} ({(tn + tp) / len(y_test):.1%})")
print(f"  Пропущено подделок (FN): {fn}; ложных тревог (FP): {fp}")

importance = pd.Series(
    best_model.feature_importances_,
    index=X.columns
).sort_values(ascending=True)

print("\n  Важность признаков (чем выше, тем больше вклад в прогноз):")
for feature, value in importance.sort_values(ascending=False).items():
    print(f"    {feature:<10} — {value:.1%}")

importance.plot(kind="barh", figsize=(7, 4))
plt.title("Важность признаков — " + best_name)
plt.xlabel("Важность")
save_plot("06_важность_признаков.png")

explainer = shap.TreeExplainer(best_model)
shap_values = explainer.shap_values(X_test)

if isinstance(shap_values, list):
    shap_values = shap_values[1]

shap_values = np.asarray(shap_values)
if shap_values.ndim == 3:
    shap_values = shap_values[:, :, 1]
if shap_values.shape[1] == X_test.shape[1] + 1:
    shap_values = shap_values[:, :-1]

shap.summary_plot(shap_values, X_test, show=False)
save_plot("07_SHAP.png")

ConfusionMatrixDisplay.from_estimator(
    models[best_name], X_test, y_test,
    display_labels=["Подлинная", "Поддельная"],
    cmap="Blues"
)
plt.title("Матрица ошибок — " + best_name)
save_plot("08_матрица_лучшей_модели.png")

print("\n" + "=" * 66)
print("  ЛАБОРАТОРНАЯ РАБОТА ВЫПОЛНЕНА")
print("  Графики сохранены в папке:", FIGURES)
print("=" * 66)
