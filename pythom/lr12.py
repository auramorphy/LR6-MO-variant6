
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import altair as alt

base_dir = Path(__file__).resolve().parent
output_dir = base_dir / "ЛР12_графики"
output_dir.mkdir(exist_ok=True)

sns.set_theme(style="whitegrid")
alt.data_transformers.disable_max_rows()

try:
    from vega_datasets import data
    df = data.barley()
    data_source = "vega_datasets"
except Exception:
    data_path = base_dir / "barley.json"
    if not data_path.exists():
        raise FileNotFoundError("Положите barley.json рядом с файлом программы.")
    df = pd.read_json(data_path)
    data_source = "barley.json"

print("Источник данных:", data_source)
print("Размерность:", df.shape)
print()
df.info()
print()
print("Пропуски:")
print(df.isnull().sum())
print()
print("Статистическое описание:")
print(df.describe().round(2))

for column in df.select_dtypes(include="number").columns:
    if df[column].isnull().any():
        df[column] = df[column].fillna(df[column].median())

for column in df.select_dtypes(exclude="number").columns:
    if df[column].isnull().any():
        df[column] = df[column].fillna(df[column].mode().iloc[0])

# задание 1 - сравнение средней урожайности по сортам
by_variety = df.groupby("variety")["yield"].agg(
    mean="mean",
    count="count"
).sort_values("mean", ascending=False)

print("\nСРЕДНЯЯ УРОЖАЙНОСТЬ ПО СОРТАМ")
print(by_variety.round(2).to_string())
print("\nТОП-3 СОРТА")
print(by_variety.head(3).round(2).to_string())
print("\nАУТСАЙДЕРЫ")
print(by_variety.tail(3).round(2).to_string())

counts = by_variety["count"]

plt.figure(figsize=(8, 5))
plt.hist(counts, bins=np.arange(counts.min() - 0.5, counts.max() + 1.5, 1), edgecolor="black")
plt.title("Количество наблюдений по сортам — Matplotlib")
plt.xlabel("Количество наблюдений на сорт")
plt.ylabel("Количество сортов")
plt.tight_layout()
plt.savefig(output_dir / "histogram_matplotlib.png", dpi=300)
plt.close()

plt.figure(figsize=(8, 5))
sns.histplot(counts, bins=np.arange(counts.min() - 0.5, counts.max() + 1.5, 1),
             color=sns.color_palette()[0])
plt.title("Количество наблюдений по сортам — Seaborn")
plt.xlabel("Количество наблюдений на сорт")
plt.ylabel("Количество сортов")
plt.tight_layout()
plt.savefig(output_dir / "histogram_seaborn.png", dpi=300)
plt.close()

histogram_altair = alt.Chart(counts.rename("count").reset_index()).mark_bar().encode(
    x=alt.X("count:Q", bin=alt.Bin(step=1), title="Количество наблюдений на сорт"),
    y=alt.Y("count():Q", title="Количество сортов"),
    tooltip=[alt.Tooltip("count():Q", title="Количество сортов")]
).properties(title="Количество наблюдений по сортам — Altair").interactive()
histogram_altair.save(output_dir / "histogram_altair.html")

# задание 2 - оценка стабильности сортов
stability = df.groupby("variety")["yield"].agg(mean="mean", std="std")
stability["CV"] = stability["std"] / stability["mean"]
stability = stability.sort_values("CV")

print("\nСТАБИЛЬНОСТЬ СОРТОВ")
print(stability.round(3).to_string())
print("\nСамый стабильный сорт:", stability.index[0])
print("Самый изменчивый сорт:", stability.index[-1])

site_stability = df.groupby(["variety", "site"])["yield"].agg(mean="mean", std="std")
site_stability["CV"] = site_stability["std"] / site_stability["mean"]
heat = site_stability["CV"].unstack("site")

plt.figure(figsize=(10, 6))
plt.imshow(heat, aspect="auto")
plt.xticks(range(len(heat.columns)), heat.columns, rotation=35, ha="right")
plt.yticks(range(len(heat.index)), heat.index)
plt.colorbar(label="Коэффициент вариации")
plt.title("Тепловая карта стабильности сортов — Matplotlib")
plt.tight_layout()
plt.savefig(output_dir / "heatmap_matplotlib.png", dpi=300)
plt.close()

plt.figure(figsize=(10, 6))
sns.heatmap(heat, annot=True, fmt=".2f")
plt.title("Тепловая карта стабильности сортов — Seaborn")
plt.xlabel("Место выращивания")
plt.ylabel("Сорт")
plt.tight_layout()
plt.savefig(output_dir / "heatmap_seaborn.png", dpi=300)
plt.close()

heat_long = heat.reset_index().melt(
    id_vars="variety", var_name="site", value_name="CV"
)
heatmap_altair = alt.Chart(heat_long).mark_rect().encode(
    x=alt.X("site:N", title="Место выращивания"),
    y=alt.Y("variety:N", title="Сорт"),
    color=alt.Color("CV:Q", title="CV"),
    tooltip=["variety:N", "site:N", alt.Tooltip("CV:Q", format=".3f")]
).properties(title="Тепловая карта стабильности сортов — Altair").interactive()
heatmap_altair.save(output_dir / "heatmap_altair.html")

scatter_data = stability.reset_index()

plt.figure(figsize=(8, 5))
plt.scatter(scatter_data["mean"], scatter_data["CV"])
for _, row in scatter_data.iterrows():
    plt.annotate(row["variety"], (row["mean"], row["CV"]), fontsize=8)
plt.title("Средняя урожайность и коэффициент вариации — Matplotlib")
plt.xlabel("Средняя урожайность")
plt.ylabel("Коэффициент вариации")
plt.tight_layout()
plt.savefig(output_dir / "scatter_matplotlib.png", dpi=300)
plt.close()

plt.figure(figsize=(8, 5))
sns.scatterplot(data=scatter_data, x="mean", y="CV", hue="variety", s=80)
plt.title("Средняя урожайность и коэффициент вариации — Seaborn")
plt.xlabel("Средняя урожайность")
plt.ylabel("Коэффициент вариации")
plt.tight_layout()
plt.savefig(output_dir / "scatter_seaborn.png", dpi=300)
plt.close()

scatter_altair = alt.Chart(scatter_data).mark_circle(size=100).encode(
    x=alt.X("mean:Q", title="Средняя урожайность"),
    y=alt.Y("CV:Q", title="Коэффициент вариации"),
    color=alt.Color("variety:N", title="Сорт"),
    tooltip=["variety:N", alt.Tooltip("mean:Q", format=".2f"), alt.Tooltip("CV:Q", format=".3f")]
).properties(title="Средняя урожайность и CV — Altair").interactive()
scatter_altair.save(output_dir / "scatter_altair.html")

site_share = df.groupby("site")["yield"].sum().rename("total_yield").reset_index()
site_share["share"] = site_share["total_yield"] / site_share["total_yield"].sum() * 100

plt.figure(figsize=(8, 6))
plt.pie(site_share["total_yield"], labels=site_share["site"], autopct="%1.1f%%", startangle=90)
plt.title("Доля суммарной урожайности по местам — Matplotlib")
plt.tight_layout()
plt.savefig(output_dir / "pie_matplotlib.png", dpi=300)
plt.close()

plt.figure(figsize=(8, 6))
plt.pie(
    site_share["total_yield"],
    labels=site_share["site"],
    autopct="%1.1f%%",
    startangle=90,
    colors=sns.color_palette(n_colors=len(site_share))
)
plt.title("Доля суммарной урожайности по местам — Seaborn")
plt.tight_layout()
plt.savefig(output_dir / "pie_seaborn.png", dpi=300)
plt.close()

pie_altair = alt.Chart(site_share).mark_arc().encode(
    theta=alt.Theta("total_yield:Q", title="Суммарная урожайность"),
    color=alt.Color("site:N", title="Место"),
    tooltip=["site:N", alt.Tooltip("total_yield:Q", format=".2f"), alt.Tooltip("share:Q", format=".1f")]
).properties(title="Доля суммарной урожайности по местам — Altair")
pie_altair.save(output_dir / "pie_altair.html")

# задание 3 - поиск сортов выше среднего минимум в трех местах
site_year_average = df.groupby(["site", "year"])["yield"].transform("mean")
checked = df.assign(above_average=df["yield"] > site_year_average)
steady_by_site = checked.groupby(["variety", "site"])["above_average"].all().reset_index()

site_counts = (
    steady_by_site.groupby("variety")["above_average"]
    .sum()
    .astype(int)
    .rename("site_count")
    .sort_values(ascending=False)
)
qualified = site_counts[site_counts >= 3].sort_values(ascending=False)

print("\nСОРТА ВЫШЕ СРЕДНЕГО МИНИМУМ В ТРЕХ МЕСТАХ")
print(qualified.to_string())
print("Количество подходящих сортов:", len(qualified))

qualified_data = qualified.rename("site_count").reset_index()

plt.figure(figsize=(8, 5))
plt.plot(qualified_data["variety"], qualified_data["site_count"], marker="o")
plt.title("Количество мест с урожайностью выше среднего — Matplotlib")
plt.xlabel("Сорт")
plt.ylabel("Количество мест")
plt.tight_layout()
plt.savefig(output_dir / "line_matplotlib.png", dpi=300)
plt.close()

plt.figure(figsize=(8, 5))
sns.lineplot(data=qualified_data, x="variety", y="site_count", marker="o")
plt.title("Количество мест с урожайностью выше среднего — Seaborn")
plt.xlabel("Сорт")
plt.ylabel("Количество мест")
plt.tight_layout()
plt.savefig(output_dir / "line_seaborn.png", dpi=300)
plt.close()

line_altair = alt.Chart(qualified_data).mark_line(point=True).encode(
    x=alt.X("variety:N", title="Сорт"),
    y=alt.Y("site_count:Q", title="Количество мест"),
    tooltip=["variety:N", "site_count:Q"]
).properties(title="Количество мест с урожайностью выше среднего — Altair").interactive()
line_altair.save(output_dir / "line_altair.html")

# задание 4 - динамика урожайности сортов по годам
dynamics = df.pivot_table(
    index="variety", columns="year", values="yield", aggfunc="mean"
)
dynamics["change"] = dynamics[1932] - dynamics[1931]
dynamics["change_pct"] = dynamics["change"] / dynamics[1931] * 100
dynamics = dynamics.sort_values("change_pct")

print("\nДИНАМИКА УРОЖАЙНОСТИ ПО ГОДАМ")
print(dynamics.round(2).to_string())
if (dynamics["change"] > 0).any():
    print("Есть сорта с ростом урожайности.")
else:
    print("У всех сортов урожайность в 1932 году снизилась.")
print("\nВыраженное снижение более чем на 20%:")
print(dynamics[dynamics["change_pct"] <= -20][["change", "change_pct"]].round(2).to_string())

variety_order = df.groupby("variety")["yield"].mean().sort_values(ascending=False).index.tolist()
bar_data = dynamics.reset_index().melt(
    id_vars="variety", value_vars=[1931, 1932],
    var_name="year", value_name="mean_yield"
)

x = np.arange(len(variety_order))
width = 0.36
values_1931 = dynamics.loc[variety_order, 1931].values
values_1932 = dynamics.loc[variety_order, 1932].values
plt.figure(figsize=(12, 6))
plt.bar(x - width / 2, values_1931, width, label="1931")
plt.bar(x + width / 2, values_1932, width, label="1932")
plt.xticks(x, variety_order, rotation=35, ha="right")
plt.title("Средняя урожайность сортов по годам — Matplotlib")
plt.xlabel("Сорт")
plt.ylabel("Средняя урожайность")
plt.legend()
plt.tight_layout()
plt.savefig(output_dir / "bar_matplotlib.png", dpi=300)
plt.close()

plt.figure(figsize=(12, 6))
sns.barplot(data=bar_data, x="variety", y="mean_yield", hue="year", order=variety_order)
plt.title("Средняя урожайность сортов по годам — Seaborn")
plt.xlabel("Сорт")
plt.ylabel("Средняя урожайность")
plt.xticks(rotation=35, ha="right")
plt.tight_layout()
plt.savefig(output_dir / "bar_seaborn.png", dpi=300)
plt.close()

bar_altair = alt.Chart(bar_data).mark_bar().encode(
    x=alt.X("variety:N", title="Сорт", sort=variety_order),
    y=alt.Y("mean_yield:Q", title="Средняя урожайность"),
    color=alt.Color("year:N", title="Год"),
    xOffset="year:N",
    tooltip=["variety:N", "year:N", alt.Tooltip("mean_yield:Q", format=".2f")]
).properties(title="Средняя урожайность сортов по годам — Altair").interactive()
bar_altair.save(output_dir / "bar_altair.html")

# задание 5 - определение лучшего года для каждого места
by_site_year = df.groupby(["site", "year"])["yield"].mean().unstack()
by_site_year["best_year"] = by_site_year[[1931, 1932]].idxmax(axis=1)
by_site_year["best_yield"] = [
    by_site_year.loc[site, year]
    for site, year in zip(by_site_year.index, by_site_year["best_year"])
]
best_year_data = by_site_year.reset_index()[["site", "best_year", "best_yield"]]

print("\nЛУЧШИЙ ГОД ДЛЯ КАЖДОГО МЕСТА")
print(best_year_data.round(2).to_string(index=False))
print("\nКоличество мест по лучшему году:")
print(best_year_data["best_year"].value_counts().sort_index().to_string())

plt.figure(figsize=(10, 5))
plt.bar(best_year_data["site"], best_year_data["best_yield"])
plt.title("Урожайность в лучшем году для каждого места — Matplotlib")
plt.xlabel("Место выращивания")
plt.ylabel("Урожайность")
plt.xticks(rotation=35, ha="right")
plt.tight_layout()
plt.savefig(output_dir / "best_year_matplotlib.png", dpi=300)
plt.close()

plt.figure(figsize=(10, 5))
sns.barplot(data=best_year_data, x="site", y="best_yield", hue="best_year")
plt.title("Урожайность в лучшем году для каждого места — Seaborn")
plt.xlabel("Место выращивания")
plt.ylabel("Урожайность")
plt.xticks(rotation=35, ha="right")
plt.tight_layout()
plt.savefig(output_dir / "best_year_seaborn.png", dpi=300)
plt.close()

best_year_altair = alt.Chart(best_year_data).mark_bar().encode(
    x=alt.X("site:N", title="Место выращивания"),
    y=alt.Y("best_yield:Q", title="Средняя урожайность в лучшем году"),
    color=alt.Color("best_year:N", title="Лучший год"),
    tooltip=["site:N", "best_year:N", alt.Tooltip("best_yield:Q", format=".2f")]
).properties(title="Лучший год для каждого места — Altair").interactive()
best_year_altair.save(output_dir / "best_year_altair.html")

print("\nВсе диаграммы сохранены в папке:", output_dir)
print("Интерактивные диаграммы Altair сохранены в формате HTML.")
