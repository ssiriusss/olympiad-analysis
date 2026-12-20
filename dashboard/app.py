import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import os
import zipfile
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

FONT_PATH = "fonts/arial.ttf"

pdfmetrics.registerFont(
    TTFont("Arial", FONT_PATH)
)

def generate_region_report(region_name, region_df, tasks_df):

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "RussianTitle",
        parent=styles["Title"],
        fontName="Arial",
        fontSize=18,
        alignment=TA_CENTER,
        spaceAfter=20
    )

    normal_style = ParagraphStyle(
        "RussianNormal",
        parent=styles["Normal"],
        fontName="Arial",
        fontSize=10,
        leading=15
    )

    elements = []

    # Заголовок
    elements.append(
        Paragraph(
            f"Отчёт по результатам олимпиады: {region_name}",
            title_style
        )
    )

    elements.append(Spacer(1, 15))

    # Основные показатели
    participants = len(region_df)
    average_score = region_df["total_score"].mean()
    accuracy = region_df["accuracy_rate процент решаемости заданий"].mean()
    average_time = region_df["average_task_time ср.время решения заданий"].mean()

    elements.append(
        Paragraph("<b>Основные показатели региона</b>", normal_style)
    )

    metrics_data = [
        ["Показатель", "Значение"],
        ["Количество участников", str(participants)],
        ["Средний балл", f"{average_score:.2f}"],
        ["Средняя решаемость", f"{accuracy:.2f}%"],
        ["Среднее время выполнения задания", f"{average_time:.2f} сек."]
    ]

    metrics_table = Table(metrics_data, colWidths=[280, 180])

    metrics_table.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), "Arial"),
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightblue),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 7),
    ]))

    elements.append(Spacer(1, 10))
    elements.append(metrics_table)
    elements.append(Spacer(1, 20))

    # Анализ заданий
    elements.append(
        Paragraph("<b>Анализ сложности заданий</b>", normal_style)
    )

    task_data = [
        ["Задание", "Правильные ответы, %", "Среднее время, сек."]
    ]

    for _, row in tasks_df.iterrows():
        task_data.append([
            str(int(row["Задание"])),
            f'{row["Доля правильных ответов, %"]:.2f}',
            f'{row["Среднее время, сек"]:.2f}'
        ])

    task_table = Table(
        task_data,
        colWidths=[80, 190, 190],
        repeatRows=1
    )

    task_table.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), "Arial"),
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightblue),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))

    elements.append(task_table)
    elements.append(Spacer(1, 20))

    # Автоматические выводы
    hardest_task = tasks_df.loc[
        tasks_df["Доля правильных ответов, %"].idxmin()
    ]

    longest_task = tasks_df.loc[
        tasks_df["Среднее время, сек"].idxmax()
    ]

    elements.append(
        Paragraph("<b>Основные выводы</b>", normal_style)
    )

    elements.append(
        Paragraph(
            f'Наиболее сложное задание — № {int(hardest_task["Задание"])}: '
            f'{hardest_task["Доля правильных ответов, %"]:.2f}% '
            'правильных ответов.',
            normal_style
        )
    )

    elements.append(
        Paragraph(
            f'Наибольшее среднее время выполнения — у задания '
            f'№ {int(longest_task["Задание"])}: '
            f'{longest_task["Среднее время, сек"]:.2f} секунд.',
            normal_style
        )
    )

    doc.build(elements)

    buffer.seek(0)

    return buffer.getvalue()

# Настройки страницы
st.set_page_config(
    page_title="Аналитика олимпиады",
    page_icon="📊",
    layout="wide"
)

# Заголовок
st.title("Анализ результатов школьной олимпиады")
st.write("Интерактивная аналитическая панель")

# Путь к Excel-файлу
DATA_PATH = "data"

files = [
    f for f in os.listdir(DATA_PATH)
    if f.endswith((".xlsx", ".xls"))
]

if not files:
    st.error("Excel-файл не найден в папке data.")
    st.stop()

excel_file = os.path.join(DATA_PATH, files[0])

# Загрузка данных
df = pd.read_excel(
    excel_file,
    sheet_name="olympiad_results"
)

# Проверка данных
st.success("Данные успешно загружены!")

st.write("Количество записей:", len(df))
st.write("Количество столбцов:", len(df.columns))


# Выбор региона
st.header("Региональный анализ")

regions = sorted(df["region"].dropna().unique())

selected_region = st.selectbox(
    "Выберите регион:",
    regions
)

# Данные выбранного региона
region_df = df[df["region"] == selected_region].copy()

st.subheader(f"Результаты региона: {selected_region}")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Участники", len(region_df))

col2.metric(
    "Средний балл",
    round(region_df["total_score"].mean(), 2)
)

col3.metric(
    "Средняя решаемость",
    f'{region_df["accuracy_rate процент решаемости заданий"].mean():.2f}%'
)

col4.metric(
    "Среднее время",
    f'{region_df["average_task_time ср.время решения заданий"].mean():.2f} сек.'
)

# Анализ заданий выбранного региона

st.header("Анализ сложности заданий")

task_results = []

for i in range(1, 13):
    correct_col = f"Task_{i}_correct"
    time_col = f"Task_{i}_time_spent"

    task_results.append({
        "Задание": i,
        "Доля правильных ответов, %":
            region_df[correct_col].mean() * 100,
        "Среднее время, сек":
            region_df[time_col].mean()
    })

tasks_df = pd.DataFrame(task_results)

st.dataframe(
    tasks_df.round(2),
    use_container_width=True
)

st.subheader("Доля правильных ответов по заданиям")

fig, ax = plt.subplots(figsize=(10, 5))

ax.bar(
    tasks_df["Задание"],
    tasks_df["Доля правильных ответов, %"]
)

ax.set_xlabel("Номер задания")
ax.set_ylabel("Правильные ответы, %")
ax.set_xticks(range(1, 13))
ax.grid(axis="y", alpha=0.3)

plt.tight_layout()
st.pyplot(fig)
plt.close(fig)

st.subheader("Среднее время выполнения заданий")

fig, ax = plt.subplots(figsize=(10, 5))

ax.bar(
    tasks_df["Задание"],
    tasks_df["Среднее время, сек"]
)

ax.set_xlabel("Номер задания")
ax.set_ylabel("Среднее время, секунд")
ax.set_xticks(range(1, 13))
ax.grid(axis="y", alpha=0.3)

plt.tight_layout()
st.pyplot(fig)
plt.close(fig)

# Генерация PDF-отчёта

st.header("PDF-отчёт по региону")

if st.button("Сформировать PDF-отчёт"):

    pdf_file = generate_region_report(
        selected_region,
        region_df,
        tasks_df
    )

    st.download_button(
        label="Скачать PDF-отчёт",
        data=pdf_file,
        file_name=f"Отчёт_{selected_region}.pdf",
        mime="application/pdf"
    )


# Пакетная генерация отчётов

st.header("Отчёты по всем регионам")

if st.button("Сформировать отчёты для всех регионов"):

    zip_buffer = BytesIO()

    with zipfile.ZipFile(
        zip_buffer,
        "w",
        zipfile.ZIP_DEFLATED
    ) as zip_file:

        for region in sorted(df["region"].dropna().unique()):

            current_region_df = df[
                df["region"] == region
            ].copy()

            current_tasks = []

            for i in range(1, 13):

                correct_col = f"Task_{i}_correct"
                time_col = f"Task_{i}_time_spent"

                current_tasks.append({
                    "Задание": i,
                    "Доля правильных ответов, %":
                        current_region_df[correct_col].mean() * 100,
                    "Среднее время, сек":
                        current_region_df[time_col].mean()
                })

            current_tasks_df = pd.DataFrame(current_tasks)

            pdf_data = generate_region_report(
                region,
                current_region_df,
                current_tasks_df
            )

            zip_file.writestr(
                f"Отчёт_{region}.pdf",
                pdf_data
            )

    zip_buffer.seek(0)

    st.download_button(
        label="Скачать все отчёты (ZIP)",
        data=zip_buffer.getvalue(),
        file_name="Региональные_отчёты.zip",
        mime="application/zip"
    )
# Сравнение регионов

st.header("Сравнение регионов")

region_analysis = df.groupby("region").agg(
    Количество_участников=("student_id", "count"),
    Средний_балл=("total_score", "mean"),
    Средняя_решаемость=("accuracy_rate процент решаемости заданий", "mean")
).round(2)

region_analysis = region_analysis.sort_values(
    by="Средний_балл",
    ascending=False
)

st.dataframe(
    region_analysis,
    use_container_width=True
)

st.subheader("Средний балл по регионам")

fig, ax = plt.subplots(figsize=(11, 5))

ax.bar(
    region_analysis.index,
    region_analysis["Средний_балл"]
)

ax.set_xlabel("Регион")
ax.set_ylabel("Средний балл")
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.3)

plt.tight_layout()
st.pyplot(fig)
plt.close(fig)
# Общие показатели
st.header("Общие показатели олимпиады")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Участники", len(df))
col2.metric("Средний балл", round(df["total_score"].mean(), 2))
col3.metric(
    "Средняя решаемость",
    f'{df["accuracy_rate процент решаемости заданий"].mean():.2f}%'
)
col4.metric(
    "Среднее время",
    f'{df["average_task_time ср.время решения заданий"].mean():.2f} сек.'
)
