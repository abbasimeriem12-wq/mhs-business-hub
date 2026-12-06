# database.py - Initialisation et gestion de la base de données SQLite pour MHS Platform

import sqlite3
import json
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "mhs_database.db")

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def initialize_db():
    print("Initialisation de la base de données SQLite...")
    conn = get_db_connection()
    cursor = conn.cursor()

    # Table des Utilisateurs
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id TEXT PRIMARY KEY,
        nom TEXT NOT NULL,
        email TEXT NOT NULL,
        role TEXT NOT NULL,
        status TEXT NOT NULL,
        disponible INTEGER NOT NULL,
        photo TEXT NOT NULL,
        password TEXT
    )
    """)

    # Table des Fournisseurs
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS suppliers (
        id TEXT PRIMARY KEY,
        code TEXT NOT NULL,
        nom TEXT NOT NULL,
        email TEXT NOT NULL,
        telephone TEXT NOT NULL,
        adresse TEXT NOT NULL
    )
    """)

    # Table des Produits
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id TEXT PRIMARY KEY,
        ref TEXT NOT NULL,
        designation TEXT NOT NULL,
        type TEXT NOT NULL,
        categorie TEXT NOT NULL,
        fournisseur TEXT,
        seuilAlerte INTEGER,
        prixUnitaire REAL,
        prixAchat REAL,
        gamme TEXT,
        marque TEXT,
        origine TEXT,
        modele TEXT,
        modeTracabilite TEXT,
        description TEXT,
        designationTechnique TEXT,
        designationCommerciale TEXT,
        magasin TEXT,
        quantiteStock INTEGER DEFAULT 10
    )
    """)

    # Table des Achats
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS purchases (
        id TEXT PRIMARY KEY,
        date TEXT NOT NULL,
        ref TEXT NOT NULL,
        fournisseur TEXT NOT NULL,
        articles TEXT NOT NULL,
        impot TEXT NOT NULL,
        total TEXT NOT NULL,
        paye TEXT NOT NULL,
        creePar TEXT NOT NULL
    )
    """)

    # Table des Ventes
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sales (
        id TEXT PRIMARY KEY,
        date TEXT NOT NULL,
        ref TEXT NOT NULL,
        client TEXT NOT NULL,
        articles TEXT NOT NULL,
        impot TEXT NOT NULL,
        total TEXT NOT NULL,
        paye TEXT NOT NULL,
        creePar TEXT NOT NULL,
        livraison TEXT NOT NULL
    )
    """)

    # Table des Livraisons
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS deliveries (
        id TEXT PRIMARY KEY,
        date TEXT NOT NULL,
        reference TEXT NOT NULL,
        client TEXT NOT NULL,
        adresse TEXT NOT NULL,
        livreA TEXT NOT NULL,
        livrePar TEXT NOT NULL,
        recuPar TEXT NOT NULL
    )
    """)

    # Table des Appels d'Offres
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS tenders (
        id TEXT PRIMARY KEY,
        objet TEXT NOT NULL,
        maitreOuvrage TEXT NOT NULL,
        secteur TEXT NOT NULL,
        clientFinal TEXT NOT NULL,
        datePublication TEXT NOT NULL,
        dateLimite TEXT NOT NULL,
        categorisation TEXT NOT NULL,
        affectation TEXT,
        similarityScore INTEGER,
        priorite TEXT,
        description TEXT,
        workflowStep INTEGER DEFAULT 1,
        statut TEXT DEFAULT 'Détecté',
        isFavorite INTEGER DEFAULT 0,
        lots TEXT,
        fichiers TEXT,
        dossier_path TEXT
    )
    """)

    # Table des Marchés Perdus
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS lost_markets (
        ref TEXT PRIMARY KEY,
        objet TEXT NOT NULL,
        raison TEXT NOT NULL,
        concurrent TEXT NOT NULL,
        solution TEXT NOT NULL
    )
    """)

    # Table des Marchés Gagnés
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS won_markets (
        ref TEXT PRIMARY KEY,
        objet TEXT NOT NULL,
        montant TEXT NOT NULL,
        solution TEXT NOT NULL,
        amelioration TEXT NOT NULL
    )
    """)

    # Table Catalogue Produits MHS Indexés
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS mhs_products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        category TEXT NOT NULL,
        brand TEXT NOT NULL,
        model_name TEXT NOT NULL,
        technical_specs TEXT NOT NULL,
        description TEXT,
        brochure_filename TEXT
    )
    """)

    # Table Analyses CPS Agent IA
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS cps_analyses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        tender_id TEXT NOT NULL,
        cps_filename TEXT NOT NULL,
        equipment_detected TEXT,
        raw_text TEXT,
        status TEXT DEFAULT 'DCE Importé',
        created_at TEXT NOT NULL,
        commercial_pitch TEXT
    )
    """)

    # Table Clauses CPS & Evaluation de Conformité RAG
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS cps_clauses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        analysis_id INTEGER NOT NULL,
        article_number TEXT NOT NULL,
        clause_title TEXT NOT NULL,
        requirement_text TEXT NOT NULL,
        matched_product_name TEXT,
        product_spec_found TEXT,
        compliance_status TEXT DEFAULT 'Conforme',
        ai_explanation TEXT,
        user_correction TEXT,
        is_validated INTEGER DEFAULT 0
    )
    """)

    # Table Mémoire d'Apprentissage Continu (Few-Shot Context)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS validated_response_memory (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        tender_reference TEXT NOT NULL,
        category TEXT NOT NULL,
        article_number TEXT NOT NULL,
        clause_text TEXT NOT NULL,
        ai_response TEXT NOT NULL,
        user_validated_response TEXT NOT NULL,
        validated_by TEXT DEFAULT 'Ingénieur Biomédical MHS',
        validated_date TEXT NOT NULL
    )
    """)

    conn.commit()
    conn.close()
    print("Base de données SQLite initialisée et prête.")



def migrate_db():
    """
    Migration douce : ajoute les colonnes manquantes sur une base existante.
    Peut être appelée sans risque même si la colonne existe déjà.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    # Colonnes à ajouter si elles n'existent pas encore
    migrations = [
        ("tenders", "dossier_path", "TEXT"),
        # Agent IA — Support multi-lots et page brochure
        ("cps_clauses", "lot_name", "TEXT"),
        ("cps_clauses", "brochure_page", "INTEGER"),
        ("cps_clauses", "brochure_file", "TEXT"),
    ]
    for table, col, col_type in migrations:
        try:
            cursor.execute(f"ALTER TABLE {table} ADD COLUMN {col} {col_type}")
            print(f"[Migration] Colonne '{col}' ajoutée à '{table}'.")
        except Exception:
            pass  # Colonne déjà présente — aucune action

    # Créer la table catalog si absente (brochures)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS catalog (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fabricant TEXT NOT NULL,
            produit TEXT NOT NULL,
            categorie TEXT NOT NULL,
            chemin_pdf TEXT NOT NULL
        )
    """)

    # ── Nouvel Agent IA v2 — Pipeline complet ──────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ao_analyses (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            tender_id   INTEGER NOT NULL,
            year        INTEGER NOT NULL,
            cps_filename TEXT NOT NULL,
            cps_path    TEXT,
            status      TEXT DEFAULT 'pending',
            current_step TEXT DEFAULT '',
            metadata_json TEXT,
            pdf_path    TEXT,
            created_at  TEXT NOT NULL,
            updated_at  TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ao_requirements (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            analysis_id      INTEGER NOT NULL,
            req_id           TEXT NOT NULL,
            requirement_text TEXT NOT NULL,
            cps_page         INTEGER,
            cps_section      TEXT,
            response_text    TEXT,
            status           TEXT DEFAULT 'NON_DOCUMENTE',
            confidence       REAL DEFAULT 0.0,
            explanation      TEXT,
            evidences_json   TEXT,
            user_comment     TEXT,
            user_validated   INTEGER DEFAULT 0,
            FOREIGN KEY (analysis_id) REFERENCES ao_analyses(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ao_validations (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            analysis_id  INTEGER NOT NULL,
            req_id       TEXT NOT NULL,
            status       TEXT NOT NULL,
            response_text TEXT,
            user_comment TEXT,
            validated_by TEXT DEFAULT 'Ingenieur MHS',
            validated_at TEXT NOT NULL,
            FOREIGN KEY (analysis_id) REFERENCES ao_analyses(id)
        )
    """)

    conn.commit()
    conn.close()



if __name__ == "__main__":
    initialize_db()
    migrate_db()
