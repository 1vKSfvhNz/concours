INSERT INTO concours (
    type_concours,
    description,
    plan_minimum,
    est_gratuit,
    prix_participation,
    proportions_matiere,
    proportions_niveau
) VALUES
-- Niveau BEPC (n°1 à 20)
(
    'Agent Technique de l''Environnement',
    'Agent Technique de l''Environnement',
    'free',
    TRUE,
    0.0,
    '{"svt": 40, "geographie": 20, "francais": 15, "math": 15, "culture_generale": 10}'::json,
    '{"debutant": 50, "intermediaire": 30, "avance": 20}'::json
),
(
    'Agent Technique Géomètres',
    'Agent Technique Géomètres',
    'free',
    TRUE,
    0.0,
    '{"math": 40, "svt": 20, "francais": 20, "culture_generale": 10, "psychotechnique": 10}'::json,
    '{"debutant": 50, "intermediaire": 30, "avance": 20}'::json
),
(
    'Adjoint des Affaires Économiques',
    'Adjoint des Affaires Économiques',
    'free',
    TRUE,
    0.0,
    '{"economie": 40, "francais": 20, "math": 15, "culture_generale": 15, "droit": 10}'::json,
    '{"debutant": 50, "intermediaire": 30, "avance": 20}'::json
),
(
    'Agent Techniques en Génie Civil',
    'Agent Techniques en Génie Civil',
    'free',
    TRUE,
    0.0,
    '{"math": 40, "svt": 20, "francais": 20, "culture_generale": 10, "psychotechnique": 10}'::json,
    '{"debutant": 50, "intermediaire": 30, "avance": 20}'::json
),
(
    'ENAREF CYCLE C',
    'ENAREF CYCLE C',
    'free',
    TRUE,
    0.0,
    '{"francais": 40, "math": 30, "psychotechnique": 20, "culture_generale": 10}'::json,
    '{"debutant": 50, "intermediaire": 30, "avance": 20}'::json
),
(
    'Agents Techniques en Transport',
    'Agents Techniques en Transport',
    'free',
    TRUE,
    0.0,
    '{"math": 40, "svt": 20, "francais": 20, "culture_generale": 10, "psychotechnique": 10}'::json,
    '{"debutant": 50, "intermediaire": 30, "avance": 20}'::json
),
(
    'Agent Technique d''Élevage et de Santé Animale',
    'Agent Technique d''Élevage et de Santé Animale',
    'free',
    TRUE,
    0.0,
    '{"svt": 40, "math": 20, "francais": 15, "culture_generale": 15, "geographie": 10}'::json,
    '{"debutant": 50, "intermediaire": 30, "avance": 20}'::json
),
(
    'Agents Techniques en Agriculture',
    'Agents Techniques en Agriculture',
    'free',
    TRUE,
    0.0,
    '{"svt": 40, "math": 20, "francais": 15, "culture_generale": 15, "geographie": 10}'::json,
    '{"debutant": 50, "intermediaire": 30, "avance": 20}'::json
),
(
    'Adjoint en Archivistique',
    'Adjoint en Archivistique',
    'free',
    TRUE,
    0.0,
    '{"francais": 35, "culture_generale": 20, "histoire": 15, "geographie": 15, "anglais": 15}'::json,
    '{"debutant": 50, "intermediaire": 30, "avance": 20}'::json
),
(
    'Technicien d''Hygiène Hospitalière',
    'Technicien d''Hygiène Hospitalière',
    'free',
    TRUE,
    0.0,
    '{"svt": 40, "francais": 20, "math": 15, "culture_generale": 15, "psychotechnique": 10}'::json,
    '{"debutant": 50, "intermediaire": 30, "avance": 20}'::json
),
(
    'Adjoints en Éducation Sociale',
    'Adjoints en Éducation Sociale',
    'free',
    TRUE,
    0.0,
    '{"francais": 25, "culture_generale": 20, "psychotechnique": 20, "svt": 15, "histoire": 10, "geographie": 10}'::json,
    '{"debutant": 50, "intermediaire": 30, "avance": 20}'::json
),
(
    'Agent de Santé Communautaire',
    'Agent de Santé Communautaire',
    'free',
    TRUE,
    0.0,
    '{"svt": 40, "francais": 20, "math": 15, "culture_generale": 15, "psychotechnique": 10}'::json,
    '{"debutant": 50, "intermediaire": 30, "avance": 20}'::json
),
(
    'Adjoint en Éducation Spécialisée',
    'Adjoint en Éducation Spécialisée',
    'free',
    TRUE,
    0.0,
    '{"francais": 25, "culture_generale": 20, "psychotechnique": 20, "svt": 15, "histoire": 10, "geographie": 10}'::json,
    '{"debutant": 50, "intermediaire": 30, "avance": 20}'::json
),
(
    'Adjoint en Promotion du Genre',
    'Adjoint en Promotion du Genre',
    'free',
    TRUE,
    0.0,
    '{"francais": 25, "culture_generale": 20, "psychotechnique": 20, "svt": 15, "histoire": 10, "geographie": 10}'::json,
    '{"debutant": 50, "intermediaire": 30, "avance": 20}'::json
),
(
    'Adjoint des Services Touristiques Hôteliers',
    'Adjoint des Services Touristiques Hôteliers',
    'free',
    TRUE,
    0.0,
    '{"francais": 30, "geographie": 20, "culture_generale": 20, "anglais": 15, "histoire": 15}'::json,
    '{"debutant": 50, "intermediaire": 30, "avance": 20}'::json
),
(
    'Adjoint en Gestion du Patrimoine Culturel',
    'Adjoint en Gestion du Patrimoine Culturel',
    'free',
    TRUE,
    0.0,
    '{"francais": 30, "culture_generale": 25, "histoire": 20, "geographie": 15, "anglais": 10}'::json,
    '{"debutant": 50, "intermediaire": 30, "avance": 20}'::json
),
(
    'Adjoint en Gestion des Ressources Humaines et Management des Administrations',
    'Adjoint en Gestion des Ressources Humaines et Management des Administrations',
    'free',
    TRUE,
    0.0,
    '{"francais": 30, "culture_generale": 20, "droit": 20, "economie": 15, "psychotechnique": 10, "anglais": 5}'::json,
    '{"debutant": 50, "intermediaire": 30, "avance": 20}'::json
),
(
    'Adjoint des Affaires Culturelles',
    'Adjoint des Affaires Culturelles',
    'free',
    TRUE,
    0.0,
    '{"francais": 30, "culture_generale": 25, "histoire": 20, "geographie": 15, "anglais": 10}'::json,
    '{"debutant": 50, "intermediaire": 30, "avance": 20}'::json
),
(
    'Agent technique des Sciences de l''Information et de la Communication',
    'Agent technique des Sciences de l''Information et de la Communication',
    'free',
    TRUE,
    0.0,
    '{"francais": 40, "culture_generale": 20, "anglais": 20, "histoire": 10, "geographie": 10}'::json,
    '{"debutant": 50, "intermediaire": 30, "avance": 20}'::json
),
(
    'Adjoints de Secrétariat',
    'Adjoints de Secrétariat',
    'free',
    TRUE,
    0.0,
    '{"francais": 30, "culture_generale": 20, "droit": 20, "economie": 15, "psychotechnique": 10, "anglais": 5}'::json,
    '{"debutant": 50, "intermediaire": 30, "avance": 20}'::json
),
-- Niveau Licence (n°21,22,23, etc.)
(
    'Administrateurs Civil',
    'Administrateurs Civil',
    'free',
    TRUE,
    0.0,
    '{"francais": 25, "droit": 25, "economie": 25, "culture_generale": 15, "psychotechnique": 10}'::json,
    '{"debutant": 20, "intermediaire": 40, "avance": 40}'::json
),
(
    'ENAREF CYCLE A',
    'ENAREF CYCLE A',
    'free',
    TRUE,
    0.0,
    '{"francais": 40, "math": 30, "psychotechnique": 20, "culture_generale": 10}'::json,
    '{"debutant": 20, "intermediaire": 40, "avance": 40}'::json
),
(
    'Administrateurs des services de santé',
    'Administrateurs des services de santé',
    'free',
    TRUE,
    0.0,
    '{"francais": 20, "culture_generale": 15, "droit": 15, "economie": 15, "svt": 20, "psychotechnique": 15}'::json,
    '{"debutant": 20, "intermediaire": 40, "avance": 40}'::json
),
(
    'ENAREF CYCLE B',
    'ENAREF CYCLE B',
    'free',
    TRUE,
    0.0,
    '{"francais": 40, "math": 30, "psychotechnique": 20, "culture_generale": 10}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Assistants en Documentation',
    'Assistants en Documentation',
    'free',
    TRUE,
    0.0,
    '{"francais": 35, "culture_generale": 20, "histoire": 15, "geographie": 15, "anglais": 15}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Assistants en Bibliothéconomie',
    'Assistants en Bibliothéconomie',
    'free',
    TRUE,
    0.0,
    '{"francais": 35, "culture_generale": 20, "histoire": 15, "geographie": 15, "anglais": 15}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Assistants de Secrétariat',
    'Assistants de Secrétariat',
    'free',
    TRUE,
    0.0,
    '{"francais": 30, "culture_generale": 20, "droit": 20, "economie": 15, "psychotechnique": 10, "anglais": 5}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Assistants des Affaires culturelles',
    'Assistants des Affaires culturelles',
    'free',
    TRUE,
    0.0,
    '{"francais": 30, "culture_generale": 25, "histoire": 20, "geographie": 15, "anglais": 10}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Assistants des Affaires Économiques',
    'Assistants des Affaires Économiques',
    'free',
    TRUE,
    0.0,
    '{"economie": 40, "francais": 20, "math": 15, "culture_generale": 15, "droit": 10}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Assistants des Services Touristiques et Hôteliers',
    'Assistants des Services Touristiques et Hôteliers',
    'free',
    TRUE,
    0.0,
    '{"francais": 30, "geographie": 20, "culture_generale": 20, "anglais": 15, "histoire": 15}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Assistants en Aménagement du Territoire et en Développement Local',
    'Assistants en Aménagement du Territoire et en Développement Local',
    'free',
    TRUE,
    0.0,
    '{"geographie": 30, "economie": 20, "francais": 20, "culture_generale": 15, "histoire": 15}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Assistants en Archivistique',
    'Assistants en Archivistique',
    'free',
    TRUE,
    0.0,
    '{"francais": 35, "culture_generale": 20, "histoire": 15, "geographie": 15, "anglais": 15}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Attachés d''Éducation',
    'Attachés d''Éducation',
    'free',
    TRUE,
    0.0,
    '{"francais": 30, "math": 20, "culture_generale": 20, "psychotechnique": 15, "svt": 15}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Assistants en Cinéma et Audiovisuel',
    'Assistants en Cinéma et Audiovisuel',
    'free',
    TRUE,
    0.0,
    '{"francais": 35, "culture_generale": 25, "histoire": 20, "anglais": 10, "geographie": 10}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Assistants en Droits Humains',
    'Assistants en Droits Humains',
    'free',
    TRUE,
    0.0,
    '{"droit": 40, "francais": 20, "culture_generale": 15, "histoire": 10, "geographie": 5, "anglais": 10}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Assistants en Éducation Spécialisée',
    'Assistants en Éducation Spécialisée',
    'free',
    TRUE,
    0.0,
    '{"francais": 25, "culture_generale": 20, "psychotechnique": 20, "svt": 15, "histoire": 10, "geographie": 10}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Assistants en Emploi et en Formation Professionnelle',
    'Assistants en Emploi et en Formation Professionnelle',
    'free',
    TRUE,
    0.0,
    '{"droit": 30, "economie": 20, "francais": 20, "culture_generale": 15, "psychotechnique": 15}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Assistants en Formation en Agriculture',
    'Assistants en Formation en Agriculture',
    'free',
    TRUE,
    0.0,
    '{"svt": 40, "math": 20, "francais": 15, "culture_generale": 15, "geographie": 10}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Assistants en Gestion des Ressources Humaines et Management des Administrations',
    'Assistants en Gestion des Ressources Humaines et Management des Administrations',
    'free',
    TRUE,
    0.0,
    '{"francais": 30, "culture_generale": 20, "droit": 20, "economie": 15, "psychotechnique": 10, "anglais": 5}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Assistants en Gestion du Patrimoine Culturel',
    'Assistants en Gestion du Patrimoine Culturel',
    'free',
    TRUE,
    0.0,
    '{"francais": 30, "culture_generale": 25, "histoire": 20, "geographie": 15, "anglais": 10}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Assistants en Interprétation Judiciaire',
    'Assistants en Interprétation Judiciaire',
    'free',
    TRUE,
    0.0,
    '{"francais": 30, "anglais": 30, "droit": 20, "culture_generale": 10, "histoire": 5, "geographie": 5}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Assistants en Journalisme et Communication',
    'Assistants en Journalisme et Communication',
    'free',
    TRUE,
    0.0,
    '{"francais": 40, "culture_generale": 20, "anglais": 20, "histoire": 10, "geographie": 10}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Assistants en Éducation Sociale',
    'Assistants en Éducation Sociale',
    'free',
    TRUE,
    0.0,
    '{"francais": 25, "culture_generale": 20, "psychotechnique": 20, "svt": 15, "histoire": 10, "geographie": 10}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Médecins généralistes',
    'Médecins généralistes',
    'free',
    TRUE,
    0.0,
    '{"svt": 50, "francais": 15, "culture_generale": 15, "psychotechnique": 10, "math": 10}'::json,
    '{"debutant": 20, "intermediaire": 40, "avance": 40}'::json
),
(
    'Pharmaciens généralistes',
    'Pharmaciens généralistes',
    'free',
    TRUE,
    0.0,
    '{"svt": 40, "francais": 20, "math": 15, "culture_generale": 15, "psychotechnique": 10}'::json,
    '{"debutant": 20, "intermediaire": 40, "avance": 40}'::json
),
(
    'Chirurgiens-Dentistes généralistes',
    'Chirurgiens-Dentistes généralistes',
    'free',
    TRUE,
    0.0,
    '{"svt": 40, "francais": 20, "math": 15, "culture_generale": 15, "psychotechnique": 10}'::json,
    '{"debutant": 20, "intermediaire": 40, "avance": 40}'::json
),
(
    'Médecins Spécialistes',
    'Médecins Spécialistes',
    'free',
    TRUE,
    0.0,
    '{"svt": 40, "francais": 20, "math": 15, "culture_generale": 15, "psychotechnique": 10}'::json,
    '{"debutant": 20, "intermediaire": 40, "avance": 40}'::json
),
(
    'Pharmaciens Spécialistes',
    'Pharmaciens Spécialistes',
    'free',
    TRUE,
    0.0,
    '{"svt": 40, "francais": 20, "math": 15, "culture_generale": 15, "psychotechnique": 10}'::json,
    '{"debutant": 20, "intermediaire": 40, "avance": 40}'::json
),
(
    'Chirurgiens-Dentistes Spécialistes',
    'Chirurgiens-Dentistes Spécialistes',
    'free',
    TRUE,
    0.0,
    '{"svt": 40, "francais": 20, "math": 15, "culture_generale": 15, "psychotechnique": 10}'::json,
    '{"debutant": 20, "intermediaire": 40, "avance": 40}'::json
),
(
    'Conseillers d''Orientation Scolaire et Professionnelle',
    'Conseillers d''Orientation Scolaire et Professionnelle',
    'free',
    TRUE,
    0.0,
    '{"francais": 25, "psychotechnique": 30, "culture_generale": 20, "svt": 15, "math": 10}'::json,
    '{"debutant": 20, "intermediaire": 40, "avance": 40}'::json
),
(
    'Conseillers en Bibliothéconomie',
    'Conseillers en Bibliothéconomie',
    'free',
    TRUE,
    0.0,
    '{"francais": 35, "culture_generale": 20, "histoire": 15, "geographie": 15, "anglais": 15}'::json,
    '{"debutant": 20, "intermediaire": 40, "avance": 40}'::json
),
(
    'Conseillers en Archivistique',
    'Conseillers en Archivistique',
    'free',
    TRUE,
    0.0,
    '{"francais": 35, "culture_generale": 20, "histoire": 15, "geographie": 15, "anglais": 15}'::json,
    '{"debutant": 20, "intermediaire": 40, "avance": 40}'::json
),
(
    'Conseillers des Affaires Économiques',
    'Conseillers des Affaires Économiques',
    'free',
    TRUE,
    0.0,
    '{"economie": 40, "francais": 20, "math": 15, "culture_generale": 15, "droit": 10}'::json,
    '{"debutant": 20, "intermediaire": 40, "avance": 40}'::json
),
(
    'Conseillers des Affaires étrangères',
    'Conseillers des Affaires étrangères',
    'free',
    TRUE,
    0.0,
    '{"francais": 25, "anglais": 25, "geographie": 15, "histoire": 15, "droit": 10, "economie": 10}'::json,
    '{"debutant": 20, "intermediaire": 40, "avance": 40}'::json
),
(
    'Conseillers en Aménagement du Territoire et en Développement Local',
    'Conseillers en Aménagement du Territoire et en Développement Local',
    'free',
    TRUE,
    0.0,
    '{"geographie": 30, "economie": 25, "francais": 20, "culture_generale": 15, "histoire": 10}'::json,
    '{"debutant": 20, "intermediaire": 40, "avance": 40}'::json
),
(
    'Conseillers en Communautaire',
    'Conseillers en Communautaire',
    'free',
    TRUE,
    0.0,
    '{"francais": 25, "culture_generale": 20, "psychotechnique": 20, "svt": 15, "histoire": 10, "geographie": 10}'::json,
    '{"debutant": 20, "intermediaire": 40, "avance": 40}'::json
),
(
    'Conseillers en Documentation',
    'Conseillers en Documentation',
    'free',
    TRUE,
    0.0,
    '{"francais": 35, "culture_generale": 20, "histoire": 15, "geographie": 15, "anglais": 15}'::json,
    '{"debutant": 20, "intermediaire": 40, "avance": 40}'::json
),
(
    'Conseillers en Droits Humains',
    'Conseillers en Droits Humains',
    'free',
    TRUE,
    0.0,
    '{"droit": 40, "francais": 20, "culture_generale": 15, "histoire": 10, "geographie": 5, "anglais": 10}'::json,
    '{"debutant": 20, "intermediaire": 40, "avance": 40}'::json
),
(
    'Conseillers d''Éducation',
    'Conseillers d''Éducation',
    'free',
    TRUE,
    0.0,
    '{"francais": 30, "math": 20, "culture_generale": 20, "psychotechnique": 15, "svt": 15}'::json,
    '{"debutant": 20, "intermediaire": 40, "avance": 40}'::json
),
(
    'Conseillers en Économie et Développement',
    'Conseillers en Économie et Développement',
    'free',
    TRUE,
    0.0,
    '{"economie": 40, "francais": 20, "math": 15, "culture_generale": 15, "droit": 10}'::json,
    '{"debutant": 20, "intermediaire": 40, "avance": 40}'::json
),
(
    'Conseillers en Éducation Sociale',
    'Conseillers en Éducation Sociale',
    'free',
    TRUE,
    0.0,
    '{"francais": 25, "culture_generale": 20, "psychotechnique": 20, "svt": 15, "histoire": 10, "geographie": 10}'::json,
    '{"debutant": 20, "intermediaire": 40, "avance": 40}'::json
),
(
    'Conseillers en Promotion du Genre',
    'Conseillers en Promotion du Genre',
    'free',
    TRUE,
    0.0,
    '{"francais": 25, "culture_generale": 20, "psychotechnique": 20, "svt": 15, "histoire": 10, "geographie": 10}'::json,
    '{"debutant": 20, "intermediaire": 40, "avance": 40}'::json
),
(
    'Conseillers en Jeunesse et d''Éducation Permanente',
    'Conseillers en Jeunesse et d''Éducation Permanente',
    'free',
    TRUE,
    0.0,
    '{"francais": 25, "culture_generale": 20, "psychotechnique": 20, "svt": 15, "histoire": 10, "geographie": 10}'::json,
    '{"debutant": 20, "intermediaire": 40, "avance": 40}'::json
),
(
    'Conseillers en Emploi et en Formation Professionnelle',
    'Conseillers en Emploi et en Formation Professionnelle',
    'free',
    TRUE,
    0.0,
    '{"droit": 30, "economie": 20, "francais": 20, "culture_generale": 15, "psychotechnique": 15}'::json,
    '{"debutant": 20, "intermediaire": 40, "avance": 40}'::json
),
(
    'Conseillers en Gestion des Ressources Humaines et Management des Administrations',
    'Conseillers en Gestion des Ressources Humaines et Management des Administrations',
    'free',
    TRUE,
    0.0,
    '{"francais": 30, "culture_generale": 20, "droit": 20, "economie": 15, "psychotechnique": 10, "anglais": 5}'::json,
    '{"debutant": 20, "intermediaire": 40, "avance": 40}'::json
),
(
    'Conseillers en Statistique et Analyse du Développement',
    'Conseillers en Statistique et Analyse du Développement',
    'free',
    TRUE,
    0.0,
    '{"math": 40, "economie": 20, "francais": 15, "culture_generale": 15, "psychotechnique": 10}'::json,
    '{"debutant": 20, "intermediaire": 40, "avance": 40}'::json
),
(
    'Contrôleurs du Travail',
    'Contrôleurs du Travail',
    'free',
    TRUE,
    0.0,
    '{"droit": 30, "economie": 20, "francais": 20, "culture_generale": 15, "psychotechnique": 15}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Éducateurs de la Petite Enfance',
    'Éducateurs de la Petite Enfance',
    'free',
    TRUE,
    0.0,
    '{"psychotechnique": 30, "francais": 25, "svt": 20, "culture_generale": 15, "math": 10}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Gestionnaires des Services de Santé',
    'Gestionnaires des Services de Santé',
    'free',
    TRUE,
    0.0,
    '{"svt": 20, "economie": 20, "droit": 15, "francais": 15, "culture_generale": 15, "psychotechnique": 15}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Infirmiers / ières',
    'Infirmiers / ières',
    'free',
    TRUE,
    0.0,
    '{"svt": 40, "francais": 20, "math": 15, "culture_generale": 15, "psychotechnique": 10}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Ingénieurs de Conception en Génie Civil',
    'Ingénieurs de Conception en Génie Civil',
    'free',
    TRUE,
    0.0,
    '{"math": 40, "svt": 20, "francais": 20, "culture_generale": 10, "psychotechnique": 10}'::json,
    '{"debutant": 20, "intermediaire": 40, "avance": 40}'::json
),
(
    'Ingénieurs de Conception Géomètres',
    'Ingénieurs de Conception Géomètres',
    'free',
    TRUE,
    0.0,
    '{"math": 40, "svt": 20, "francais": 20, "culture_generale": 10, "psychotechnique": 10}'::json,
    '{"debutant": 20, "intermediaire": 40, "avance": 40}'::json
),
(
    'Ingénieurs en Agriculture',
    'Ingénieurs en Agriculture',
    'free',
    TRUE,
    0.0,
    '{"svt": 40, "math": 20, "francais": 15, "culture_generale": 15, "geographie": 10}'::json,
    '{"debutant": 20, "intermediaire": 40, "avance": 40}'::json
),
(
    'Ingénieurs en Génie Biomédical',
    'Ingénieurs en Génie Biomédical',
    'free',
    TRUE,
    0.0,
    '{"math": 30, "svt": 30, "francais": 15, "culture_generale": 15, "psychotechnique": 10}'::json,
    '{"debutant": 20, "intermediaire": 40, "avance": 40}'::json
),
(
    'Ingénieurs en Transport',
    'Ingénieurs en Transport',
    'free',
    TRUE,
    0.0,
    '{"math": 40, "svt": 20, "francais": 20, "culture_generale": 10, "psychotechnique": 10}'::json,
    '{"debutant": 20, "intermediaire": 40, "avance": 40}'::json
),
(
    'Ingénieurs des Techniques de l''Information et de la Communication',
    'Ingénieurs des Techniques de l''Information et de la Communication',
    'free',
    TRUE,
    0.0,
    '{"math": 40, "francais": 20, "culture_generale": 15, "psychotechnique": 15, "anglais": 10}'::json,
    '{"debutant": 20, "intermediaire": 40, "avance": 40}'::json
),
(
    'Inspecteurs de l''Environnement',
    'Inspecteurs de l''Environnement',
    'free',
    TRUE,
    0.0,
    '{"svt": 40, "geographie": 20, "francais": 15, "math": 15, "culture_generale": 10}'::json,
    '{"debutant": 20, "intermediaire": 40, "avance": 40}'::json
),
(
    'Inspecteurs du Travail',
    'Inspecteurs du Travail',
    'free',
    TRUE,
    0.0,
    '{"droit": 30, "economie": 20, "francais": 20, "culture_generale": 15, "psychotechnique": 15}'::json,
    '{"debutant": 20, "intermediaire": 40, "avance": 40}'::json
),
(
    'Instructeurs Spécialisés de Jeunesse et d''Éducation Permanente',
    'Instructeurs Spécialisés de Jeunesse et d''Éducation Permanente',
    'free',
    TRUE,
    0.0,
    '{"francais": 30, "math": 20, "culture_generale": 20, "psychotechnique": 15, "svt": 15}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Journalistes',
    'Journalistes',
    'free',
    TRUE,
    0.0,
    '{"francais": 40, "culture_generale": 20, "anglais": 20, "histoire": 10, "geographie": 10}'::json,
    '{"debutant": 20, "intermediaire": 40, "avance": 40}'::json
),
(
    'Sage-femmes ou Maïeuticiens',
    'Sage-femmes ou Maïeuticiens',
    'free',
    TRUE,
    0.0,
    '{"svt": 40, "francais": 20, "math": 15, "culture_generale": 15, "psychotechnique": 10}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Maîtres des Activités Physiques et Sportives',
    'Maîtres des Activités Physiques et Sportives',
    'free',
    TRUE,
    0.0,
    '{"svt": 30, "francais": 20, "culture_generale": 20, "psychotechnique": 15, "histoire": 15}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Physiciens Médicaux',
    'Physiciens Médicaux',
    'free',
    TRUE,
    0.0,
    '{"math": 40, "svt": 30, "francais": 15, "culture_generale": 15}'::json,
    '{"debutant": 20, "intermediaire": 40, "avance": 40}'::json
),
(
    'Préparateurs d''État en Pharmacie',
    'Préparateurs d''État en Pharmacie',
    'free',
    TRUE,
    0.0,
    '{"svt": 40, "francais": 20, "math": 15, "culture_generale": 15, "psychotechnique": 10}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Secrétaires Administratifs',
    'Secrétaires Administratifs',
    'free',
    TRUE,
    0.0,
    '{"francais": 30, "culture_generale": 20, "droit": 20, "economie": 15, "psychotechnique": 10, "anglais": 5}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Psychologues Cliniciens',
    'Psychologues Cliniciens',
    'free',
    TRUE,
    0.0,
    '{"psychotechnique": 40, "svt": 20, "francais": 20, "culture_generale": 20}'::json,
    '{"debutant": 20, "intermediaire": 40, "avance": 40}'::json
),
(
    'Professeurs Certifiés des Collèges d''enseignement général (niveau : BAC C, D)',
    'Professeurs Certifiés des Collèges d''enseignement général (niveau : BAC C, D)',
    'free',
    TRUE,
    0.0,
    '{"francais": 25, "math": 25, "svt": 20, "culture_generale": 15, "histoire": 15}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Professeurs Certifiés des Collèges d''enseignement général et technique option : EPS',
    'Professeurs Certifiés des Collèges d''enseignement général et technique option : EPS',
    'free',
    TRUE,
    0.0,
    '{"svt": 30, "francais": 20, "culture_generale": 20, "histoire": 15, "geographie": 15}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Professeurs des écoles',
    'Professeurs des écoles',
    'free',
    TRUE,
    0.0,
    '{"francais": 30, "math": 25, "svt": 15, "culture_generale": 15, "histoire": 10, "geographie": 5}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Secrétaires des Affaires étrangères',
    'Secrétaires des Affaires étrangères',
    'free',
    TRUE,
    0.0,
    '{"francais": 30, "anglais": 30, "geographie": 15, "histoire": 15, "droit": 10}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Assistants en Promotion du Genre',
    'Assistants en Promotion du Genre',
    'free',
    TRUE,
    0.0,
    '{"francais": 25, "culture_generale": 20, "psychotechnique": 20, "svt": 15, "histoire": 10, "geographie": 10}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Techniciens Supérieurs de la Statistique',
    'Techniciens Supérieurs de la Statistique',
    'free',
    TRUE,
    0.0,
    '{"math": 40, "economie": 20, "francais": 15, "culture_generale": 15, "psychotechnique": 10}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Techniciens Supérieurs de Laboratoire et d''Atelier des Lycées et Collèges',
    'Techniciens Supérieurs de Laboratoire et d''Atelier des Lycées et Collèges',
    'free',
    TRUE,
    0.0,
    '{"math": 30, "svt": 30, "francais": 20, "culture_generale": 10, "psychotechnique": 10}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Techniciens Supérieurs Spécialisés de Laboratoire et d''Atelier des Lycées et Collèges',
    'Techniciens Supérieurs Spécialisés de Laboratoire et d''Atelier des Lycées et Collèges',
    'free',
    TRUE,
    0.0,
    '{"math": 30, "svt": 30, "francais": 20, "culture_generale": 10, "psychotechnique": 10}'::json,
    '{"debutant": 20, "intermediaire": 40, "avance": 40}'::json
),
(
    'Techniciens Supérieurs de l''Environnement',
    'Techniciens Supérieurs de l''Environnement',
    'free',
    TRUE,
    0.0,
    '{"svt": 40, "geographie": 20, "francais": 15, "math": 15, "culture_generale": 10}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Techniciens Supérieurs en Génie Sanitaire',
    'Techniciens Supérieurs en Génie Sanitaire',
    'free',
    TRUE,
    0.0,
    '{"svt": 40, "francais": 20, "math": 15, "culture_generale": 15, "psychotechnique": 10}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Techniciens Supérieurs d''Élevage et de Santé Animale',
    'Techniciens Supérieurs d''Élevage et de Santé Animale',
    'free',
    TRUE,
    0.0,
    '{"svt": 40, "math": 20, "francais": 15, "culture_generale": 15, "geographie": 10}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Techniciens Supérieurs des Sciences de l''Information et de la Communication',
    'Techniciens Supérieurs des Sciences de l''Information et de la Communication',
    'free',
    TRUE,
    0.0,
    '{"francais": 40, "culture_generale": 20, "anglais": 20, "histoire": 10, "geographie": 10}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Techniciens Supérieurs en Agriculture',
    'Techniciens Supérieurs en Agriculture',
    'free',
    TRUE,
    0.0,
    '{"svt": 40, "math": 20, "francais": 15, "culture_generale": 15, "geographie": 10}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Techniciens Supérieurs en Nutrition et Diététique',
    'Techniciens Supérieurs en Nutrition et Diététique',
    'free',
    TRUE,
    0.0,
    '{"svt": 40, "francais": 20, "math": 15, "culture_generale": 15, "psychotechnique": 10}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Techniciens Supérieurs en Génie Civil',
    'Techniciens Supérieurs en Génie Civil',
    'free',
    TRUE,
    0.0,
    '{"math": 40, "svt": 20, "francais": 20, "culture_generale": 10, "psychotechnique": 10}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Techniciens Supérieurs en Imagerie Médicale',
    'Techniciens Supérieurs en Imagerie Médicale',
    'free',
    TRUE,
    0.0,
    '{"svt": 40, "francais": 20, "math": 15, "culture_generale": 15, "psychotechnique": 10}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Techniciens Supérieurs en Maintenance Biomédicale Spécialisés',
    'Techniciens Supérieurs en Maintenance Biomédicale Spécialisés',
    'free',
    TRUE,
    0.0,
    '{"math": 30, "svt": 30, "francais": 15, "culture_generale": 15, "psychotechnique": 10}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Techniciens Supérieurs en Technologie d''Assistance Médicale',
    'Techniciens Supérieurs en Technologie d''Assistance Médicale',
    'free',
    TRUE,
    0.0,
    '{"svt": 40, "francais": 20, "math": 15, "culture_generale": 15, "psychotechnique": 10}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Techniciens Supérieurs en Transport',
    'Techniciens Supérieurs en Transport',
    'free',
    TRUE,
    0.0,
    '{"math": 40, "svt": 20, "francais": 20, "culture_generale": 10, "psychotechnique": 10}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Techniciens Supérieurs Géomètres',
    'Techniciens Supérieurs Géomètres',
    'free',
    TRUE,
    0.0,
    '{"math": 40, "svt": 20, "francais": 20, "culture_generale": 10, "psychotechnique": 10}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
),
(
    'Technologistes Biomédicaux',
    'Technologistes Biomédicaux',
    'free',
    TRUE,
    0.0,
    '{"svt": 40, "francais": 20, "math": 15, "culture_generale": 15, "psychotechnique": 10}'::json,
    '{"debutant": 30, "intermediaire": 40, "avance": 30}'::json
);