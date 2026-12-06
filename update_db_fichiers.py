import sqlite3
import json
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "mhs_database.db")

def update_fichiers():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("SELECT id, fichiers FROM tenders WHERE fichiers IS NOT NULL AND fichiers != '[]' AND fichiers != ''")
    rows = cursor.fetchall()
    
    updated_count = 0
    for row in rows:
        tender_id = row[0]
        fichiers_str = row[1]
        
        try:
            fichiers_list = json.loads(fichiers_str)
            if not isinstance(fichiers_list, list):
                continue
            
            # Extract basename for each file
            new_list = [f.split('/')[-1].split('\\')[-1] for f in fichiers_list]
            
            # Update only if changed
            if new_list != fichiers_list:
                new_str = json.dumps(new_list, ensure_ascii=False)
                cursor.execute("UPDATE tenders SET fichiers = ? WHERE id = ?", (new_str, tender_id))
                updated_count += 1
                
        except json.JSONDecodeError:
            continue
            
    conn.commit()
    conn.close()
    print(f"Mise à jour terminée. {updated_count} enregistrements modifiés.")

if __name__ == "__main__":
    update_fichiers()
