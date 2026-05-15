# Analyse des Offres d'Emploi LinkedIn avec Snowflake

**Auteurs :** Lise Colinot & Félix Martinet  
**Cours :** Architecture Big Data – MBA ESG

## Contenu du repo
- `projet_linkedin.ipynb` : notebook Snowflake avec toutes les étapes (SQL, transformations, analyses, visualisations)
- `streamlit_app.py` : application Streamlit déployée dans Snowflake pour les visualisations interactives

## Données
Bucket S3 public : `s3://snowflake-lab-bucket/` (8 fichiers CSV et JSON)

## Analyses réalisées
1. Top 10 des titres de postes par industrie
2. Top 10 des postes les mieux rémunérés par industrie
3. Répartition par taille d'entreprise
4. Répartition par secteur d'activité
5. Répartition par type d'emploi
