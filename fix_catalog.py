import sqlite3
conn = sqlite3.connect('mhs_database.db')
c = conn.cursor()
c.execute("UPDATE brochures_catalog SET categorie='Oncologie' WHERE lower(produit) LIKE '%kiro%' OR lower(produit) LIKE '%oncol%' OR lower(produit) LIKE '%annexe%'")
print('Updated:', c.rowcount, 'rows to Oncologie')
conn.commit()
conn.close()
print('Done.')
