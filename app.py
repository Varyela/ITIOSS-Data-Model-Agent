import os
import tempfile

import pandas as pd
import streamlit as st

from engine import export_project

st.set_page_config(page_title="ITIOSS Data Model Agent", layout="wide")

st.title("ITIOSS Data Model Agent")
st.caption("Генерация deploy-пакета: model.xlsx + ini_create.ini + SQL")

with st.sidebar:
    st.header("Параметры")

    interface_name = st.text_input(
        "Interface Name",
        value="I_NSN_LTE",
        help="Например: I_ERICSSON_UTRAN, I_NSN_LTE, I_HUAWEI_PSCORE",
    )

    output_dir = st.text_input(
        "Output directory",
        value="output",
        help="Куда будет собран deploy package",
    )

uploaded_file = st.file_uploader(
    "Загрузи Excel-модель (лист Counters)",
    type=["xlsx"],
)

if uploaded_file is not None:
    try:
        df = pd.read_excel(uploaded_file, sheet_name="Counters", dtype=str)
        df = df.fillna("")

        st.success("Файл модели загружен")
        st.write("Предпросмотр листа Counters:")
        st.dataframe(df.head(20), use_container_width=True)

        st.write(f"Всего строк: {len(df)}")

        if st.button("🚀 Generate Deploy Package"):
            if not interface_name.strip():
                st.error("Укажи Interface Name")
            else:
                with tempfile.TemporaryDirectory() as tmpdir:
                    temp_excel_path = os.path.join(tmpdir, "model.xlsx")

                    # сохраняем временную копию загруженного файла
                    with open(temp_excel_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())

                    export_project(
                        df=df,
                        excel_path=temp_excel_path,
                        interface_name=interface_name.strip(),
                        out_dir=output_dir.strip() or "output",
                    )

                st.success(
                    f"Deploy package создан в папке: {output_dir}/{interface_name.strip()}"
                )

                st.info("Структура результата:")
                st.code(
                    f"""{output_dir}/
└── {interface_name.strip()}/
    ├── model.xlsx
    ├── ini_create.ini
    └── sql/
        ├── <tablename1>.sql
        ├── <tablename2>.sql
        └── ...""",
                    language="text",
                )

    except Exception as e:
        st.error(f"Ошибка при чтении файла: {e}")
else:
    st.info("Загрузи Excel-файл модели, чтобы продолжить.")