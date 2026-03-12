-- Création de la table temporaire avec une colonne id_temp pour faire le lien
CREATE TEMP TABLE tmp_questions (
    id_temp SERIAL PRIMARY KEY,
    enonce TEXT,
    matiere TEXT,
    type_question TEXT,
    tags TEXT,                     -- sera casté en text[] ensuite
    niveau_difficulte TEXT,
    temps_estime_secondes INTEGER,
    explication TEXT,
    plan_minimum TEXT,
    est_gratuit TEXT,              -- 'True' ou 'False'
    nombre_utilisations INTEGER,
    taux_reussite NUMERIC,
    reponse_1 TEXT,
    reponse_2 TEXT,
    reponse_3 TEXT,
    reponse_4 TEXT,
    reponse_correcte TEXT
);

\copy tmp_questions (enonce, matiere, type_question, tags, niveau_difficulte, temps_estime_secondes, explication, plan_minimum, est_gratuit, nombre_utilisations, taux_reussite, reponse_1, reponse_2, reponse_3, reponse_4, reponse_correcte) FROM 'C:/Users/HP/Desktop/concours/Backend/app/models/CSV/final/questions_reponses_fusionnees.csv' WITH (FORMAT CSV, DELIMITER ';', HEADER true, ENCODING 'UTF8');

-- Insertion des questions
WITH inserted AS (
    INSERT INTO questions (
        enonce, matiere, type_question, tags, niveau_difficulte,
        temps_estime_secondes, explication, plan_minimum, est_gratuit,
        nombre_utilisations, taux_reussite
    )
    SELECT
        t.enonce,
        t.matiere::matiere,
        t.type_question::typequestion,
        t.tags::varchar[],
        t.niveau_difficulte::niveaudifficulte,
        t.temps_estime_secondes,
        NULLIF(t.explication, ''),
        t.plan_minimum,
        CASE WHEN t.est_gratuit = 'True' THEN true ELSE false END,
        t.nombre_utilisations,
        t.taux_reussite::double precision
    FROM tmp_questions t
    RETURNING id_question
)

-- SELECT enonce FROM tmp_questions LIMIT(1);
-- SELECT enonce FROM questions LIMIT(1);

INSERT INTO reponses (id_question, texte_reponse, est_correcte, ordre_affichage, annee)
SELECT
    q.id_question,
    r.texte,
    r.est_correcte,
    r.ordre,
    2026
FROM tmp_questions t
JOIN questions q 
  ON TRIM(BOTH FROM REPLACE(t.enonce, E'\r', '')) = TRIM(BOTH FROM REPLACE(q.enonce, E'\r', ''))
CROSS JOIN LATERAL (
    VALUES
        (1, t.reponse_1, t.reponse_1 = t.reponse_correcte),
        (2, t.reponse_2, t.reponse_2 = t.reponse_correcte),
        (3, t.reponse_3, t.reponse_3 = t.reponse_correcte),
        (4, t.reponse_4, t.reponse_4 = t.reponse_correcte)
) AS r(ordre, texte, est_correcte)
WHERE r.texte IS NOT NULL AND r.texte != '';
