import json
from pathlib import Path

from database import get_db_connection

# Dossier contenant tous les DCE téléchargés
DCE_DIR = Path("dossiers")


def main():

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id
        FROM tenders
    """)

    tenders = cursor.fetchall()

    updated = 0
    not_found = 0

    print("=" * 70)
    print(" Synchronisation des Dossiers DCE ")
    print("=" * 70)

    for tender in tenders:

        reference = tender["id"]

        dossier = DCE_DIR / reference

        if not dossier.exists():

            not_found += 1
            print(f"[ABSENT] {reference}")
            continue

        fichiers = []

        for f in dossier.rglob("*"):

            if f.is_file():

                # chemin relatif pour l'application
                rel = f.relative_to(DCE_DIR)

                fichiers.append(str(rel).replace("\\", "/"))

        if len(fichiers) == 0:

            print(f"[VIDE] {reference}")
            continue

        cursor.execute("""
            UPDATE tenders
            SET
                fichiers=?,
                dossier_path=?
            WHERE id=?
        """, (
            json.dumps(fichiers),
            str(dossier).replace("\\", "/"),
            reference
        ))

        updated += 1

        print(f"[OK] {reference}  --->  {len(fichiers)} fichier(s)")

    conn.commit()
    conn.close()

    print()
    print("=" * 70)
    print("Terminé")
    print("AO mis à jour :", updated)
    print("AO sans dossier :", not_found)
    print("=" * 70)


if __name__ == "__main__":
    main()
