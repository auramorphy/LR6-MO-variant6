"""Создание Word и презентации для ЛР6 по фактическим результатам программы."""

from pathlib import Path
import json
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pptx import Presentation
from pptx.util import Inches, Pt as PptPt
from pptx.dml.color import RGBColor as PptColor
from pptx.enum.shapes import MSO_SHAPE


QUESTIONS = [
 ('Что такое критерий Джини (Gini impurity) и информационный выигрыш (information gain)? Чем они отличаются?',
  'Джини показывает, насколько смешаны классы в узле. Информационный выигрыш показывает, насколько снизилась энтропия после разделения. Оба критерия помогают выбрать разбиение, но вычисляются по разным формулам.'),
 ('Почему дерево решений склонно к переобучению и как это видно на практике?',
  'Без ограничений дерево способно запомнить даже случайные детали обучающих данных. Тогда качество на обучении высокое, а на новых данных заметно ниже.'),
 ('Дерево решений не требует масштабирования признаков. Почему?',
  'В узлах дерево сравнивает значения одного признака с порогом. Масштаб признака не меняет порядок объектов и в нормальном случае не меняет качество разделения.'),
 ('Как интерпретировать визуализацию дерева? Что означают значения в листе?',
  'В узле показаны признак и порог, критерий неоднородности и число объектов. Лист содержит число объектов каждого класса и класс, который модель выбирает для предсказания.'),
 ('В чём принципиальная разница между Bagging и Boosting?',
  'Bagging обучает много моделей независимо и объединяет их ответы. Boosting строит модели последовательно, каждая новая дополняет ансамбль, уменьшая ошибки предыдущих.'),
 ('Почему Random Forest лучше одиночного дерева?',
  'Усреднение множества разных деревьев обычно снижает чувствительность к случайным изменениям обучающих данных и уменьшает переобучение.'),
 ('Что такое out-of-bag (OOB) оценка и зачем она нужна?',
  'OOB использует объекты, которые не попали в bootstrap-подвыборку конкретного дерева. По их прогнозам можно оценить качество ансамбля без выделения отдельной проверки.'),
 ('Чем XGBoost отличается от Gradient Boosting из sklearn?',
  'XGBoost — специализированная оптимизированная библиотека градиентного бустинга с дополнительной регуляризацией и настройками производительности. Оба метода последовательно обучают деревья.'),
 ('В чём идея Stacking? Чем он отличается от Voting?',
  'Stacking учит метамодель по предсказаниям базовых моделей. Voting объединяет их ответы простым голосованием или усреднением вероятностей, не обучая метамодель.'),
 ('Почему в soft Voting и Stacking базовые модели должны быть разнообразны?',
  'Если модели ошибаются по-разному, их объединение потенциально исправляет ошибки каждой по отдельности. Одинаковые модели обычно дают похожие прогнозы и меньший выигрыш.'),
 ('Почему данные нельзя коммитить в git-репозиторий? Назовите минимум три причины.',
  'Возможны лицензионные ограничения, персональные/конфиденциальные данные и слишком большие размеры файлов. По методичке для ЛР6 сохраняем только ссылку на официальный датасет.'),
 ('Почему train/test split нужно делать до предобработки?',
  'Иначе статистики тестовых объектов могут попасть в обучение и создать утечку данных. Поэтому медиану для заполнения пропусков обучаем только на тренировочной части внутри Pipeline.'),
 ('Как правильно применять SMOTE при дисбалансе классов?',
  'Только на тренировочных данных; при кросс-валидации — внутри каждого тренировочного фолда через imblearn.Pipeline. Применять SMOTE ко всему набору до разбиения нельзя.'),
 ('Что такое дисбаланс классов и почему accuracy — плохая метрика при дисбалансе?',
  'Дисбаланс означает, что одного класса существенно больше другого. При сильном дисбалансе модель может почти всегда выбирать большинство и получать высокую Accuracy, плохо находя редкий класс.'),
 ('Что показывает матрица ошибок? Как из неё получить precision и recall?',
  'Матрица ошибок показывает TP, TN, FP и FN. Для положительного класса Precision = TP/(TP+FP), Recall = TP/(TP+FN).'),
 ('Что такое утечка данных (data leakage)? Приведите пример из вашей работы.',
  'Это попадание информации из проверки/теста в процесс обучения. Например, заполнение пропусков медианой по всему набору до train/test split. В нашей программе это предотвращает Pipeline.'),
]


def fmt(value, digits=4):
    if value is None:
        return '—'
    if isinstance(value, (int,float)):
        return f'{value:.{digits}f}'
    return str(value)


def add_doc_table(doc, headers, rows):
    tab = doc.add_table(rows=1, cols=len(headers))
    tab.style='Table Grid'; tab.alignment=WD_TABLE_ALIGNMENT.CENTER
    for col, value in zip(tab.rows[0].cells, headers): col.text = value
    for row in rows:
        cells = tab.add_row().cells
        for cell, value in zip(cells,row): cell.text = str(value)
    for i, row in enumerate(tab.rows):
        for cell in row.cells:
            for par in cell.paragraphs:
                par.paragraph_format.first_line_indent=Cm(0)
                par.paragraph_format.space_after=Pt(0)
                par.paragraph_format.line_spacing=1.0
                for run in par.runs:
                    run.font.name='Times New Roman'; run.font.size=Pt(14)
                    if i==0: run.bold=True
    doc.add_paragraph('')
    return tab


def create_report(root, summary):
    doc=Document()
    sec=doc.sections[0]
    sec.top_margin=Cm(2); sec.bottom_margin=Cm(2)
    sec.left_margin=Cm(3); sec.right_margin=Cm(1.5)
    for nm in ['Normal','Title','Heading 1','Heading 2','Heading 3']:
        st=doc.styles[nm]
        st.font.name='Times New Roman'; st.font.size=Pt(16 if 'Heading' in nm or nm=='Title' else 14)
        st.font.color.rgb=RGBColor(0,0,0)
        fonts=st._element.get_or_add_rPr().get_or_add_rFonts()
        for prop in ['ascii','hAnsi','eastAsia','cs']: fonts.set(qn('w:'+prop),'Times New Roman')
    norm=doc.styles['Normal'].paragraph_format
    norm.first_line_indent=Cm(1.25); norm.line_spacing=1.5; norm.space_after=Pt(2)
    for nm in ['Heading 1','Heading 2','Heading 3']:
        doc.styles[nm].paragraph_format.space_before=Pt(12)
        doc.styles[nm].paragraph_format.space_after=Pt(6)

    def par(text, bold=False):
        p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
        r=p.add_run(text); r.bold=bold; return p
    def titletext(text,size=14,bold=False):
        p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent=Cm(0)
        r=p.add_run(text); r.font.size=Pt(size); r.bold=bold
    def fig(filename, caption):
        path=root/'figures'/filename
        if path.exists():
            doc.add_picture(str(path),width=Cm(15))
            p=doc.paragraphs[-1]; p.alignment=WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.first_line_indent=Cm(0)
            titletext(caption)
    def heading(text,level=1): doc.add_heading(text,level=level)

    titletext('МИНИСТЕРСТВО НАУКИ И ВЫСШЕГО ОБРАЗОВАНИЯ РОССИЙСКОЙ ФЕДЕРАЦИИ',14,True)
    titletext('ФГАОУ ВО «СЕВАСТОПОЛЬСКИЙ ГОСУДАРСТВЕННЫЙ УНИВЕРСИТЕТ»',14,True)
    titletext('Кафедра «Информационные технологии и системы»',14)
    for _ in range(2):doc.add_paragraph('')
    titletext('ОТЧЁТ',16,True)
    titletext('о выполнении лабораторной работы № 6',16,True)
    titletext('«Деревья решений и ансамблевые методы. Представление результатов аналитического проекта»',14)
    titletext('по дисциплине «Машинное обучение»',14)
    titletext('Вариант № 6',14,True)
    for _ in range(1):doc.add_paragraph('')
    p=doc.add_paragraph('Выполнил: студент группы ИИ/б-25-3-о\nФИО: __________________________\n\nПроверил: ______________________')
    p.alignment=WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.first_line_indent=Cm(0)
    for _ in range(1):doc.add_paragraph('')
    titletext('Севастополь, 2026')
    doc.add_page_break()

    heading('1 Цель работы')
    par('Изучить построение и визуализацию деревьев решений, методы Extra Trees, XGBoost и CatBoost, научиться оценивать качество классификации, анализировать признаки и представлять результаты в виде отчёта, презентации и проекта для GitHub.')
    heading('2 Индивидуальное задание')
    par('Вариант 6: Banknote Authentication. По признакам, извлечённым из изображения банкноты, определить подлинная она или поддельная. Обучить дерево решений и три ансамблевых модели: Extra Trees, XGBoost, CatBoost. Дополнительно сравнить Soft Voting. Использовать 5-кратную кросс-валидацию, ROC-AUC, F1, Recall, матрицу ошибок и SHAP.')
    heading('3 Краткие теоретические сведения')
    par('Дерево решений последовательно делит данные по правилам «признак ≤ порог». Критерий Джини и энтропия помогают выбирать разбиения. Максимальная глубина и минимальный размер листа ограничивают сложность дерева и уменьшают риск переобучения.')
    par('Extra Trees — ансамбль случайных деревьев, прогноз которых объединяется голосованием. В XGBoost и CatBoost деревья обучаются последовательно и исправляют ошибки текущего ансамбля. Soft Voting усредняет вероятности нескольких моделей. ROC-AUC оценивает качество ранжирования классов, F1 объединяет Precision и Recall.')
    heading('4 Ход работы')
    heading('4.1 Задание 0. Исходные данные',2)
    par('Используется открытый набор Banknote Authentication из UCI Machine Learning Repository. Он содержит 1372 наблюдения, четыре числовых признака — variance, skewness, curtosis и entropy — и целевую переменную class. Класс 0 соответствует подлинным банкнотам, класс 1 — поддельным. Пропущенных значений нет. Лицензия источника: CC BY 4.0.')
    n0=summary.get('class_counts',{}).get('0',762) if summary else 762
    n1=summary.get('class_counts',{}).get('1',610) if summary else 610
    add_doc_table(doc,['Характеристика','Значение'],[['Количество строк','1372'],['Количество признаков','4'],['Пропуски','0'],['Класс 0: подлинные',n0],['Класс 1: поддельные',n1]])
    heading('4.2 Задание 1. Разведочный анализ (EDA)',2)
    par('Исследовано распределение классов, построены диаграммы размаха всех четырёх числовых признаков и график связи variance и skewness с целевым классом. Для деревьев важно, какие пороговые значения признаков помогают отделять классы.')
    fig('01_классы.png','Рисунок 1 — Распределение классов')
    fig('02_признаки.png','Рисунок 2 — Признаки по классам')
    fig('03_связь_признаков.png','Рисунок 3 — Связь признаков с классами')
    heading('4.3 Задание 2. Предобработка и разбиение',2)
    train=summary.get('train',1097) if summary else 1097
    test=summary.get('test',275) if summary else 275
    par(f'Данные разделены на обучающую и тестовую части в соотношении 80/20 (train={train}, test={test}) с параметрами stratify=y и random_state=42. Предобработка включена в Pipeline: пропуски при необходимости заполняются медианой, вычисленной только на train. Масштабирование не требуется, так как используемые модели основаны на деревьях. Выраженного дисбаланса классов нет, поэтому SMOTE не использовался.')
    heading('4.4 Задание 3. Построение дерева решений',2)
    par('Обучены три варианта DecisionTreeClassifier: глубина 3 и критерий Gini, глубина 3 и критерий Entropy, а также дерево с min_samples_leaf=10. Качество сравнивалось по Accuracy, Recall, F1 и ROC-AUC. Малое дерево позволяет объяснить основные правила; более глубокое может сильнее подстраиваться под данные.')
    fig('04_дерево.png','Рисунок 4 — Дерево решений глубины 3')
    fig('05_матрица_дерева.png','Рисунок 5 — Матрица ошибок дерева решений')
    heading('4.5 Задание 4. Ансамблевые модели',2)
    par('По варианту обучены Extra Trees, XGBoost и CatBoost. Также создан Soft Voting из трёх моделей. Для всех моделей применена 5-кратная стратифицированная кросс-валидация на обучающих данных. После этого результаты один раз проверены на отложенной тестовой выборке. OOB ROC-AUC рассчитывается только для Extra Trees с bootstrap=True.')
    names=['Decision Tree (Gini, depth=3)','Extra Trees','XGBoost','CatBoost','Soft Voting']
    rows=[]
    for n in names:
        d=next((x for x in summary['metrics'] if x['Модель']==n),None) if summary else None
        rows.append([n,fmt(d['CV ROC-AUC']) if d else '—',fmt(d['OOB ROC-AUC']) if d else '—',fmt(d['Test F1']) if d else '—',fmt(d['Test Recall']) if d else '—'])
    add_doc_table(doc,['Модель','CV ROC-AUC','OOB ROC-AUC','Test F1','Test Recall'],rows)
    if summary:
        best=summary['best_model']
        item=next(x for x in summary['metrics'] if x['Модель']==best)
        cm=summary['confusions'][best]
        par(f'Лучшая отдельная ансамблевая модель по среднему CV ROC-AUC: {best}. Её итоговые показатели на test: Accuracy={fmt(item["Test Accuracy"])}, ROC-AUC={fmt(item["Test ROC-AUC"])}, F1={fmt(item["Test F1"])}, Recall={fmt(item["Test Recall"])}. Матрица ошибок (строки — истинный класс): {cm}.')
    else:
        par('Численные показатели и название лучшей модели рассчитываются программой по исходному набору данных и автоматически добавляются при запуске Python. Предварительные числа не подставлялись вместо результатов эксперимента.')
    fig('07_сравнение_моделей.png','Рисунок 6 — Сравнение моделей по F1')
    fig('06_матрица_лучшей_модели.png','Рисунок 7 — Матрица ошибок лучшей модели')
    heading('4.6 Задание 5. Важность признаков и SHAP',2)
    par('У лучшей ансамблевой модели извлечены feature_importances_, показывающие относительный вклад признаков в разбиения деревьев. Дополнительно через TreeExplainer построен график SHAP, позволяющий оценить вклад каждого признака в прогноз отдельных банкнот.')
    if summary:
        leaders=', '.join(x['Признак'] for x in summary['top_features'][:2])
        par('Наибольшая важность по результатам модели у признаков: '+leaders+'. Этот вывод можно сопоставить с диаграммами размаха и рассеяния в EDA.')
    fig('08_важность.png','Рисунок 8 — Важность признаков')
    fig('09_shap.png','Рисунок 9 — SHAP summary plot')
    heading('4.7 Задание 6. Представление результатов',2)
    par('Проект подготовлен для GitHub: исходный код, три Jupyter-ноутбука, README.md, requirements.txt, .gitignore и скрипт загрузки данных. По методичке исходный набор и результаты выполнения не публикуются в репозитории. Word-отчёт и презентация представляются отдельно.')
    heading('5 Вывод')
    if summary:
        best=summary['best_model']
        par('В ходе лабораторной работы построены дерево решений и три ансамблевых классификатора, а также Soft Voting. По среднему CV ROC-AUC лучшей отдельной ансамблевой моделью оказалась '+best+'. Сравнение на отложенной тестовой выборке и анализ важности признаков подтверждают практическую применимость методов для учебной бинарной классификации банкнот. При реальном использовании нужна дополнительная проверка на новых изображениях.')
    else:
        par('В ходе работы подготовлен полный программный эксперимент: загрузка данных, EDA, дерево решений, ансамбли, кросс-валидация, матрицы ошибок, важность признаков и SHAP. Фактические численные результаты будут внесены автоматически при выполнении кода на исходном наборе Banknote Authentication.')
    heading('6 Ответы на контрольные вопросы')
    for i,(q,a) in enumerate(QUESTIONS,1):
        p=doc.add_paragraph()
        p.paragraph_format.first_line_indent=Cm(0)
        p.add_run(f'{i}. {q}').bold=True
        par(a)
    heading('7 Использованные источники')
    par('1. Методические указания к лабораторной работе № 6 «Деревья решений и ансамблевые методы».')
    par('2. Banknote Authentication — UCI Machine Learning Repository: https://archive.ics.uci.edu/dataset/267/banknote+authentication (CC BY 4.0).')

    dest=root/'ЛР6_МО_вариант6_отчет.docx'
    doc.save(dest)
    return dest


def create_slides(root, summary):
    prs=Presentation(); prs.slide_width=Inches(13.333); prs.slide_height=Inches(7.5)
    navy=PptColor(34,61,83); blue=PptColor(63,128,169); gray=PptColor(78,88,98)
    WHITE=PptColor(255,255,255)
    def slide(title, bullet_lines=None, note=None, image=None):
        s=prs.slides.add_slide(prs.slide_layouts[6]); s.background.fill.solid();s.background.fill.fore_color.rgb=WHITE
        border=s.shapes.add_shape(MSO_SHAPE.RECTANGLE,0,0,prs.slide_width,Inches(.13))
        border.fill.solid();border.fill.fore_color.rgb=blue;border.line.fill.background()
        tb=s.shapes.add_textbox(Inches(.7),Inches(.4),Inches(11.9),Inches(.7))
        p=tb.text_frame.paragraphs[0]; p.text=title;p.font.name='Times New Roman';p.font.size=PptPt(30);p.font.bold=True;p.font.color.rgb=navy
        if image and (root/'figures'/image).exists():
            # Keep charts in image placeholders proportional, not stretched.
            img=root/'figures'/image
            from PIL import Image
            im=Image.open(img)
            box=(Inches(.75), Inches(1.38), Inches(11.85), Inches(5.45))
            width,height=im.size
            scale=min(box[2]/width,box[3]/height)
            w,h=int(width*scale),int(height*scale)
            left=int(box[0]+(box[2]-w)/2);top=int(box[1]+(box[3]-h)/2)
            s.shapes.add_picture(str(img),left,top,width=w,height=h)
        elif bullet_lines:
            box=s.shapes.add_textbox(Inches(.9),Inches(1.44),Inches(11.6),Inches(5.55))
            tf=box.text_frame;tf.word_wrap=True;tf.clear()
            for i,line in enumerate(bullet_lines):
                p=tf.paragraphs[0] if i==0 else tf.add_paragraph()
                p.text='• '+line; p.font.name='Times New Roman';p.font.size=PptPt(23)
                p.font.color.rgb=gray;p.space_after=PptPt(18)
        if note:
            n=s.shapes.add_textbox(Inches(.8),Inches(6.7), Inches(11.75), Inches(.28))
            p=n.text_frame.paragraphs[0];p.text=note;p.font.name='Times New Roman';p.font.size=PptPt(12);p.font.color.rgb=gray
        f=s.shapes.add_textbox(Inches(.8),Inches(7.12),Inches(10),Inches(.25))
        p=f.text_frame.paragraphs[0];p.text=f'Машинное обучение · ЛР6 · Вариант 6     {len(prs.slides)}/14'
        p.font.name='Times New Roman';p.font.size=PptPt(10);p.font.color.rgb=gray
        return s

    slide('Деревья решений и ансамблевые методы',[
        'Лабораторная работа № 6, вариант 6',
        'Banknote Authentication — подлинность банкнот',
        'Группа ИИ/б-25-3-о',
        'Участники и роли: ___________________________',
        'Ссылка на GitHub: ___________________________'])
    slide('Постановка задачи',[
        'По четырём характеристикам изображения определить класс банкноты.',
        'Класс 0 — подлинная; класс 1 — поддельная.',
        'Сравнить одно дерево и ансамбли Extra Trees, XGBoost, CatBoost.',
        'Метрики: ROC-AUC, F1, Recall, Accuracy и матрица ошибок.'])
    slide('Описание датасета',[
        'UCI Machine Learning Repository: Banknote Authentication (ID 267).',
        '1372 записи, 4 признака: variance, skewness, curtosis, entropy.',
        'Класс 0: 762; класс 1: 610; пропусков нет.',
        'Официальная лицензия набора: CC BY 4.0.'])
    slide('Первичный анализ: распределение',[
        '762 подлинных и 610 поддельных банкнот.',
        'Сильного дисбаланса классов нет.',
        'График 01_классы.png формируется кодом.'],image='01_классы.png')
    slide('EDA: связь признаков и классов',[
        'Диаграммы размаха показывают распределение признаков.',
        'Проверили зависимость variance и skewness от класса.',
        'Четыре числовых признака используются при обучении моделей.'],image='02_признаки.png')
    slide('Предобработка и разбиение',[
        '80% на обучение, 20% на тестирование (stratify=y).',
        'Пропуски при необходимости заполняются медианой внутри Pipeline.',
        'Стандартизация не требуется для деревьев решений.',
        'Кросс-валидация проводится только на тренировочных данных.',
        'SMOTE не нужен: сильного дисбаланса нет.'])
    slide('Дерево решений',[
        'Дерево глубины 3 легко визуализировать и объяснить.',
        'Сравниваем Gini и Entropy.',
        'Также проверяем дерево с min_samples_leaf=10.',
        'Глубокое дерево может переобучаться.'],image='04_дерево.png')
    if summary:
        names=['Decision Tree (Gini, depth=3)','Extra Trees','XGBoost','CatBoost','Soft Voting']
        lines=[]
        for name in names:
            d=next(x for x in summary['metrics'] if x['Модель']==name)
            lines.append(f'{name}: CV ROC-AUC {fmt(d["CV ROC-AUC"],3)}, Test F1 {fmt(d["Test F1"],3)}')
        slide('Ансамбли: сравнение качества',lines)
    else:
        slide('Ансамбли: сравнение качества',[
            'Extra Trees, XGBoost и CatBoost сравниваются по 5-кратной CV.',
            'Для Extra Trees дополнительно рассчитывается OOB ROC-AUC.',
            'Дерево используется как базовая модель.',
            'Полные реальные метрики автоматически добавляются после запуска.'])
    slide('Soft Voting: объединение моделей',[
        'Объединяем вероятности Extra Trees, XGBoost и CatBoost.',
        'Получаем единый прогноз из трёх моделей.',
        'Сравниваем качество ансамбля с каждой моделью отдельно.',
        'Soft Voting не заменяет модели варианта, а дополняет сравнение.'],image='07_сравнение_моделей.png')
    slide('Важность признаков',[
        'Извлекаем feature_importances_ лучшей ансамблевой модели.',
        'Сравниваем вклад variance, skewness, curtosis и entropy.',
        'С помощью SHAP исследуем влияние признаков на отдельные прогнозы.'],image='08_важность.png')
    if summary:
        cm=summary['confusions'][summary['best_model']]
        lines=[f'Лучшая модель по CV ROC-AUC: {summary["best_model"]}',
               f'TN={cm[0][0]}, FP={cm[0][1]}, FN={cm[1][0]}, TP={cm[1][1]}',
               'Матрица позволяет увидеть ложные тревоги и пропущенные подделки.']
    else:lines=['На рисунке число правильных и ошибочных предсказаний.',
                'TN/TP — верные ответы, FP/FN — ошибки.',
                'Актуальная матрица будет создана после запуска.']
    slide('Матрица ошибок лучшей модели',lines,image='06_матрица_лучшей_модели.png')
    slide('Практические выводы',[
        'По числовым признакам можно автоматизировать первичную проверку.',
        'Сравнение моделей помогает выбрать устойчивый классификатор.',
        'Recall класса 1 особенно важен, если опасны пропущенные подделки.',
        'Результаты подходят для учебного анализа, не заменяя экспертизу банкноты.'])
    slide('Ограничения и возможное развитие',[
        'Доступны только четыре статистических признака, а не изображения.',
        'Обучение проводится на одном сравнительно небольшом датасете.',
        'В дальнейшем нужны новые образцы, настройка параметров и проверка устойчивости.',
        'Оценивать модель нужно на независимых данных.'])
    if summary:
        best=summary['best_model'];d=next(x for x in summary['metrics'] if x['Модель']==best)
        fin=[f'Лучшая отдельная ансамблевая модель: {best}.',
             f'CV ROC-AUC: {fmt(d["CV ROC-AUC"],3)}; Test F1: {fmt(d["Test F1"],3)}.',
             'Получены метрики, матрица ошибок, важность признаков и SHAP.',
             'Исходный код и три Jupyter-ноутбука подготовлены для GitHub.']
    else:fin=['Реализованы Decision Tree, Extra Trees, XGBoost, CatBoost и Soft Voting.',
              'Подготовлены исходный код, notebook, графики и отчёт.',
              'При запуске на UCI данные и метрики заполняются автоматически.',
              'Ссылка на GitHub: ____________________']
    slide('Итоги работы',fin)
    target=root/'ЛР6_МО_вариант6_презентация.pptx'
    prs.save(target)
    return target


def update_readme(root,summary):
    filename=root/'README.md'
    if not filename.exists() or not summary: return
    content=filename.read_text(encoding='utf-8')
    if '<!-- BEGIN RESULTS -->' not in content:return
    lines=['| Модель | CV ROC-AUC | OOB ROC-AUC | Test ROC-AUC | Test F1 | Test Recall |',
           '|---|---:|---:|---:|---:|---:|']
    for row in summary['metrics']:
        lines.append('| '+ ' | '.join([row['Модель'],fmt(row['CV ROC-AUC']),fmt(row['OOB ROC-AUC']),fmt(row['Test ROC-AUC']),fmt(row['Test F1']),fmt(row['Test Recall'])])+' |')
    content=content.split('<!-- BEGIN RESULTS -->')[0]+'<!-- BEGIN RESULTS -->\n'+'\n'.join(lines)+'\n<!-- END RESULTS -->\n'+content.split('<!-- END RESULTS -->')[-1]
    filename.write_text(content,encoding='utf-8')


def create_documents(root,summary=None):
    root=Path(root)
    doc=create_report(root,summary)
    ppt=create_slides(root,summary)
    if summary:update_readme(root,summary)
    return doc,ppt


if __name__ == '__main__':
    root=Path(__file__).resolve().parents[1]
    source=root/'results'/'результаты.json'
    s=json.loads(source.read_text(encoding='utf-8')) if source.exists() else None
    a,b=create_documents(root,s)
    print('Отчёт:',a,'\nПрезентация:',b)
