import pandas as pd
import glob
import os

def process_pair(questions_file, reponses_file):
    """
    Traite une paire de fichiers questions/réponses et retourne un DataFrame fusionné.
    """
    # Lecture des fichiers
    df_q = pd.read_csv(questions_file, sep=';', encoding='utf-8')
    df_r = pd.read_csv(reponses_file, sep=';', encoding='utf-8')
    
    # Pour chaque question, récupérer les 4 réponses triées par ordre_affichage
    reponses_par_question = {}
    for qid in df_q['id_question'].unique():
        reponses = df_r[df_r['id_question'] == qid].sort_values('ordre_affichage')
        if len(reponses) != 4:
            print(f"Attention: {len(reponses)} réponses pour la question {qid} dans {questions_file}")
        # Créer un dictionnaire avec les réponses
        rep_dict = {}
        for i, row in enumerate(reponses.itertuples(), start=1):
            rep_dict[f'reponse_{i}'] = row.texte_reponse
            if row.est_correcte:
                rep_dict['reponse_correcte'] = row.texte_reponse
        reponses_par_question[qid] = rep_dict
    
    # Ajouter ces colonnes au DataFrame des questions
    df_result = df_q.copy()
    for qid, reps in reponses_par_question.items():
        for col, val in reps.items():
            df_result.loc[df_result['id_question'] == qid, col] = val
    
    return df_result

def main():
    # Récupérer tous les fichiers questions
    question_files = glob.glob("*questions*.csv")
    
    df_final = pd.DataFrame()
    
    for q_file in question_files:
        # Construire le nom du fichier réponses correspondant
        base = q_file.replace("questions", "reponses")
        if not os.path.exists(base):
            print(f"Fichier réponses introuvable pour {q_file} (attendu: {base})")
            continue
        
        print(f"Traitement de {q_file} et {base}")
        df_theme = process_pair(q_file, base)
        df_final = pd.concat([df_final, df_theme], ignore_index=True)
    
    if df_final.empty:
        print("Aucune donnée traitée.")
        return
    
    # Réordonner les colonnes selon l'ordre demandé
    cols_demandees = [
        'enonce', 'matiere', 'type_question', 'tags',
        'niveau_difficulte', 'temps_estime_secondes', 'explication',
        'plan_minimum', 'est_gratuit', 'nombre_utilisations', 'taux_reussite',
        'reponse_1', 'reponse_2', 'reponse_3', 'reponse_4', 'reponse_correcte'
    ]
    # Ajouter les colonnes manquantes éventuelles
    for col in cols_demandees:
        if col not in df_final.columns:
            df_final[col] = ''
    
    df_final = df_final[cols_demandees]
    
    # Écriture du fichier de sortie
    output_file = 'final/questions_reponses_fusionnees.csv'
    df_final.to_csv(output_file, sep=';', index=False, encoding='utf-8')
    print(f"Fichier généré : {output_file}")

if __name__ == "__main__":
    main()