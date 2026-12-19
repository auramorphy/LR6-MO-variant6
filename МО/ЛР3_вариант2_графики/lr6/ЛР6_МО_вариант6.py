"""ЛР6 по машинному обучению, вариант 6: подлинность банкнот.
Запуск: python ЛР6_МО_вариант6.py
Данные скачиваются из официального UCI при первом запуске.
"""

from pathlib import Path
from urllib.request import urlretrieve
import json
import warnings

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split, StratifiedKFold, cross_validate
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.tree import DecisionTreeClassifier, plot_tree
from sklearn.ensemble import ExtraTreesClassifier, VotingClassifier
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                             f1_score, roc_auc_score, classification_report,
                             confusion_matrix, ConfusionMatrixDisplay)
from xgboost import XGBClassifier
from catboost import CatBoostClassifier
from sklearn.base import ClassifierMixin, BaseEstimator


class CompatibleCatBoost(ClassifierMixin, CatBoostClassifier, BaseEstimator):
    """Обёртка для совместимости CatBoost с разными версиями scikit-learn."""
    pass


ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'
FIG = ROOT / 'figures'
RESULT = ROOT / 'results'
FEATURES = ['variance', 'skewness', 'curtosis', 'entropy']
LABELS = ['Подлинная', 'Поддельная']
UCI_URL = ('https://archive.ics.uci.edu/ml/machine-learning-databases/'
           '00267/data_banknote_authentication.txt')


def load_data():
    """Задание 0. Загрузка и проверка данных."""
    for folder in (DATA, FIG, RESULT):
        folder.mkdir(parents=True, exist_ok=True)
    csv_path = DATA / 'banknote_authentication.csv'
    txt_path = DATA / 'data_banknote_authentication.txt'
    if csv_path.exists():
        df = pd.read_csv(csv_path)
        if list(df.columns) != FEATURES + ['class']:
            # Также разрешён исходный CSV без строки заголовка.
            df = pd.read_csv(csv_path, header=None, names=FEATURES + ['class'])
    else:
        if not txt_path.exists():
            try:
                urlretrieve(UCI_URL, txt_path)
            except Exception as exc:
                raise RuntimeError(
                    'Не удалось скачать Banknote Authentication. '
                    'Проверьте интернет или положите исходный файл '
                    'data_banknote_authentication.txt в папку data. '
                    'Источник: ' + UCI_URL
                ) from exc
        df = pd.read_csv(txt_path, header=None, names=FEATURES + ['class'])
        df.to_csv(csv_path, index=False)
    if df.shape[1] != 5:
        raise ValueError('Ожидалось четыре признака и один столбец class.')
    for column in FEATURES + ['class']:
        df[column] = pd.to_numeric(df[column], errors='raise')
    df['class'] = df['class'].astype(int)
    if not set(df['class'].unique()).issubset({0, 1}):
        raise ValueError('В столбце class должны быть только 0 и 1.')
    if len(df) != 1372:
        warnings.warn('В источнике не 1372 строк — проверьте, правильный ли это файл.')
    return df


def save_plot(filename):
    plt.tight_layout()
    plt.savefig(FIG / filename, dpi=160, bbox_inches='tight')
    plt.close()


def make_eda(df):
    """Задание 1. Графики для разведочного анализа (EDA)."""
    counts = df['class'].value_counts().sort_index()
    plt.figure(figsize=(7, 4))
    bars = plt.bar(LABELS, [counts.get(0, 0), counts.get(1, 0)], color=['#3A83B7','#EAA44E'])
    plt.ylabel('Количество банкнот')
    plt.title('Распределение классов')
    for b in bars:
        plt.text(b.get_x()+b.get_width()/2, b.get_height()+5, str(int(b.get_height())), ha='center')
    save_plot('01_классы.png')

    fig, axes = plt.subplots(2, 2, figsize=(10, 7))
    for axis, feature in zip(axes.flat, FEATURES):
        vals = [df.loc[df['class'] == cl, feature] for cl in (0, 1)]
        axis.boxplot(vals, showfliers=True)
        axis.set_xticks([1, 2], LABELS)
        axis.set_title(feature)
        axis.set_ylabel('Значение')
        axis.grid(axis='y', alpha=.2)
    fig.suptitle('Распределение признаков по классам')
    save_plot('02_признаки.png')

    plt.figure(figsize=(7, 5))
    for label, color, name in [(0, '#3A83B7', 'Подлинная'),(1, '#EAA44E', 'Поддельная')]:
        part = df[df['class'] == label]
        plt.scatter(part['variance'], part['skewness'], s=14, alpha=.5, c=color, label=name)
    plt.xlabel('variance')
    plt.ylabel('skewness')
    plt.title('Связь двух признаков с классом')
    plt.legend()
    plt.grid(alpha=.2)
    save_plot('03_связь_признаков.png')


def pipeline(model):
    # Медиана рассчитывается только на train, без утечки в test.
    return Pipeline([('fill', SimpleImputer(strategy='median')), ('model', model)])


def metrics(model, X, y):
    pred = model.predict(X)
    proba = model.predict_proba(X)[:, 1]
    return {'Accuracy': float(accuracy_score(y, pred)),
            'Precision': float(precision_score(y, pred, zero_division=0)),
            'Recall': float(recall_score(y, pred, zero_division=0)),
            'F1': float(f1_score(y, pred, zero_division=0)),
            'ROC-AUC': float(roc_auc_score(y, proba))}


def models():
    """Модели согласно варианту 6 + Soft Voting для сравнения."""
    extra = lambda: ExtraTreesClassifier(n_estimators=180, bootstrap=True,
                  oob_score=True, max_features='sqrt', min_samples_leaf=1,
                  random_state=42, n_jobs=-1)
    xgb = lambda: XGBClassifier(n_estimators=180, max_depth=3,
                  learning_rate=.055, subsample=.9, colsample_bytree=.9,
                  objective='binary:logistic', eval_metric='logloss',
                  random_state=42, n_jobs=1)
    cat = lambda: CompatibleCatBoost(iterations=180, depth=4,
                  learning_rate=.055, loss_function='Logloss',
                  random_seed=42, verbose=False, thread_count=1)
    return {
        'Decision Tree (Gini, depth=3)': DecisionTreeClassifier(
            criterion='gini', max_depth=3, random_state=42),
        'Decision Tree (Entropy, depth=3)': DecisionTreeClassifier(
            criterion='entropy', max_depth=3, random_state=42),
        'Decision Tree (leaf=10)': DecisionTreeClassifier(
            min_samples_leaf=10, random_state=42),
        'Extra Trees': extra(),
        'XGBoost': xgb(),
        'CatBoost': cat(),
        'Soft Voting': VotingClassifier(
            estimators=[('extra', extra()),('xgb', xgb()),('cat', cat())],
            voting='soft'),
    }


def main():
    plt.rcParams['font.family'] = 'DejaVu Sans'
    df = load_data()
    print('========== ЛР6. ДЕРЕВЬЯ И АНСАМБЛИ. ВАРИАНТ 6 ==========')
    print('\nЗадание 0. Banknote Authentication')
    print('Размер таблицы:', df.shape)
    print('Признаки:', ', '.join(FEATURES))
    print('Типы:', df.dtypes.to_dict())
    print('Первые пять строк:\n', df.head().to_string(index=False))
    print('Пропуски:\n', df.isna().sum().to_string())
    print('Классы:', df['class'].value_counts().sort_index().to_dict())
    counts = df['class'].value_counts()
    imbalance = float(counts.min()/counts.max())
    print('Отношение меньшего класса к большему:', round(imbalance, 3))
    print('Дисбаланса более 3:1 нет, SMOTE и class_weight не нужны.')

    print('\nЗадание 1. Анализ признаков')
    make_eda(df)
    print('Сохранены 3 графика EDA.')

    X, y = df[FEATURES], df['class']
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=.2, stratify=y, random_state=42)
    print('\nЗадание 2. Разделение и предобработка')
    print('Train:', len(X_train), '| Test:', len(X_test))
    print('Обработка пропусков внутри Pipeline, без масштабирования.')

    # Оценка качества при выборе модели — только на обучающей части.
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    scoring = {
        'roc_auc': lambda est, xx, yy: roc_auc_score(yy, est.predict_proba(xx)[:, 1]),
        'f1': lambda est, xx, yy: f1_score(yy, est.predict(xx), zero_division=0),
        'recall': lambda est, xx, yy: recall_score(yy, est.predict(xx), zero_division=0)
    }
    fitted = {}
    scores = []
    reports = {}
    confusions = {}
    print('\nЗадание 3. Деревья решений')
    for name, algorithm in models().items():
        pipe = pipeline(algorithm)
        cv_result = cross_validate(pipe, X_train, y_train, cv=cv, scoring=scoring,
                                   n_jobs=1, error_score='raise')
        cv_auc = float(cv_result['test_roc_auc'].mean())
        cv_f1 = float(cv_result['test_f1'].mean())
        cv_recall = float(cv_result['test_recall'].mean())
        pipe.fit(X_train, y_train)
        fitted[name] = pipe
        test = metrics(pipe, X_test, y_test)
        cm = confusion_matrix(y_test, pipe.predict(X_test), labels=[0,1])
        confusions[name] = cm.tolist()
        report = classification_report(y_test, pipe.predict(X_test),
                                       labels=[0,1], target_names=LABELS,
                                       zero_division=0)
        reports[name] = report
        oob_auc = None
        if name == 'Extra Trees':
            oob_proba = pipe.named_steps['model'].oob_decision_function_[:, 1]
            valid = np.isfinite(oob_proba)
            if valid.any():
                oob_auc = float(roc_auc_score(y_train.to_numpy()[valid], oob_proba[valid]))
        scores.append({'Модель':name, 'CV ROC-AUC': cv_auc,
                       'CV F1':cv_f1,'CV Recall':cv_recall,
                       'OOB ROC-AUC':oob_auc,
                       'Test ROC-AUC':test['ROC-AUC'],
                       'Test F1':test['F1'],'Test Recall':test['Recall'],
                       'Test Accuracy':test['Accuracy'],
                       'Test Precision':test['Precision']})

    table = pd.DataFrame(scores)
    tree_table = table[table['Модель'].str.startswith('Decision Tree')].copy()
    ensemble_table = table[~table['Модель'].str.startswith('Decision Tree')].copy()
    tree_table.to_csv(RESULT / '03_деревья.csv', index=False)
    table.to_csv(RESULT / '04_все_модели.csv', index=False)
    with open(RESULT / '04_classification_report.txt', 'w', encoding='utf-8') as f:
        for name, rep in reports.items():
            f.write('\n' + name + '\n' + rep + '\n')

    print(tree_table[['Модель','Test Accuracy','Test F1','Test Recall']].round(4).to_string(index=False))
    fig, ax = plt.subplots(figsize=(13, 7))
    plot_tree(fitted['Decision Tree (Gini, depth=3)'].named_steps['model'],
              feature_names=FEATURES, class_names=LABELS,
              filled=True, rounded=True, fontsize=9, ax=ax)
    plt.title('Дерево решений, глубина 3, Gini')
    save_plot('04_дерево.png')

    for name, filename in [('Decision Tree (Gini, depth=3)', '05_матрица_дерева.png')]:
        cm = np.asarray(confusions[name]); fig, ax = plt.subplots(figsize=(6, 5))
        ConfusionMatrixDisplay(cm, display_labels=LABELS).plot(cmap='Blues', ax=ax, colorbar=False)
        ax.set_title('Матрица ошибок: ' + name)
        save_plot(filename)

    print('\nЗадание 4. Ансамблевые модели')
    print(ensemble_table[['Модель','OOB ROC-AUC','CV ROC-AUC','Test ROC-AUC','Test F1','Test Recall']].round(4).to_string(index=False, na_rep='—'))
    best_name = max(['Extra Trees','XGBoost','CatBoost'],
                    key=lambda key: table.loc[table['Модель']==key, 'CV ROC-AUC'].iloc[0])
    print('Лучшая отдельная ансамблевая модель по CV ROC-AUC:', best_name)
    cm = np.asarray(confusions[best_name]); fig, ax = plt.subplots(figsize=(6, 5))
    ConfusionMatrixDisplay(cm, display_labels=LABELS).plot(cmap='Blues', ax=ax, colorbar=False)
    ax.set_title('Матрица ошибок: ' + best_name)
    save_plot('06_матрица_лучшей_модели.png')
    sel = table[table['Модель'].isin(['Decision Tree (Gini, depth=3)',
                'Extra Trees', 'XGBoost', 'CatBoost','Soft Voting'])]
    plt.figure(figsize=(8, 4.7))
    plt.barh(sel['Модель'][::-1], sel['Test F1'][::-1], color='#427AA1')
    plt.xlim(0, 1.05); plt.xlabel('F1 на тестовой выборке')
    plt.title('Сравнение моделей')
    save_plot('07_сравнение_моделей.png')

    print('\nЗадание 5. Важность признаков и SHAP')
    best = fitted[best_name].named_steps['model']
    importance = pd.DataFrame({'Признак': FEATURES,
                               'Важность':best.feature_importances_}).sort_values('Важность')
    importance.to_csv(RESULT / '05_важность.csv', index=False)
    plt.figure(figsize=(7, 4))
    plt.barh(importance['Признак'], importance['Важность'], color='#427AA1')
    plt.title('Важность признаков: ' + best_name)
    plt.xlabel('Важность')
    save_plot('08_важность.png')
    print(importance.sort_values('Важность', ascending=False).round(4).to_string(index=False))

    shap_status = 'недоступен'
    try:
        import shap
        explainer = shap.TreeExplainer(best)
        shap_values = explainer.shap_values(X_test)
        if isinstance(shap_values, list):
            shap_values = shap_values[1]
        shap_values = np.asarray(shap_values)
        if shap_values.ndim == 3:
            shap_values = shap_values[:, :, 1]
        if shap_values.ndim != 2 or shap_values.shape[1] != len(FEATURES):
            raise RuntimeError('Неожиданный формат SHAP: ' + str(shap_values.shape))
        shap.summary_plot(shap_values, X_test, show=False)
        save_plot('09_shap.png')
        shap_status = 'построен'
    except Exception as exc:
        shap_status = 'не удалось построить: ' + str(exc)
    print('SHAP:', shap_status)

    # Сводка для формирования Word и презентации без ручного копирования цифр.
    summary = {
        'dataset': 'Banknote Authentication',
        'source': 'https://archive.ics.uci.edu/dataset/267/banknote+authentication',
        'n_rows':len(df), 'class_counts':{str(k):int(v) for k,v in counts.items()},
        'imbalance':imbalance,
        'train':len(X_train), 'test':len(X_test),
        'metrics':scores, 'confusions':confusions,
        'best_model':best_name,
        'top_features':importance.sort_values('Важность',ascending=False).to_dict('records'),
        'shap':shap_status,
    }
    (RESULT / 'результаты.json').write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding='utf-8')

    try:
        from src.create_docs import create_documents
        report, slides = create_documents(ROOT, summary)
        print('\nЗадание 6. Отчёт:', report.name, '| Презентация:', slides.name)
    except ImportError:
        print('Для автоматического Word и PPTX используй полный комплект из ZIP.')

    print('\nГотово. Графики: figures | Метрики: results')
    return summary


if __name__ == '__main__':
    main()
