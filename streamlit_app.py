import streamlit as st
from snowflake.snowpark.context import get_active_session

session = get_active_session()

st.title("Analyse des Offres d'Emploi LinkedIn")
st.markdown("Projet Architecture Big Data – Lise Colinot & Félix Martinet")

analyse = st.sidebar.radio("Choisissez une analyse", [
    "1 · Top 10 titres par industrie",
    "2 · Top 10 postes les mieux rémunérés",
    "3 · Répartition par taille d'entreprise",
    "4 · Répartition par secteur d'activité",
    "5 · Répartition par type d'emploi",
])

if analyse.startswith("1"):
    st.header("Top 10 des titres de postes par industrie")
    industries = session.sql("""
        SELECT DISTINCT industry
        FROM linkedin.public.v_jobs_by_industry
        WHERE industry IS NOT NULL
        ORDER BY 1
    """).to_pandas()
    selected = st.selectbox("Secteur", ["Tous"] + industries["INDUSTRY"].tolist())
    filtre = f"AND industry = '{selected}'" if selected != "Tous" else ""
    df = session.sql(f"""
        WITH ranked AS (
            SELECT industry, title, COUNT(*) AS nb,
                ROW_NUMBER() OVER (PARTITION BY industry ORDER BY COUNT(*) DESC) AS rang
            FROM linkedin.public.v_jobs_by_industry
            WHERE title IS NOT NULL AND industry IS NOT NULL
            GROUP BY 1, 2
        )
        SELECT title, nb FROM ranked WHERE rang <= 10 {filtre} ORDER BY nb DESC
    """).to_pandas()
    st.bar_chart(df.set_index("TITLE")["NB"])
    st.dataframe(df)

elif analyse.startswith("2"):
    st.header("Top 10 des postes les mieux rémunérés par industrie")
    industries = session.sql("""
        SELECT DISTINCT industry
        FROM linkedin.public.v_jobs_by_industry
        WHERE industry IS NOT NULL
        ORDER BY 1
    """).to_pandas()
    selected = st.selectbox("Secteur", industries["INDUSTRY"].tolist())
    df = session.sql(f"""
        WITH s AS (
            SELECT title,
                CASE pay_period
                    WHEN 'HOURLY'  THEN COALESCE(med_salary, max_salary) * 2080
                    WHEN 'MONTHLY' THEN COALESCE(med_salary, max_salary) * 12
                    ELSE                COALESCE(med_salary, max_salary)
                END AS sal
            FROM linkedin.public.v_jobs_by_industry
            WHERE COALESCE(med_salary, max_salary) IS NOT NULL
              AND pay_period IS NOT NULL
              AND industry = '{selected}'
        ),
        a AS (SELECT title, ROUND(AVG(sal), 0) AS salaire FROM s GROUP BY 1),
        r AS (SELECT *, ROW_NUMBER() OVER (ORDER BY salaire DESC) AS rang FROM a)
        SELECT title, salaire FROM r WHERE rang <= 10 ORDER BY salaire DESC
    """).to_pandas()
    st.bar_chart(df.set_index("TITLE")["SALAIRE"])
    st.dataframe(df)

elif analyse.startswith("3"):
    # Consigne : répartition des OFFRES D'EMPLOI par taille d'entreprise
    st.header("Répartition des offres d'emploi par taille d'entreprise")
    df = session.sql("""
        SELECT
            COALESCE(c.company_size_label, 'Inconnu') AS taille,
            c.company_size,
            COUNT(*) AS nb_offres
        FROM linkedin.public.v_jobs_enriched j
        JOIN linkedin.public.companies c ON j.company_id = c.company_id
        WHERE c.company_size IS NOT NULL
        GROUP BY 1, 2
        ORDER BY c.company_size
    """).to_pandas()
    st.bar_chart(df.set_index("TAILLE")["NB_OFFRES"])
    st.dataframe(df[["TAILLE", "NB_OFFRES"]])

elif analyse.startswith("4"):
    # Consigne : répartition des OFFRES D'EMPLOI par secteur d'activité
    st.header("Répartition des offres d'emploi par secteur d'activité (Top 20)")
    df = session.sql("""
        SELECT
            industry AS secteur,
            COUNT(*) AS nb_offres
        FROM linkedin.public.v_jobs_by_industry
        WHERE industry IS NOT NULL
        GROUP BY 1
        ORDER BY nb_offres DESC
        LIMIT 20
    """).to_pandas()
    st.bar_chart(df.set_index("SECTEUR")["NB_OFFRES"])
    st.dataframe(df)

elif analyse.startswith("5"):
    st.header("Répartition des offres d'emploi par type d'emploi")
    df = session.sql("""
        SELECT
            COALESCE(formatted_work_type, 'Non renseigné') AS type_emploi,
            COUNT(*) AS nb_offres,
            ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 1) AS pourcentage
        FROM linkedin.public.job_postings
        GROUP BY 1
        ORDER BY nb_offres DESC
    """).to_pandas()
    col1, col2 = st.columns(2)
    with col1:
        st.bar_chart(df.set_index("TYPE_EMPLOI")["NB_OFFRES"])
    with col2:
        st.dataframe(df)
