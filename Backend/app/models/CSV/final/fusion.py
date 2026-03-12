import csv

FICHIER_1 = "questions_reponses.csv"
FICHIER_2 = "questions_reponses2.csv"
FICHIER_SORTIE = "questions_reponses_fusionnees.csv"

def fusion_csv(f1, f2, sortie):
    try:
        lignes_uniques = {}
        entete = None

        # Fonction pour lire et stocker les lignes
        def lire_fichier(path):
            nonlocal entete
            with open(path, mode="r", encoding="utf-8", newline="") as file:
                reader = csv.reader(file, delimiter=";")
                current_header = next(reader)

                # Stocker l'entête une seule fois
                if entete is None:
                    entete = current_header

                for row in reader:
                    if not row:
                        continue
                    enonce = row[0].strip()
                    lignes_uniques[enonce] = row  # écrase doublon si existe

        # Lecture des deux fichiers
        lire_fichier(f1)
        lire_fichier(f2)

        # Écriture du fichier fusionné
        with open(sortie, mode="w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file, delimiter=";")
            writer.writerow(entete)
            writer.writerows(lignes_uniques.values())

        print(f"Fusion terminée ✅ {len(lignes_uniques)} questions écrites dans {sortie}")

    except Exception as e:
        print(f"Erreur : {e}")


if __name__ == "__main__":
    fusion_csv(FICHIER_1, FICHIER_2, FICHIER_SORTIE)