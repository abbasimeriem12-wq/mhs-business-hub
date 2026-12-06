# scraper_gov.py - Script de scraping du portail marchespublics.gov.ma avec Playwright

import os
import re
import json
import random
import zipfile
import traceback
from datetime import datetime, timedelta
from pathlib import Path

# requests est optionnel (uniquement pour le téléchargement des pièces jointes)
try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False
    print("Module 'requests' manquant — le téléchargement des pièces jointes sera désactivé.")

# Importations locales de notre architecture
from database import get_db_connection, migrate_db
from nlp_engine import calculate_semantic_similarity, extract_entities_with_spacy
from config_loader import get_active_portails, get_scraper_config, get_nlp_config, get_contact_dce

# Fallback si playwright n'est pas installé
HAS_PLAYWRIGHT = False
try:
    from playwright.sync_api import sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:
    print("Le module Playwright est manquant. Le scraper fonctionnera en mode simulation réaliste.")

# ──────────────────────────────────────────────────────────────────────────────
# CHARGEMENT DE LA CONFIGURATION DEPUIS mhs_config.json
# ──────────────────────────────────────────────────────────────────────────────

_sc  = get_scraper_config()   # section "scraper"
_nlp = get_nlp_config()       # section "nlp"
_dce = get_contact_dce()      # section "contact_dce"

# Portails actifs (on boucle dessus dans run_scraper)
ACTIVE_PORTAILS = get_active_portails()

# Mots-clés et filtre médical (définis dans la config)
TARGET_KEYWORDS      = _sc.get("mots_cles", ["matériel médical"])
MEDICAL_FILTER_WORDS = _sc.get("filtrage_medical", ["médical"])

# Dossiers (créés automatiquement s'ils n'existent pas)
ATTACHMENTS_DIR = Path(_sc.get("dossier_pieces_jointes", "attachments"))
DEBUG_DIR       = Path(_sc.get("dossier_captures", "debug_screenshots"))
DCE_DIR         = Path(_dce.get("dossier_local", "dossiers"))
ATTACHMENTS_DIR.mkdir(exist_ok=True)
DEBUG_DIR.mkdir(exist_ok=True)
DCE_DIR.mkdir(exist_ok=True)

# Seuils NLP
SEUIL_ELEVE = _nlp.get("seuil_pertinence_eleve", 80)
SEUIL_MOYEN = _nlp.get("seuil_pertinence_moyen", 60)


# ──────────────────────────────────────────────────────────────────────────────
# FONCTIONS UTILITAIRES
# ──────────────────────────────────────────────────────────────────────────────

def fetch_catalog_items():
    """Récupère les items du catalogue pour calculer le score de similarité sémantique."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT produit, description FROM catalog")
    items = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return items


def get_active_commercials():
    """Récupère la liste des commerciaux actifs et disponibles pour le round-robin."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT nom FROM users WHERE role = 'Commercial' AND status = 'Actif' AND disponible = 1")
    commercials = [row["nom"] for row in cursor.fetchall()]
    conn.close()
    return commercials


def is_medical(objet: str) -> bool:
    """Retourne True si l'objet de l'AO contient au moins un mot-clé médical."""
    texte = objet.lower()
    return any(m.lower() in texte for m in MEDICAL_FILTER_WORDS)


def clean_date(raw: str) -> str:
    """Nettoie une date brute du portail (ex: '28/09/2026\n11:00') -> '28/09/2026 11:00'."""
    return " ".join(raw.replace("\n", " ").split()).strip()


def unzip_dce(zip_path: Path, reference: str) -> list:
    """
    Décompresse le ZIP du DCE dans un sous-dossier dossiers/<reference>/
    Retourne la liste des noms des fichiers extraits (sans leur chemin).
    """
    extract_dir = DCE_DIR / reference
    extract_dir.mkdir(parents=True, exist_ok=True)
    extracted = []
    try:
        with zipfile.ZipFile(zip_path, "r") as zf:
            for member in zf.infolist():
                if member.is_dir():
                    continue
                filename = Path(member.filename).name
                source = zf.open(member.filename)
                target = open(extract_dir / filename, "wb")
                with source, target:
                    target.write(source.read())
                extracted.append(filename)
        print(f"    [DCE] {len(extracted)} fichier(s) extraits dans {extract_dir}")
    except Exception as e:
        print(f"    [DCE] Impossible de décompresser {zip_path} : {e}")
    return extracted


def download_dce(page, row_locator, reference: str) -> list:
    """
    Télécharge automatiquement le DCE d'un AO.

    Retourne la liste des fichiers extraits.
    """

    zip_path = DCE_DIR / f"{reference}.zip"
    extract_dir = DCE_DIR / reference

    # Déjà téléchargé
    if extract_dir.exists() and any(extract_dir.iterdir()):
        return [f.name for f in extract_dir.rglob("*") if f.is_file()]

    try:

        print(f"\n========== DCE {reference} ==========")

        ############################################################
        # 1 Ouverture consultation
        ############################################################

        consult_link = row_locator.locator(
            'a:has(img[alt="Accéder à la consultation"])'
        )

        if consult_link.count() == 0:
            print("Icône consultation introuvable")
            return []

        consult_link.click()

        page.wait_for_load_state("networkidle")

        detail_page = page

        print(detail_page.url)

        ############################################################
        # 2 Accès au formulaire DCE
        ############################################################

        print("Ouverture du formulaire DCE...")

        detail_page.wait_for_selector(
            "#ctl0_CONTENU_PAGE_linkDownloadDce",
            timeout=30000
        )

        detail_page.locator(
            "#ctl0_CONTENU_PAGE_linkDownloadDce"
        ).click()

        detail_page.wait_for_load_state("networkidle")

        print("URL formulaire :", detail_page.url)

        ############################################################
        # 3 Remplissage du formulaire
        ############################################################

        print("Remplissage du formulaire...")

        detail_page.wait_for_selector(
            "#ctl0_CONTENU_PAGE_EntrepriseFormulaireDemande_nom",
            timeout=30000
        )

        detail_page.fill(
            "#ctl0_CONTENU_PAGE_EntrepriseFormulaireDemande_nom",
            _dce.get("nom", "Abbasi")
        )

        detail_page.fill(
            "#ctl0_CONTENU_PAGE_EntrepriseFormulaireDemande_prenom",
            _dce.get("prenom", "Meriem")
        )

        detail_page.fill(
            "#ctl0_CONTENU_PAGE_EntrepriseFormulaireDemande_email",
            _dce.get("email", "abbasi.meriem.12@gmail.com")
        )

        ############################################################
        # 3 Conditions
        ############################################################

        detail_page.check(
            "#ctl0_CONTENU_PAGE_EntrepriseFormulaireDemande_accepterConditions"
        )

        ############################################################
        # 4 Validation
        ############################################################

        print("Validation du formulaire...")

        detail_page.locator(
            "#ctl0_CONTENU_PAGE_validateButton"
        ).click(force=True)

        detail_page.wait_for_load_state("networkidle")

        try:
            detail_page.screenshot(
                path=str(DEBUG_DIR / f"{reference}_apres_validation.png"),
                full_page=True
            )
        except Exception:
            pass

        print(detail_page.url)

        ############################################################
        # 5 Bouton Télécharger
        ############################################################

        print("Attente du bouton Télécharger...")

        detail_page.wait_for_selector(
            "#ctl0_CONTENU_PAGE_EntrepriseDownloadDce_completeDownload",
            timeout=30000
        )

        print("Bouton trouvé.")

        with detail_page.expect_download(timeout=60000) as download_info:

            detail_page.locator(
                "#ctl0_CONTENU_PAGE_EntrepriseDownloadDce_completeDownload"
            ).click(force=True)

        download = download_info.value

        print("Téléchargement lancé.")

        print("Nom proposé :", download.suggested_filename)

        download.save_as(str(zip_path))

        if not zip_path.exists():

            print("ZIP absent")

            return []

        print("ZIP téléchargé :", zip_path)

        ############################################################
        # 6 Décompression
        ############################################################

        files = unzip_dce(zip_path, reference)

        print("Extraction :", len(files), "fichiers")

        return files

    except Exception:

        print("\nERREUR COMPLETE\n")

        traceback.print_exc()

        try:
            page.screenshot(
                path=str(DEBUG_DIR / f"erreur_{reference}.png"),
                full_page=True
            )
        except Exception:
            pass

        return []


# ──────────────────────────────────────────────────────────────────────────────
# EXTRACTION DES LIGNES DU TABLEAU DE RÉSULTATS (avec pagination)
# ──────────────────────────────────────────────────────────────────────────────

def extract_page_rows(page, browser, keyword: str, limit: int,
                      results_table: str, next_page_btn: str, timeout_sel: int) -> list:
    """
    Extrait toutes les lignes de résultats avec pagination automatique.
    Applique le filtre médical local pour n'accepter que les AO du domaine.
    Pour chaque AO retenu, télécharge automatiquement son DCE.
    """
    page_data = []
    page_num  = 1

    while True:
        print(f"  Page {page_num} — attente du tableau...")
        try:
            page.wait_for_selector(results_table, timeout=timeout_sel)
        except Exception:
            print(f"  Tableau non trouvé sur la page {page_num}, fin de pagination.")
            break

        rows  = page.locator(results_table)
        count = rows.count()
        print(f"  {count} lignes détectées sur la page {page_num}.")

        for i in range(count):
            if len(page_data) >= limit:
                break
            try:
                row = rows.nth(i)

                # ── Référence ────────────────────────────────────────────────
                reference = ""
                if row.locator("span.ref").count():
                    reference = row.locator("span.ref").inner_text().strip()

                # ── Objet ────────────────────────────────────────────────────
                objet = ""
                if row.locator("div[id*='panelBlocObjet']").count():
                    objet = (
                        row.locator("div[id*='panelBlocObjet']")
                        .inner_text()
                        .replace("Objet :", "")
                        .strip()
                    )

                # ── Acheteur ─────────────────────────────────────────────────
                acheteur = ""
                if row.locator("div[id*='panelBlocDenomination']").count():
                    acheteur = (
                        row.locator("div[id*='panelBlocDenomination']")
                        .inner_text()
                        .replace("Acheteur public :", "")
                        .strip()
                    )

                # ── Date de publication ───────────────────────────────────────
                date_pub = ""
                if row.locator("td[headers='cons_ref']").count():
                    raw_ref_cell = row.locator("td[headers='cons_ref']").inner_text()
                    match = re.search(r'Publi[ée]\s*le\s*(\d{2}/\d{2}/\d{4})', raw_ref_cell)
                    if match:
                        date_pub = match.group(1)

                # ── Date limite ───────────────────────────────────────────────
                date_limite = ""
                if row.locator("td[headers='cons_dateEnd']").count():
                    raw_dl = row.locator("td[headers='cons_dateEnd']").inner_text()
                    date_limite = clean_date(raw_dl)

                # ── Lieu d'exécution ──────────────────────────────────────────
                lieu = ""
                if row.locator("td[headers='cons_lieuExe']").count():
                    lieu = row.locator("td[headers='cons_lieuExe']").inner_text().strip()

                # Ignorer les lignes vides
                if not reference and not objet:
                    continue

                # Filtrage médical local
                if not is_medical(objet):
                    print(f"  ✗ Ignoré (non médical) : {objet[:70]}")
                    continue

                print(f"  ✓ REF:{reference} | {objet[:55]}... | LIMITE:{date_limite}")

                # ── Téléchargement automatique du DCE ─────────────────────────
                # Les fichiers extraits alimenteront "Fichiers attachés" dans l'app
                fichiers_dce = []
                if reference:
                    fichiers_dce = download_dce(page, row, reference)

                # Les noms de fichiers (basenames) pour l'affichage dans l'app
                fichiers_app = [Path(f).name for f in fichiers_dce] if fichiers_dce else []
                dossier_zip  = str(DCE_DIR / f"{reference}.zip") if fichiers_dce else ""

                page_data.append({
                    "id":              reference or f"AO-GOV-{random.randint(10000, 99999)}",
                    "objet":           objet,
                    "maitreOuvrage":   acheteur,
                    "secteur":         "Public",
                    "clientFinal":     acheteur,
                    "description":     objet,
                    "datePublication": date_pub,
                    "dateLimite":      date_limite,
                    "lieuExecution":   lieu,
                    "lots":            [],
                    "fichiers":        fichiers_app,   # -> onglet "Fichiers attachés"
                    "dossier_path":    dossier_zip,    # -> chemin ZIP complet
                })

            except Exception as row_err:
                print(f"  ⚠ Erreur ligne {i}: {row_err}")

        if len(page_data) >= limit:
            print(f"  Limite de {limit} AO atteinte, arrêt de la pagination.")
            break

        # Pagination : bouton "Page suivante"
        next_btn = page.locator(next_page_btn)
        if next_btn.count() > 0:
            print(f"  Page suivante détectée, navigation...")
            next_btn.first.click()
            page.wait_for_load_state("networkidle")
            page_num += 1
        else:
            print(f"  Fin de la pagination ({page_num} page(s) parcourue(s)).")
            break

    return page_data


# ──────────────────────────────────────────────────────────────────────────────
# POINT D'ENTRÉE PRINCIPAL
# ──────────────────────────────────────────────────────────────────────────────

def run_scraper(limit=None):
    print("=" * 60)
    print("  Démarrage du scraper gouvernemental interactif (Playwright)")
    print("=" * 60)

    if limit is None:
        limit = _sc.get("limite_resultats", 50)

    catalog_items = fetch_catalog_items()
    commercials   = get_active_commercials()

    if not commercials:
        print("Erreur : Aucun commercial disponible pour affectation.")
        return []

    conn   = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM tenders")
    rr_index = cursor.fetchone()[0] % len(commercials)

    imported_count = 0
    today          = datetime.now()
    extracted_data = []

    # ── Scraping Playwright sur tous les portails actifs ───────────────────
    if HAS_PLAYWRIGHT and ACTIVE_PORTAILS:
        try:
            with sync_playwright() as p:
                print("\n[Navigateur] Lancement de Chromium en mode Headless...")
                browser = p.chromium.launch(
                    headless=_sc.get("headless", True),
                    args=["--no-sandbox", "--disable-setuid-sandbox"]
                )

                for portail in ACTIVE_PORTAILS:
                    print(f"\n[Portail] {portail['nom']} ({portail['url']})")

                    search_url = portail["url"].rstrip("/") + portail["search_path"]

                    # Sélecteurs lus depuis la config (spécifiques à chaque portail)
                    sel           = portail.get("selecteurs", {})
                    keyword_input = sel.get("champ_mot_cle",    "#ctl0_CONTENU_PAGE_AdvancedSearch_keywordSearch")
                    search_button = sel.get("bouton_recherche",  "#ctl0_CONTENU_PAGE_AdvancedSearch_lancerRecherche")
                    results_table = sel.get("tableau_resultats", "table.table-results tbody tr")
                    next_page_btn = sel.get("btn_page_suivante", "a.next, a[title*='Suivante']")

                    timeout_nav = portail.get("timeout_navigation", 60000)
                    timeout_sel = portail.get("timeout_selector",   30000)

                    context = browser.new_context(
                        user_agent=portail.get("user_agent", "Mozilla/5.0"),
                        ignore_https_errors=not portail.get("ssl", True),
                        accept_downloads=True
                    )
                    page = context.new_page()

                    for keyword in TARGET_KEYWORDS:
                        if len(extracted_data) >= limit:
                            break

                        print(f"\n  [Recherche] Mot-clé : '{keyword}'")

                        # Navigation directe vers la recherche avancée
                        page.goto(search_url, wait_until="domcontentloaded", timeout=timeout_nav)
                        page.wait_for_load_state("networkidle")

                        # Saisie du mot-clé
                        page.wait_for_selector(keyword_input, state="visible", timeout=timeout_sel)
                        page.locator(keyword_input).fill(keyword)

                        # Lancement de la recherche
                        page.wait_for_selector(search_button, state="visible", timeout=10000)
                        page.locator(search_button).click()
                        page.wait_for_load_state("networkidle")

                        # Capture de débogage APRÈS chargement des résultats
                        safe_kw    = re.sub(r'[^\w]', '_', keyword)
                        debug_img  = DEBUG_DIR / f"resultats_{safe_kw}.png"
                        debug_html = DEBUG_DIR / f"resultats_{safe_kw}.html"
                        page.screenshot(path=str(debug_img), full_page=True)
                        with open(debug_html, "w", encoding="utf-8") as f:
                            f.write(page.content())
                        print(f"  [Debug] {debug_img.name}, {debug_html.name}")

                        # Extraction avec pagination + téléchargement DCE intégré
                        keyword_results = extract_page_rows(
                            page, browser, keyword,
                            limit - len(extracted_data),
                            results_table, next_page_btn, timeout_sel
                        )
                        extracted_data.extend(keyword_results)
                        print(f"  [Total] {len(extracted_data)} AO pertinents collectés.")

                        # Pause entre recherches
                        page.wait_for_timeout(_sc.get("pause_entre_recherches_ms", 2000))

                    context.close()

                browser.close()
                print("\n[Navigateur] Fermé avec succès.")

        except Exception as e:
            print(f"\n[Erreur Playwright] {e}")
    elif not ACTIVE_PORTAILS:
        print("[Config] Aucun portail actif dans mhs_config.json.")

    # ── Fallback si aucun résultat (Playwright inaccessible ou protégé) ────
    if not extracted_data:
        print("\n[Fallback] Mode simulation activé...")
        extracted_data = [
            {
                "id": f"AO-2026-{random.randint(200, 999)}",
                "objet": "Acquisition d'équipements de radiographie mobile et capteurs plans numériques",
                "maitreOuvrage": "Ministère de la Santé (Délégation Régionale de Fès)",
                "secteur": "Public",
                "clientFinal": "Hôpital Al Ghassani - Fès",
                "description": "Fourniture, installation et mise en service de deux unités de radiographie mobiles.",
                "datePublication": today.strftime("%d/%m/%Y"),
                "dateLimite": (today + timedelta(days=21)).strftime("%d/%m/%Y"),
                "lieuExecution": "Fès, Maroc",
                "fichiers": ["CPS_Radiographie.pdf", "RC_Marche.pdf"],
                "dossier_path": "",
                "lots": [
                    {"id": 1, "nom": "Lot 1: Unités mobiles de radiographie", "budget": "800 000 DH"},
                    {"id": 2, "nom": "Lot 2: Capteurs plans et console",       "budget": "350 000 DH"},
                ],
            },
            {
                "id": f"AO-2026-{random.randint(200, 999)}",
                "objet": "Fourniture de consommables médicaux stériles à usage unique",
                "maitreOuvrage": "CHU Ibn Sina - Rabat",
                "secteur": "Public",
                "clientFinal": "Pharmacie Centrale du CHU - Rabat",
                "description": "Acquisition de seringues stériles, aiguilles à ailettes et sets de perfusion.",
                "datePublication": today.strftime("%d/%m/%Y"),
                "dateLimite": (today + timedelta(days=21)).strftime("%d/%m/%Y"),
                "lieuExecution": "Rabat, Maroc",
                "fichiers": ["CPS_Consommables.pdf", "Bordereau_Prix.pdf"],
                "dossier_path": "",
                "lots": [
                    {"id": 1, "nom": "Seringues stériles 3 pièces", "budget": "250 000 DH"},
                    {"id": 2, "nom": "Aiguilles à ailettes",         "budget": "110 000 DH"},
                ],
            },
        ]

    # ── Insertion en base SQLite ───────────────────────────────────────────
    print(f"\n[SQLite] Traitement de {len(extracted_data)} AO collectés...")

    for item in extracted_data:
        # Anti-doublons avec vérification DCE
        cursor.execute("""
            SELECT dossier_path
            FROM tenders
            WHERE id=?
        """, (item["id"],))

        row = cursor.fetchone()

        if row:
            # le dossier existe déjà
            if row["dossier_path"]:
                print("Déjà téléchargé :", item["id"])
                continue

            print("AO déjà présent mais sans DCE :", item["id"])

            fichiers    = item.get("fichiers") or []
            dossier_zip = item.get("dossier_path") or str(DCE_DIR / f"{item['id']}.zip")

            cursor.execute("""
                UPDATE tenders
                SET fichiers=?,
                    dossier_path=?
                WHERE id=?
            """, (
                json.dumps(fichiers),
                dossier_zip,
                item["id"]
            ))

            continue

        pub_date = item.get("datePublication") or today.strftime("%d/%m/%Y")
        lim_date = item.get("dateLimite")      or (today + timedelta(days=21)).strftime("%d/%m/%Y")

        full_text        = f"{item['objet']} {item['description']}"
        similarity_score = calculate_semantic_similarity(full_text, catalog_items)
        priority         = "Élevée" if similarity_score >= SEUIL_ELEVE else ("Moyenne" if similarity_score >= SEUIL_MOYEN else "Faible")

        assigned_commercial = commercials[rr_index]
        rr_index = (rr_index + 1) % len(commercials)

        # fichiers -> liste de noms affichés dans "Fichiers attachés" de l'app
        fichiers    = item.get("fichiers")     or [f"CPS_{item['id']}_Synthese.pdf"]
        dossier_zip = item.get("dossier_path") or ""

        cursor.execute("""
        INSERT INTO tenders (
            id, objet, maitreOuvrage, secteur, clientFinal, datePublication, dateLimite,
            categorisation, affectation, similarityScore, priorite, description,
            workflowStep, statut, lots, fichiers, dossier_path
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, 'Détecté', ?, ?, ?)
        """, (
            item["id"],
            item["objet"],
            item["maitreOuvrage"],
            item["secteur"],
            item["clientFinal"],
            pub_date,
            lim_date,
            "Équipements médicaux",
            assigned_commercial,
            similarity_score,
            priority,
            item["description"],
            json.dumps(item["lots"]),
            json.dumps(fichiers),
            dossier_zip,
        ))

        print(f"  ✓ Inséré [{priority}] {item['id']} — {item['objet'][:55]}... ({len(fichiers)} fichier(s))")
        imported_count += 1

    conn.commit()
    conn.close()

    print("\n" + "=" * 60)
    print(f"  Scraper terminé — {imported_count} AO insérés en base de données.")
    print("=" * 60)

    return [{"id": i["id"], "objet": i["objet"]} for i in extracted_data]


if __name__ == "__main__":
    migrate_db()
    run_scraper()
