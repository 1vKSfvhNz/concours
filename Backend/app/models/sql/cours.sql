-- Insertion d'un nouveau cours
INSERT INTO cours (
    matiere,
    titre,
    description,
    duree_estimee_minutes,
    niveau_difficulte,
    tags,
    plan_minimum,
    prix_achat_unique,
    est_gratuit,
    est_actif
)
VALUES (
    'SVT',                                   -- matiere : ENUM Matiere
    'Cours de Science de la Vie et de la Terre', -- titre du cours
    'Introduction aux bases des SVT.',       -- description
    120,                                      -- durée estimée en minutes
    'DEBUTANT',                               -- niveau_difficulte : ENUM NiveauDifficulte
    '["biologie","ecologie","cellule"]',  -- ✅ tableau PostgreSQL
    'free',                                   -- plan_minimum
    0.0,                                      -- prix_achat_unique
    TRUE,                                     -- est_gratuit
    TRUE                                      -- est_actif
);

-- Définir le cours cible
\set id 4

-- Insérer les questions dans cours_question
INSERT INTO cours_questions (cours_id, question_id, ordre, points)
SELECT
    5,
    q.id_question,
    COALESCE(
        (SELECT MAX(cq.ordre)
         FROM cours_questions cq
         WHERE cq.cours_id = 5),
        0
    )
    + ROW_NUMBER() OVER (ORDER BY q.id_question),
    1
FROM questions q
WHERE q.matiere = 'ECONOMIE'
  AND q.niveau_difficulte = 'DEBUTANT'
  AND q.plan_minimum = 'free';

INSERT INTO cours_questions (cours_id, question_id, ordre, points)
SELECT
    6,
    q.id_question,
    COALESCE(
        (SELECT MAX(cq.ordre)
         FROM cours_questions cq
         WHERE cq.cours_id = 6),
        0
    )
    + ROW_NUMBER() OVER (ORDER BY q.id_question),
    1
FROM questions q
WHERE q.matiere = 'HISTOIRE'
  AND q.niveau_difficulte = 'DEBUTANT'
  AND q.plan_minimum = 'free';

INSERT INTO cours_questions (cours_id, question_id, ordre, points)
SELECT
    7,
    q.id_question,
    COALESCE(
        (SELECT MAX(cq.ordre)
         FROM cours_questions cq
         WHERE cq.cours_id = 7),
        0
    )
    + ROW_NUMBER() OVER (ORDER BY q.id_question),
    1
FROM questions q
WHERE q.matiere = 'GEOGRAPHIE'
  AND q.niveau_difficulte = 'DEBUTANT'
  AND q.plan_minimum = 'free';

-- Supprimer les questions correspondantes du cours
DELETE FROM cours_questions cq
USING questions q
WHERE cq.question_id = q.id_question
  AND cq.cours_id = :id
  AND (
        q.matiere <> 'MATH'
     OR q.niveau_difficulte <> 'DEBUTANT'
     OR q.plan_minimum <> 'free'
  );