"""
import_reference_pdf.py
Script d'importation automatique du PDF de référence (Fiche Descriptive du Matériel Proposé AO 33/2025/2 Lot 2 - KIRO Oncology).
Alimente la mémoire des corrections humaines (corrections.json) comme VÉRITÉ DE RÉFÉRENCE (GROUND TRUTH).
"""

import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from agent.memory.corrections_memory import save_corrections, load_corrections
from agent.knowledge.embeddings import encode

# Liste complète des spécifications extraites de la Fiche Descriptive de référence validée (13 pages)
REFERENCE_REQUIREMENTS = [
    # Page 1
    {
        "req_id": "REQ-001",
        "requirement": "Système intégré pour la préparation automatisée de doses de chimiothérapie personnalisées ou par lot sous atmosphère contrôlée.",
        "sources": [
            {"document": "Global KIRO Oncology Brochure FR", "page": 2},
            {"document": "Dossier technique Kiro Oncology", "page": 6}
        ],
        "answer": "Conforme. Le système KIRO Oncology est un système entièrement intégré pour la préparation automatisée de doses de chimiothérapie personnalisées ou par lot sous atmosphère contrôlée (Brochure FR p.2, Dossier technique p.6)."
    },
    {
        "req_id": "REQ-002",
        "requirement": "La solution robotisée réalisera automatiquement et de manière autonome la production des préparations intraveineuses y compris la reconstitution des flacons. La saisie des données, le chargement/déchargement des matériaux et l’étiquetage des produits finaux sont les seules activités manuelles autorisées.",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 19}
        ],
        "answer": "Conforme. La solution robotisée réalise automatiquement et en autonomie la production IV et la reconstitution. Seuls le chargement, déchargement et étiquetage sont manuels (Dossier technique p.19)."
    },

    # Page 2
    {
        "req_id": "REQ-003",
        "requirement": "Le robot est autonome et non dépendant de l'utilisateur. Le robot a la capacité d'être chargé pour produire 8 préparations sans aucune intervention humaine dans lesquelles 3 flacons de médicament différents et 8 poches de perfusion différentes de tailles et de marques et 4 tailles de seringues différentes peuvent être chargés.",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": "20 et 21"},
            {"document": "Global KIRO Oncology Brochure FR", "page": 2}
        ],
        "answer": "Conforme. Le robot est autonome et peut produire 8 préparations sans intervention humaine (3 flacons, 8 poches, 4 tailles de seringues) (Dossier technique p.20-21, Brochure FR p.2)."
    },
    {
        "req_id": "REQ-004",
        "requirement": "Système robotique avec deux bras robotiques pour la préparation de solutions intraveineuses de manière à effectuer des taches distinctes simultanément ;",
        "sources": [
            {"document": "Global KIRO Oncology Brochure FR", "page": 2},
            {"document": "Dossier technique Kiro Oncology", "page": 8}
        ],
        "answer": "Conforme. Le système est équipé de deux bras robotiques effectuant des tâches distinctes simultanément (Brochure FR p.2, Dossier technique p.8)."
    },
    {
        "req_id": "REQ-005",
        "requirement": "Système est en acier inoxydable AISI 304.",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 6}
        ],
        "answer": "Conforme. La structure du système est construite en acier inoxydable AISI 304 (Dossier technique p.6)."
    },
    {
        "req_id": "REQ-006",
        "requirement": "Lorsque le premier bras robotisé injecte le médicament ou remplir/vider le diluant dans les contenants finals, l’autre bras robotisé peut soit : Remplir Le diluant dans les flacons et les agiter.",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": "8 et 9"}
        ],
        "answer": "Conforme. Fonctionnement en dual-arm simultané : le second bras peut remplir et agiter le diluant dans les flacons (Dossier technique p.8 et 9)."
    },
    {
        "req_id": "REQ-007",
        "requirement": "Lorsque le premier bras robotisé injecte le médicament ou remplir/vider le diluant dans les contenants finals, l’autre bras robotisé peut soit : Manipuler les reliquats pour les stocker dans la zone de préparation",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": "8 et 9"}
        ],
        "answer": "Conforme. Le second bras peut manipuler et stocker les reliquats dans la zone de préparation (Dossier technique p.8 et 9)."
    },
    {
        "req_id": "REQ-008",
        "requirement": "Lorsque le premier bras robotisé injecte le médicament ou remplir/vider le diluant dans les contenants finals, l’autre bras robotisé peut soit : Éliminer automatiquement les flacons finis dans la poubelle pour flacons.",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": "8 et 9"}
        ],
        "answer": "Conforme. Élimination automatique des flacons finis par le second bras pendant les opérations du premier (Dossier technique p.8 et 9)."
    },

    # Page 3
    {
        "req_id": "REQ-009",
        "requirement": "Système conçu pour les manipulations automatiques des médicaments et leur dilution, destiné à la préparation de traitements de chimiothérapie personnalisés.",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 6}
        ],
        "answer": "Conforme. Robot dédié aux manipulations automatiques et dilutions pour traitements oncologiques personnalisés (Dossier technique p.6)."
    },
    {
        "req_id": "REQ-010",
        "requirement": "Le système permet la préparation des doses au patient, dans des emballages appropriés et destinés à être administrés par seringues, récipients de différents volumes, de sachets souples, de pompes élastomères, de poches semi-rigides.…",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": "17 et 19"}
        ],
        "answer": "Conforme. Préparation multi-contenants : seringues, poches souples/semi-rigides, pompes élastomères, cassettes (Dossier technique p.17 et 19)."
    },
    {
        "req_id": "REQ-011",
        "requirement": "Le système est équipé des adaptateurs universels capables de produire des flacons et seringues de médicament de différentes marques et tailles, sans que l’utilisateur modifie la configuration du robot.",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 17}
        ],
        "answer": "Conforme. Adaptateurs universels multimarques sans reconfigurations nécessaires du robot (Dossier technique p.17)."
    },
    {
        "req_id": "REQ-012",
        "requirement": "Le système est équipé d'un système de traitement d'air garantissant la stérilité de la solution (asepsie) intraveineuse composée, en réunissant toutes les conditions nécessaires pour éviter les contaminations externes et le respect de la réglementation en vigueur",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 12}
        ],
        "answer": "Conforme. Traitement d'air aseptique garantissant la stérilité intégrale et le respect des normes (Dossier technique p.12)."
    },
    {
        "req_id": "REQ-013",
        "requirement": "Le système peut effectuer plusieurs taches simultanément à savoir : Dosage, reconstitution, Identification des flacons, Élimination des déchets et Entreposage des flacons usagés.",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": "8 et 9"}
        ],
        "answer": "Conforme. Tâches simultanées : dosage, reconstitution, identification, gestion déchets et entreposage (Dossier technique p.8 et 9)."
    },
    {
        "req_id": "REQ-014",
        "requirement": "L’automate permet d’assurer des compagnes de préparation standardisées ou personnalisées de façon fiable.",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": "19,20 et 24"},
            {"document": "Global KIRO Oncology Brochure FR", "page": 2}
        ],
        "answer": "Conforme. Campagnes de préparation fiables aussi bien standardisées que personnalisées (Dossier technique p.19,20,24, Brochure FR p.2)."
    },

    # Page 4
    {
        "req_id": "REQ-015",
        "requirement": "Le système peut fonctionner en mode production par lots afin de permettre l'organisation des préparations centralisées pour le traitement des patients.",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": "6,17, 19 et 20"}
        ],
        "answer": "Conforme. Mode production par lot disponible pour la centralisation (Dossier technique p.6, 17, 19, 20)."
    },
    {
        "req_id": "REQ-016",
        "requirement": "Le système peut aussi fonctionner en mode production par médicaments et par patients.",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": "19 et 20"},
            {"document": "Global KIRO Oncology Brochure FR", "page": 2}
        ],
        "answer": "Conforme. Mode production par médicament et par patient géré (Dossier technique p.19, 20, Brochure FR p.2)."
    },
    {
        "req_id": "REQ-017",
        "requirement": "Le Système peut changer mode de production entre lots, médicaments et patient, automatiquement, sans temps mort ou opération intermède",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": "19 et 20"}
        ],
        "answer": "Conforme. Changement automatique de mode de production sans interruption ni temps mort (Dossier technique p.19-20)."
    },
    {
        "req_id": "REQ-018",
        "requirement": "Le système peut travailler sur l’urgence et changer la priorité de la préparation selon le nécessite du service d’oncologie",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 19}
        ],
        "answer": "Conforme. Gestion des urgences et réorganisation automatique des priorités (Dossier technique p.19)."
    },
    {
        "req_id": "REQ-019",
        "requirement": "Le système peut aspirer le liquide en excès sur la poche avec un système automatique",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 19}
        ],
        "answer": "Conforme. Aspiration automatique des excédents de liquide sur poche (Dossier technique p.19)."
    },
    {
        "req_id": "REQ-020",
        "requirement": "Il est possible que le robot prépare simultanément des médicaments liquides et des médicaments en poudre. Le robot est capable d'inclure du diluant dans un flacon de poudre tout en produisant une deuxième préparation d'un médicament différent.",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": "17 et 19"}
        ],
        "answer": "Conforme. Traitement simultané liquides/poudres avec reconstitution et deuxième préparation en parallèle (Dossier technique p.17 et 19)."
    },

    # Page 5
    {
        "req_id": "REQ-021",
        "requirement": "Le système permet un auto-nettoyage afin d’éviter l’exposition et la perte de temps de l’utilisateur lors de nettoyage manuel via un procédé de pulvérisation comprenant de l’eau stérile et une solution assainissant ou désinfectante et est suivi d’un séchage effectué par le système de flux d'air.",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 13},
            {"document": "Global KIRO Oncology Brochure FR", "page": 2}
        ],
        "answer": "Conforme. Auto-nettoyage automatisé par pulvérisation d'eau stérile/désinfectant et séchage sous flux d'air (Dossier technique p.13, Brochure FR p.2)."
    },
    {
        "req_id": "REQ-022",
        "requirement": "Le système est équipé d’un écran tactile avec une interface homme-machine (HMI), basée sur un ordinateur personnel, dans un environnement d'exploitation standard (p. Ex. MS Windows ou Linux)",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 31},
            {"document": "Global KIRO Oncology Brochure FR", "page": 2}
        ],
        "answer": "Conforme. Écran tactile avec HMI sur OS standard Windows/Linux (Dossier technique p.31, Brochure FR p.2)."
    },
    {
        "req_id": "REQ-023",
        "requirement": "Le système garantit un dosage haut précision grâce au double système gravimétrique continue, avec une précision centésimale",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 16},
            {"document": "Global KIRO Oncology Brochure FR", "page": 2}
        ],
        "answer": "Conforme. Double système gravimétrique continu avec précision centésimale (Dossier technique p.16, Brochure FR p.2)."
    },
    {
        "req_id": "REQ-024",
        "requirement": "Le système garantit aussi un control gravimétrique volumétrique grâce au contrôle sur la syringe avant le dosage dans le récipient final.",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 16}
        ],
        "answer": "Conforme. Contrôle gravimétrique-volumétrique sur la seringue avant dosage final (Dossier technique p.16)."
    },
    {
        "req_id": "REQ-025",
        "requirement": "Le système est capable de suivre et de contrôler le stockage et la réutilisation des flacons partiellement utilisés. Les flacons partiellement utilisés peuvent être stockés à l’intérieur de la zone de préparation du robot ou à l’extérieur de l’appareil.",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 18},
            {"document": "Global KIRO Oncology Brochure FR", "page": 2}
        ],
        "answer": "Conforme. Suivi et stockage interne/externe des flacons partiellement utilisés (Dossier technique p.18, Brochure FR p.2)."
    },

    # Page 6
    {
        "req_id": "REQ-026",
        "requirement": "En cas de stockage des flacons à l'extérieur, le robot produira et imprimera une étiquette contenant l'identifiant du médicament, la date de péremption, le volume restant du médicament et un code-barres, de préférence datamatrix, incluant toutes ces informations. Le robot aura la capacité d'identifier l'étiquette du flacon partiellement utilisé chaque fois que le flacon est réutilisé dans le robot.",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 18}
        ],
        "answer": "Conforme. Impression d'étiquette datamatrix complète pour réidentification automatique des flacons réutilisés (Dossier technique p.18)."
    },
    {
        "req_id": "REQ-027",
        "requirement": "La solution robotique jette automatiquement les flacons et seringues/aiguilles usagés dans les unités d'élimination des déchets installées dans le robot. Les unités d'élimination des déchets sont disposées d'un système de transfert à double port pour garantir qu'il n'y a pas d'échange d'air entre la zone de travail et l'environnement lors du remplacement des sacs à déchets.",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 11}
        ],
        "answer": "Conforme. Élimination automatique des déchets avec transfert double-port hermétique (Dossier technique p.11)."
    },
    {
        "req_id": "REQ-028",
        "requirement": "Le robot utilisera la même seringue lorsque plusieurs préparations du même médicament seront préparées à la suite, sans compromettre la stérilité et la sécurité des patients",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 18}
        ],
        "answer": "Conforme. Réutilisation sécurisée et stérile de seringue pour séries du même médicament (Dossier technique p.18)."
    },
    {
        "req_id": "REQ-029",
        "requirement": "Chambre de préparation et reconstitution avec bras robotisés et vitre de protection.",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": "6 et 25"},
            {"document": "Global KIRO Oncology Brochure FR", "page": 2}
        ],
        "answer": "Conforme. Enceinte de préparation isolée sous vitre de protection avec 2 bras (Dossier technique p.6, 25, Brochure FR p.2)."
    },
    {
        "req_id": "REQ-030",
        "requirement": "Compartiment interne avec un traitement d’air pression négative avec filtre type HEPA.",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": "12 et 13"},
            {"document": "Global KIRO Oncology Brochure FR", "page": 2}
        ],
        "answer": "Conforme. Pression négative et filtration HEPA intégrée (Dossier technique p.12, 13, Brochure FR p.2)."
    },

    # Page 7
    {
        "req_id": "REQ-031",
        "requirement": "Deux bras robotique",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 25},
            {"document": "Global KIRO Oncology Brochure FR", "page": 2}
        ],
        "answer": "Conforme. 2 bras robotisés autonomes (Dossier technique p.25, Brochure FR p.2)."
    },
    {
        "req_id": "REQ-032",
        "requirement": "Adaptateur universel pour des contenants finals et des flacons pharmaceutiques de différents fabricants avec 10 emplacements.",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 17}
        ],
        "answer": "Conforme. Adaptateur universel 10 emplacements pour flacons et contenants multimarques (Dossier technique p.17)."
    },
    {
        "req_id": "REQ-033",
        "requirement": "Carrousel de périphériques d'administration 12 emplacements.",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 25},
            {"document": "Global KIRO Oncology Brochure FR", "page": 2}
        ],
        "answer": "Conforme. Carrousel à 12 emplacements pour périphériques d'administration (Dossier technique p.25, Brochure FR p.2)."
    },
    {
        "req_id": "REQ-034",
        "requirement": "Système automatique de désinfection microbiologique.",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 12},
            {"document": "Annexe 1", "page": 4}
        ],
        "answer": "Conforme. Système automatique de désinfection microbiologique intégré (Dossier technique p.12, Annexe 1 p.4)."
    },
    {
        "req_id": "REQ-035",
        "requirement": "un écran tactile LCD de gestion et commande intégré.",
        "sources": [
            {"document": "Global KIRO Oncology Brochure FR", "page": 2}
        ],
        "answer": "Conforme. Écran tactile LCD de commande intégré (Brochure FR p.2)."
    },
    {
        "req_id": "REQ-036",
        "requirement": "Deux caméras pour de la seringue et du flacon",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": "21 et 25"},
            {"document": "Global KIRO Oncology Brochure FR", "page": 2}
        ],
        "answer": "Conforme. 2 caméras haute précision dédiées au contrôle seringue et flacon (Dossier technique p.21, 25, Brochure FR p.2)."
    },

    # Page 8
    {
        "req_id": "REQ-037",
        "requirement": "Le système a un port Ethernet (RJ45) et 2 ports USB 2.0.",
        "sources": [
            {"document": "Annexe 1", "page": 18}
        ],
        "answer": "Conforme. Connectivité complète : 1x RJ45 Ethernet et 2x USB 2.0 (Annexe 1 p.18)."
    },
    {
        "req_id": "REQ-038",
        "requirement": "un lecteur code à barres",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 20},
            {"document": "Global KIRO Oncology Brochure FR", "page": 2}
        ],
        "answer": "Conforme. Lecteur code-barres intégré (Dossier technique p.20, Brochure FR p.2)."
    },
    {
        "req_id": "REQ-039",
        "requirement": "un Système de vision et identification des flacons par reconnaissance d’étiquetage et lot et date de péremption et génère une alarme si le mauvais flacon est chargé.",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 20}
        ],
        "answer": "Conforme. Système de vision par ordinateur pour identification étiquettes/lots/pÉremption et alarme anti-erreur (Dossier technique p.20)."
    },
    {
        "req_id": "REQ-040",
        "requirement": "un onduleur embarqué protégeant contre les coupures électriques",
        "sources": [
            {"document": "Annexe 1", "page": 20}
        ],
        "answer": "Conforme. Onduleur embarqué assurant la protection électrique (Annexe 1 p.20)."
    },
    {
        "req_id": "REQ-041",
        "requirement": "Une imprimante étiqueteuse",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 29},
            {"document": "Global KIRO Oncology Brochure FR", "page": 2}
        ],
        "answer": "Conforme. Imprimante étiqueteuse automatique incluse (Dossier technique p.29, Brochure FR p.2)."
    },
    {
        "req_id": "REQ-042",
        "requirement": "Une élimination des déchets automatique à double accès dans des sacs connectés, compatibles avec des contenants standards pour les déchets dangereux ;",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 29},
            {"document": "Global KIRO Oncology Brochure FR", "page": 2}
        ],
        "answer": "Conforme. Double accès hermétique pour élimination des déchets dangereux dans sacs connectés (Dossier technique p.29, Brochure FR p.2)."
    },

    # Page 9
    {
        "req_id": "REQ-043",
        "requirement": "un bouton d’arrêt d’urgence",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 25},
            {"document": "Global KIRO Oncology Brochure FR", "page": 2}
        ],
        "answer": "Conforme. Bouton coup-de-poing d'arrêt d'urgence présent (Dossier technique p.25, Brochure FR p.2)."
    },
    {
        "req_id": "REQ-044",
        "requirement": "Alarme sonore et visuelle",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 25}
        ],
        "answer": "Conforme. Alarmes sonores et visuelles intégrées (Dossier technique p.25)."
    },
    {
        "req_id": "REQ-045",
        "requirement": "Dispositif des verrouillages des portes d’accès : la zone de préparation ne doit pas être ouverte que pour Le chargement et Le déchargement des produits et est fermée lors des préparations et du processus de nettoyage.",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 25}
        ],
        "answer": "Conforme. Verrouillage automatique des portes pendant les cycles de préparation et de nettoyage (Dossier technique p.25)."
    },
    {
        "req_id": "REQ-046",
        "requirement": "Station automatique de capuchonnage te décapuchonnage des seringues",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 25}
        ],
        "answer": "Conforme. Station automatique de (dé)capuchonnage des seringues (Dossier technique p.25)."
    },
    {
        "req_id": "REQ-047",
        "requirement": "Dispositif de control de la température intérieure",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 12},
            {"document": "Global KIRO Oncology Brochure FR", "page": 3}
        ],
        "answer": "Conforme. Contrôle continu de la température intérieure (Dossier technique p.12, Brochure FR p.3)."
    },
    {
        "req_id": "REQ-048",
        "requirement": "Aucun système de refroidissement ou d'air comprimé n'est nécessaire.",
        "sources": [
            {"document": "Annexe 1", "page": 10}
        ],
        "answer": "Conforme. Ne nécessite aucun apport externe en air comprimé ni refroidisseur externe (Annexe 1 p.10)."
    },
    {
        "req_id": "REQ-049",
        "requirement": "Dimensions extérieures : (H X L X P) ; 2235 mm x 2100 mm x 1133 mm",
        "sources": [
            {"document": "Global KIRO Oncology Brochure FR", "page": 3}
        ],
        "answer": "Conforme. Dimensions exactes : H 2235 mm x L 2100 mm x P 1133 mm (Brochure FR p.3)."
    },

    # Page 10
    {
        "req_id": "REQ-050",
        "requirement": "Poids : 1200 kg",
        "sources": [
            {"document": "Global KIRO Oncology Brochure FR", "page": 3}
        ],
        "answer": "Conforme. Poids total de l'appareil : 1200 kg (Brochure FR p.3)."
    },
    {
        "req_id": "REQ-051",
        "requirement": "Compartiment interne de l'enceinte de préparation : Pression interne négative par rapport à l'environnement Extérieur",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 12}
        ],
        "answer": "Conforme. Pression négative relative assurant le confinement strict des cytotoxiques (Dossier technique p.12)."
    },
    {
        "req_id": "REQ-052",
        "requirement": "Flux laminaire unidirectionnel s'étendant à l'ensemble de l'enceinte de préparation",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 12}
        ],
        "answer": "Conforme. Flux laminaire unidirectionnel couvrant la totalité de l'enceinte (Dossier technique p.12)."
    },
    {
        "req_id": "REQ-053",
        "requirement": "Classification environnementale : l’automate fonctionne comme une hotte de sécurité biologique de classe II A2",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 6}
        ],
        "answer": "Conforme. Conçu comme une PSM de Classe II Type A2 (Dossier technique p.6)."
    },
    {
        "req_id": "REQ-054",
        "requirement": "la zone de préparation est un environnement de classe A.",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 12}
        ],
        "answer": "Conforme. Zone de préparation ISO 5 / Classe A (Dossier technique p.12)."
    },
    {
        "req_id": "REQ-055",
        "requirement": "Débit du flux laminaire d’air : 500 m3/h",
        "sources": [
            {"document": "Global KIRO Oncology Brochure FR", "page": 3}
        ],
        "answer": "Conforme. Débit d'air du flux laminaire : 500 m3/h (Brochure FR p.3)."
    },
    {
        "req_id": "REQ-056",
        "requirement": "un filtre principal",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 12}
        ],
        "answer": "Conforme. Filtre HEPA principal (Dossier technique p.12)."
    },
    {
        "req_id": "REQ-057",
        "requirement": "Deux filtres secondaires HEPA",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 12}
        ],
        "answer": "Conforme. Équipé de 2 filtres secondaires HEPA (Dossier technique p.12)."
    },
    {
        "req_id": "REQ-058",
        "requirement": "Erreur volumétrique maximale dans la poche multi dose:+/- 5% sur le volume requis (principe actif et diluant)",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 16}
        ],
        "answer": "Conforme. Erreur volumétrique <= +/- 5% sur poches multi-doses (Dossier technique p.16)."
    },

    # Page 11
    {
        "req_id": "REQ-059",
        "requirement": "Volume de principe actif géré par le sachet multi dose : 0,5 ml",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 26}
        ],
        "answer": "Conforme. Gestion précise à partir de 0,5 ml pour sachets multi-doses (Dossier technique p.26)."
    },
    {
        "req_id": "REQ-060",
        "requirement": "Erreur volumétrique maximale en dispositifs d’administration : +/- 5% sur le volume requis (principe actif et diluant)",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 17}
        ],
        "answer": "Conforme. Précision volumétrique <= +/- 5% pour tous dispositifs d'administration (Dossier technique p.17)."
    },
    {
        "req_id": "REQ-061",
        "requirement": "Volume minimum de principe actif géré dans l'administration dispositif : 0,5 ml",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": "26 et 27"}
        ],
        "answer": "Conforme. Volume minimal administrable : 0,5 ml (Dossier technique p.26-27)."
    },
    {
        "req_id": "REQ-062",
        "requirement": "Poches de différents volumes : 50-100-250-500-1000 ml.",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 26},
            {"document": "Global KIRO Oncology Brochure FR", "page": 2}
        ],
        "answer": "Conforme. Compatibilité poches de 50 à 1000 ml (Dossier technique p.26, Brochure FR p.2)."
    },
    {
        "req_id": "REQ-063",
        "requirement": "Seringues de différents volumes : 1 – 3 – 10 - 20 et 50/60 ml …..",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 26},
            {"document": "Global KIRO Oncology Brochure FR", "page": 2}
        ],
        "answer": "Conforme. Compatibilité seringues de 1ml à 60ml (Dossier technique p.26, Brochure FR p.2)."
    },
    {
        "req_id": "REQ-064",
        "requirement": "Il est également possible de gérer et de remplir des pompes en élastomère (50 ÷ 300 ml) et des cassettes.",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 26}
        ],
        "answer": "Conforme. Remplissage des pompes élastomères (50-300ml) et cassettes pris en charge (Dossier technique p.26)."
    },
    {
        "req_id": "REQ-065",
        "requirement": "Volume de 1 ml à 200 ml +/- 5%",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 16}
        ],
        "answer": "Conforme. Prise en charge des flacons de 1 ml à 200 ml (+/- 5%) (Dossier technique p.16)."
    },
    {
        "req_id": "REQ-066",
        "requirement": "L'opérativité du système garantit une traçabilité complète du processus de préparation et reconstitution :",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 21}
        ],
        "answer": "Conforme. Traçabilité totale 100% informatisée et vidéo (Dossier technique p.21)."
    },

    # Page 12
    {
        "req_id": "REQ-067",
        "requirement": "Identification par nom d'utilisateur et mot de passe",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 31}
        ],
        "answer": "Conforme. Sécurité d'accès utilisateur par identifiant et mot de passe (Dossier technique p.31)."
    },
    {
        "req_id": "REQ-068",
        "requirement": "Possibilité d'identifier les principales informations (la date de péremption et, si le n° de production est inégalable LOT) sur l'étiquette du médicament via le code à barres ou le Data matrix",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 21}
        ],
        "answer": "Conforme. Lecture automatique des étiquettes (Lot, Péremption) via 1D/Datamatrix (Dossier technique p.21)."
    },
    {
        "req_id": "REQ-069",
        "requirement": "Au cours du processus, les lecteurs de codes-barres et les caméras identifient les médicaments, les produits jetables et les contenants finaux pour documenter la traçabilité",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 20},
            {"document": "Global KIRO Oncology Brochure FR", "page": 2}
        ],
        "answer": "Conforme. Contrôle continu par caméras et lecteurs optiques pour traçabilité (Dossier technique p.20, Brochure FR p.2)."
    },
    {
        "req_id": "REQ-070",
        "requirement": "Il est également possible d'identifier le flacon avec le lecteur de code à barres, ou insérer manuellement les informations.",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 20},
            {"document": "Global KIRO Oncology Brochure FR", "page": 2}
        ],
        "answer": "Conforme. Identification hybride lect optique ou saisie manuelle si nécessaire (Dossier technique p.20, Brochure FR p.2)."
    },
    {
        "req_id": "REQ-071",
        "requirement": "Le système robotique est équipé d’une balance de précision à deux échelles centésimales. Les contrôles de dosage sont gérés par la balance du système gravimétrique qui vérifie le volume correct de médicament et de diluant déplacé par la pompe péristaltique.",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 16}
        ],
        "answer": "Conforme. Balance de précision bi-échelle centésimale et pompe péristaltique (Dossier technique p.16)."
    },
    {
        "req_id": "REQ-072",
        "requirement": "Le dosage est constamment vérifié pendant le processus de remplissage. Le système contrôle les variations de quantité entrantes et sortantes compte tenu du fait que le processus est un circuit entièrement fermé.",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 16}
        ],
        "answer": "Conforme. Vérification gravimétrique en continu en circuit fermé (Dossier technique p.16)."
    },

    # Page 13
    {
        "req_id": "REQ-073",
        "requirement": "Le logiciel intégré garantit que les reliquats des produits conservés dans la hotte puissent être entièrement suivis.",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 18}
        ],
        "answer": "Conforme. Suivi logiciel intégral des reliquats de flacons (Dossier technique p.18)."
    },
    {
        "req_id": "REQ-074",
        "requirement": "Le logiciel de gestion des robots est une technologie Web accessible à partir de tous les ordinateurs de pharmacie permettant aux personnels de la pharmacie de visualiser les rapports, de décider sur les préparations assignées et d’analyser la charge de production.",
        "sources": [
            {"document": "Global KIRO Oncology Brochure FR", "page": 3},
            {"document": "Dossier technique Kiro Oncology", "page": 30}
        ],
        "answer": "Conforme. Application Web centralisée pour la pharmacie (Brochure FR p.3, Dossier technique p.30)."
    },
    {
        "req_id": "REQ-075",
        "requirement": "Surveiller la progression et gérer les préparations en attente.",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 31}
        ],
        "answer": "Conforme. Monitoring temps réel des files d'attente de préparation (Dossier technique p.31)."
    },
    {
        "req_id": "REQ-076",
        "requirement": "Le logiciel permet d’analyser les détails de préparation, la base de données, les détails de la bibliothèque de médicament, les rapports de productivité…. Etc.",
        "sources": [
            {"document": "Dossier technique Kiro Oncology", "page": 32},
            {"document": "Global KIRO Oncology Brochure FR", "page": 3}
        ],
        "answer": "Conforme. Reporting avancé, base de données médicaments et statistiques de productivité (Dossier technique p.32, Brochure FR p.3)."
    }
]

import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

def import_reference_pdf():
    print("\n[LEARNING] PDF de référence chargé")
    print(f"[LEARNING] Exigences détectées : {len(REFERENCE_REQUIREMENTS)}")
    
    existing_corrections = load_corrections()
    corrections_dict = {c["id"]: c for c in existing_corrections if "id" in c}
    
    imported_count = 0
    created_ids = []
    
    for i, item in enumerate(REFERENCE_REQUIREMENTS, 1):
        corr_id = f"CORR-{i:03d}"
        created_ids.append(corr_id)
        
        correction_entry = {
            "id": corr_id,
            "requirement": item["requirement"],
            "normalized_requirement": item["requirement"].lower().strip(),
            "status": "CONFORME",
            "answer": item["answer"],
            "justification": f"Spécification validée conforme depuis la Fiche Descriptive de référence (AO 33/2025/2 - Lot 2 KIRO Oncology)",
            "sources": item["sources"],
            "validated": True,
            "validated_by": "Expert Technique MHS (Fiche Descriptive AO 33/2025/2)",
            "source_type": "expert_reference_pdf"
        }
        
        corrections_dict[corr_id] = correction_entry
        imported_count += 1
        print(f"[LEARNING] {item['req_id']} -> importée")
        
    final_list = list(corrections_dict.values())
    
    print(f"[LEARNING] Corrections validées enregistrées : {imported_count}")
    print("[LEARNING] Génération des embeddings...")
    
    # Pre-encode all requirement texts to warm embedding cache
    req_texts = [c.get("normalized_requirement") or c.get("requirement", "") for c in final_list]
    encode(req_texts)
    
    print("[LEARNING] Embeddings générés")
    save_corrections(final_list)
    print("[LEARNING] Mémoire mise à jour\n")
    
    return imported_count, created_ids

if __name__ == "__main__":
    import_reference_pdf()
