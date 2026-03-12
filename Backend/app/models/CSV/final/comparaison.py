"""
Compare deux fichiers CSV (1.csv et 2.csv)
et écrit les lignes du fichier 2 absentes du fichier 1
dans 'lignes_uniques_fichier2.csv'.
"""

import csv


def comparer_csv(fichier1, fichier2, fichier_sortie):
    """
    Compare deux fichiers CSV et écrit dans fichier_sortie
    les lignes de fichier2 qui ne sont pas dans fichier1.
    """
    try:
        # Lecture du premier fichier
        with open(fichier1, 'r', newline='', encoding='utf-8') as f1:
            reader1 = csv.reader(f1)
            try:
                en_tete1 = next(reader1)
            except StopIteration:
                print(f"Erreur : {fichier1} est vide ou mal formaté.")
                return

            lignes_fichier1 = set(tuple(ligne) for ligne in reader1)

        # Lecture du second fichier + écriture sortie
        with open(fichier2, 'r', newline='', encoding='utf-8') as f2, \
             open(fichier_sortie, 'w', newline='', encoding='utf-8') as out:

            reader2 = csv.reader(f2)
            writer = csv.writer(out)

            try:
                en_tete2 = next(reader2)
            except StopIteration:
                print(f"Erreur : {fichier2} est vide ou mal formaté.")
                return

            # Écrire l'en-tête du fichier 2
            writer.writerow(en_tete2)

            lignes_ecrites = 0
            for ligne in reader2:
                if tuple(ligne) not in lignes_fichier1:
                    writer.writerow(ligne)
                    lignes_ecrites += 1

        print(f"Terminé. {lignes_ecrites} ligne(s) écrite(s) dans {fichier_sortie}.")

    except FileNotFoundError as e:
        print(f"Fichier introuvable : {e}")
    except Exception as e:
        print(f"Une erreur est survenue : {e}")


if __name__ == "__main__":
    fichier1 = "1.csv"
    fichier2 = "2.csv"
    fichier_sortie = "lignes_uniques_fichier2.csv"

    comparer_csv(fichier1, fichier2, fichier_sortie)