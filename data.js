// data.js - Base de données pour MHS (Morocco Healthcare Supplier)

// Roles disponibles
const USER_ROLES = [
  "Administrateur",
  "Intervenant",
  "Client",
  "Responsable RH",
  "Directeur",
  "Collaborateur",
  "Manager",
  "Directeur financier",
  "Responsable Magasin",
  "Assistant Logistique",
  "Responsable Logistique",
  "Resp SAV"
];

// Catégories exactes (6)
const PRODUCT_CATEGORIES = [
  "automatisation pharmacie",
  "blocs operatoires/neomatologie/reanimation",
  "radiologie",
  "systeme d'information hospitalier",
  "simulation en sante",
  "sterillisation"
];

// Types exacts (8)
const PRODUCT_TYPES = [
  "ÉCHANTILLONS PR ENREGISTREMENT",
  "EQUIPEMENT",
  "OUTILLAGE",
  "PIECE DE RECHANGE",
  "Accessoire",
  "Consommable",
  "Demo",
  "Licence"
];

// Profils utilisateurs avec rôle, statut de disponibilité pour l'affectation, et mot de passe pour les administrateurs
const appUsers = [
  { id: "USR-001", nom: "Meriem Abbassi", email: "meriem.abbassi@mhs.ma", role: "Administrateur", status: "Actif", disponible: true, photo: "MA", password: "meriem2026" },
  { id: "USR-002", nom: "Karim Zidal", email: "karim.zidal@mhs.ma", role: "Directeur", status: "Actif", disponible: false, photo: "KZ", password: "karim2026" },
  { id: "USR-003", nom: "Youssef El Amrani", email: "youssef.amrani@mhs.ma", role: "Manager", status: "Actif", disponible: true, photo: "YA" },
  { id: "USR-004", nom: "Imane Benali", email: "imane.benali@mhs.ma", role: "Collaborateur", status: "Actif", disponible: true, photo: "IB" },
  { id: "USR-005", nom: "Khalid Benjelloun", email: "khalid.benjelloun@mhs.ma", role: "Responsable Magasin", status: "Actif", disponible: true, photo: "KB" },
  { id: "USR-006", nom: "Ahmed Alami", email: "ahmed.alami@mhs.ma", role: "Resp SAV", status: "Inactif", disponible: false, photo: "AA" }
];

// Liste des Fournisseurs
const initialSuppliers = [
  { id: "SUP-001", nom: "MedTech Maroc SARL", email: "contact@medtech.ma", telephone: "+212 522 12 34 56", adresse: "Zone Industrielle Ain Sebaa, Casablanca", code: "FR-MT01" },
  { id: "SUP-002", nom: "PharmaDistrib SA", email: "sales@pharmadistrib.ma", telephone: "+212 537 98 76 54", adresse: "Quartier Orangers, Rabat", code: "FR-PD02" },
  { id: "SUP-003", nom: "BioCare Systems", email: "info@biocare.ma", telephone: "+212 524 44 55 66", adresse: "Avenue Mohammed V, Marrakech", code: "FR-BC03" },
  { id: "SUP-004", nom: "SterileHealth International", email: "export@sterilehealth.com", telephone: "+212 539 33 22 11", adresse: "Tanger Free Zone, Tanger", code: "FR-SH04" }
];

// Mots-clés de l'activité de l'entreprise pour le calcul de similarité
const activityKeywords = {
  "Bloc opératoire": ["seringue", "gant", "suture", "champ opératoire", "chirurgie", "bloc", "stérile", "usage unique", "consommable", "dispositif médical"],
  "Consommables labo": ["réactif", "tube de prélèvement", "pipette", "laboratoire", "pcr", "analyse", "biochimie", "prélèvement"],
  "Radiologie": ["radiographie", "imagerie", "échographe", "capteur plan", "rayon x", "numérique", "ultrason", "scanner"],
  "Anesthésie": ["respirateur", "ventilation", "anesthésie", "réanimation", "moniteur", "gaz"],
  "Stérilisation": ["autoclave", "stérilisateur", "stérilisation", "thermique"],
  "Équipements médicaux": ["lit médicalisé", "lit d'hospitalisation", "lit électrique", "matelas anti-escarres", "potence", "fauteuil"],
  "Pharmaceutique": ["médicament", "antibiotique", "soluté", "sérum", "perfusion", "injectable"],
  "Consommables spécialisés": ["dialyseur", "hémodialyse", "ligne à sang", "fistule", "bicarbonate", "dialyse"]
};

// Catalogue étendu des Produits avec les champs de l'Image 1
const initialProducts = [
  {
    id: "PRD-001",
    ref: "REF-RESP-01",
    designation: "Respirateur de Réanimation Haute Fréquence",
    type: "EQUIPEMENT",
    categorie: "blocs operatoires/neomatologie/reanimation",
    fournisseur: "MedTech Maroc SARL",
    seuilAlerte: 3,
    prixUnitaire: 185000,
    prixAchat: 140000,
    gamme: "Réanimation Végative Premium",
    marque: "DraegerMed",
    origine: "Allemagne",
    modele: "Evita V800",
    modeTracabilite: "Par numéro de série",
    description: "Ventilateur pulmonaire de haute précision pour soins intensifs et réanimation néonatale/adulte.",
    designationTechnique: "Ventilateur pulmonaire Servo-contrôlé à turbine intégrée",
    designationCommerciale: "RespiraCare Pro V800",
    magasin: "Magasin Central A1",
    quantiteStock: 12
  },
  {
    id: "PRD-002",
    ref: "REF-RAD-02",
    designation: "Échographe Doppler Couleur 4D",
    type: "EQUIPEMENT",
    categorie: "radiologie",
    fournisseur: "BioCare Systems",
    seuilAlerte: 2,
    prixUnitaire: 320000,
    prixAchat: 250000,
    gamme: "Imagerie Ultrasonore HD",
    marque: "SonoSite Pro",
    origine: "Japon",
    modele: "X-Matrix 4D",
    modeTracabilite: "Par numéro de série",
    description: "Système d'échographie vasculaire et gynécologique couleur avec traitement d'image IA.",
    designationTechnique: "Système Doppler Pulsé et Continu avec sonde matricielle 3D/4D",
    designationCommerciale: "EchoVision 4D Pro",
    magasin: "Magasin Radiologie B2",
    quantiteStock: 5
  },
  {
    id: "PRD-003",
    ref: "REF-STER-03",
    designation: "Autoclave à Vapeur d'Eau 150L",
    type: "EQUIPEMENT",
    categorie: "sterillisation",
    fournisseur: "SterileHealth International",
    seuilAlerte: 1,
    prixUnitaire: 95000,
    prixAchat: 72000,
    gamme: "Stérilisation Lourde Bloc",
    marque: "SterilPro",
    origine: "France",
    modele: "ST-150L-V",
    modeTracabilite: "Par lot",
    description: "Stérilisateur autoclave à double porte pour instruments chirurgicaux et textiles.",
    designationTechnique: "Autoclave Classe B à pré-vide fractionné 150 litres",
    designationCommerciale: "Autoclave SterilMax 150",
    magasin: "Magasin Stérilisation C1",
    quantiteStock: 4
  },
  {
    id: "PRD-004",
    ref: "REF-CONS-04",
    designation: "Kits de Suture Chirurgicale Stérile",
    type: "Consommable",
    categorie: "blocs operatoires/neomatologie/reanimation",
    fournisseur: "PharmaDistrib SA",
    seuilAlerte: 50,
    prixUnitaire: 250,
    prixAchat: 160,
    gamme: "Sutures Résorbables Synthetiques",
    marque: "EthiSuture",
    origine: "Suisse",
    modele: "Vicryl 3-0 75cm",
    modeTracabilite: "Par lot",
    description: "Fils de suture avec aiguille sertie pour fermeture des plans mous et chirurgie générale.",
    designationTechnique: "Polyglactine 910 tressée enduite stérile",
    designationCommerciale: "Trousse Suture Pro-V",
    magasin: "Magasin Consommables A2",
    quantiteStock: 340
  },
  {
    id: "PRD-005",
    ref: "REF-SIH-05",
    designation: "Licence SIH Gestion Patient & Dossier Médical",
    type: "Licence",
    categorie: "systeme d'information hospitalier",
    fournisseur: "MedTech Maroc SARL",
    seuilAlerte: 10,
    prixUnitaire: 45000,
    prixAchat: 30000,
    gamme: "Software e-Santé",
    marque: "MHS HealthSuite",
    origine: "Maroc",
    modele: "SIH-Enterprise v4.2",
    modeTracabilite: "Sans traçabilité",
    description: "Module logiciel de gestion des admissions, d'archivage PACS et de facturation hospitalière.",
    designationTechnique: "Logiciel web HL7 FHIR native cloud pour CHU et cliniques",
    designationCommerciale: "Licence Annuelle MHS HealthSuite",
    magasin: "Magasin Virtuel IT",
    quantiteStock: 100
  },
  {
    id: "PRD-006",
    ref: "REF-PHARM-06",
    designation: "Automate de Distribution de Médicaments",
    type: "EQUIPEMENT",
    categorie: "automatisation pharmacie",
    fournisseur: "MedTech Maroc SARL",
    seuilAlerte: 1,
    prixUnitaire: 420000,
    prixAchat: 340000,
    gamme: "Automation Hospitalière",
    marque: "PharmBot",
    origine: "Italie",
    modele: "RobotDispense-1000",
    modeTracabilite: "Par numéro de série",
    description: "Robotisé pour le rangement et la délivrance sécurisée des ordonnances nominatives.",
    designationTechnique: "Armoire automatisée robotisée sécurisée par empreinte et code-barres",
    designationCommerciale: "Robot Pharmacie PharmBot 1000",
    magasin: "Magasin Central A1",
    quantiteStock: 2
  },
  {
    id: "PRD-007",
    ref: "REF-SIM-07",
    designation: "Mannequin de Simulation Patient Adulte Haute Fidélité",
    type: "Demo",
    categorie: "simulation en sante",
    fournisseur: "BioCare Systems",
    seuilAlerte: 1,
    prixUnitaire: 280000,
    prixAchat: 210000,
    gamme: "Pédagogie Médicale Advanced",
    marque: "SimMan Pro",
    origine: "États-Unis",
    modele: "SimAdult 3G",
    modeTracabilite: "Par numéro de série",
    description: "Simulateur patient complet réactif aux médicaments et ventilations mécaniques pour universités de médecine.",
    designationTechnique: "Mannequin sans fil informatisé avec pupitre de contrôle enseignant",
    designationCommerciale: "Simulateur Médical SimAdult 3G",
    magasin: "Magasin Démos D1",
    quantiteStock: 3
  }
];

// Maintien du format catalogue original pour la rétro-compatibilité
const mhsCatalogue = initialProducts.map(p => ({
  service: p.categorie,
  produit: p.designation,
  description: p.description
}));

// Liste des Achats
const initialPurchases = [
  {
    id: "ACH-2026-001",
    date: "2026-07-20",
    ref: "ACH-REF-8801",
    fournisseur: "MedTech Maroc SARL",
    articles: "Respirateur de Réanimation (x2), Seringues 50ml (x500)",
    impot: "20%",
    total: "370 000 MAD",
    paye: "Oui",
    creePar: "Meriem Abbassi"
  },
  {
    id: "ACH-2026-002",
    date: "2026-07-22",
    ref: "ACH-REF-8802",
    fournisseur: "SterileHealth International",
    articles: "Autoclave Vapeur 150L (x1), Kits de Suture (x100)",
    impot: "20%",
    total: "120 000 MAD",
    paye: "En cours",
    creePar: "Khalid Benjelloun"
  }
];

// Liste des Ventes
const initialSales = [
  {
    id: "VTE-2026-001",
    date: "2026-07-18",
    ref: "VTE-REF-9901",
    client: "CHU Ibn Rochd - Casablanca",
    articles: "Échographe Doppler 4D (x1)",
    impot: "20%",
    total: "384 000 MAD",
    paye: "Oui",
    creePar: "Youssef El Amrani",
    livraison: "Expédiée"
  },
  {
    id: "VTE-2026-002",
    date: "2026-07-21",
    ref: "VTE-REF-9902",
    client: "Clinique Internationale de Marrakech",
    articles: "Respirateur de Réanimation (x1), Kits Suture (x50)",
    impot: "20%",
    total: "235 000 MAD",
    paye: "En attente",
    creePar: "Imane Benali",
    livraison: "En préparation"
  }
];

// Liste des Livraisons
const initialDeliveries = [
  {
    id: "LIV-2026-001",
    date: "2026-07-19",
    reference: "BL-2026-001",
    client: "CHU Ibn Rochd - Casablanca",
    adresse: "Service Radiologie, Bd 18 Janvier, Casablanca",
    livreA: "Dr. Alami Rachid",
    livrePar: "Chokri Transport Express",
    recuPar: "Chef de Stock - M. Berrada"
  },
  {
    id: "LIV-2026-002",
    date: "2026-07-22",
    reference: "BL-2026-002",
    client: "Clinique Internationale de Marrakech",
    adresse: "Lotissement Gueliz, Marrakech",
    livreA: "Mme Karima Benjelloun",
    livrePar: "MHS Logistique Interne",
    recuPar: "Réceptionnaire - M. Hamid"
  }
];

// Liste de départ des appels d'offres
const initialTenders = [
  {
    id: "AO-2026-0143",
    objet: "Fourniture de dispositifs médicaux à usage unique pour le bloc opératoire",
    maitreOuvrage: "Ministère de la Santé",
    secteur: "Public",
    clientFinal: "CHU Ibn Rochd - Casablanca",
    datePublication: "02/07/2026",
    dateLimite: "19/07/2026",
    categorisation: "Dispositifs à usage unique",
    affectation: "Meriem Abbassi",
    similarityScore: 92,
    priorite: "Élevée",
    statut: "Dossier en préparation", 
    workflowStep: 3,
    isFavorite: true,
    description: "Acquisition de consommables stériles pour chirurgie générale et cardiovasculaire, notamment des seringues de précision, gants en latex stériles, kits de suture et champs opératoires jetables.",
    lots: [
      { id: 1, nom: "Lot 1: Seringues et aiguilles de précision", budget: "150 000 DH" },
      { id: 2, nom: "Lot 2: Gants stériles et gants d'examen", budget: "200 000 DH" },
      { id: 3, nom: "Lot 3: Dispositifs de suture chirurgicale", budget: "350 000 DH" }
    ],
    fichiers: ["CPS_Bloc_Operatoire_v1.pdf", "Avis_Appel_Offre_Signe.pdf"]
  },
  {
    id: "AO-2026-0144",
    objet: "Acquisition de réactifs et consommables de laboratoire",
    maitreOuvrage: "Institut National d'Hygiène",
    secteur: "Public",
    clientFinal: "Institut National d'Hygiène - Rabat",
    datePublication: "28/06/2026",
    dateLimite: "12/07/2026",
    categorisation: "Consommables de laboratoire",
    affectation: "Youssef El Amrani",
    similarityScore: 78,
    priorite: "Moyenne",
    statut: "Analysé",
    workflowStep: 2,
    isFavorite: false,
    description: "Fourniture de réactifs chimiques et biochimiques pour les analyses de routine et de PCR, ainsi que des tubes de prélèvement et pipettes graduées.",
    lots: [
      { id: 1, nom: "Lot unique: Réactifs de biologie moléculaire", budget: "800 000 DH" }
    ],
    fichiers: ["CPS_Labo_Réactifs.pdf"]
  },
  {
    id: "AO-2026-0145",
    objet: "Fourniture de matériel de radiologie et d'imagerie médicale",
    maitreOuvrage: "CHU Mohammed VI de Marrakech",
    secteur: "Public",
    clientFinal: "Hôpital Ar-Razi - Marrakech",
    datePublication: "05/07/2026",
    dateLimite: "25/07/2026",
    categorisation: "Équipements médicaux",
    affectation: "Imane Benali",
    similarityScore: 85,
    priorite: "Élevée",
    statut: "Détecté",
    workflowStep: 1,
    isFavorite: true,
    description: "Acquisition d'un système de radiographie numérique portable et accessoires pour le service des urgences.",
    lots: [
      { id: 1, nom: "Lot 1: Capteur plan numérique", budget: "600 000 DH" },
      { id: 2, nom: "Lot 2: Console de traitement et logiciels", budget: "150 000 DH" }
    ],
    fichiers: ["Cahier_des_charges_radiologie.pdf"]
  },
  {
    id: "AO-2026-0201",
    objet: "Équipements d'imagerie et échographie haute définition",
    maitreOuvrage: "Clinique Internationale de Marrakech (Secteur Privé)",
    secteur: "Privé",
    clientFinal: "Clinique Internationale - Marrakech",
    datePublication: "12/07/2026",
    dateLimite: "04/08/2026",
    categorisation: "Équipements médicaux",
    affectation: "Khalid Benjelloun",
    similarityScore: 88,
    priorite: "Élevée",
    statut: "Détecté",
    workflowStep: 1,
    isFavorite: false,
    description: "Fourniture et installation de deux échographes Doppler couleur 4D pour le département de gynécologie et de cardiologie.",
    lots: [
      { id: 1, nom: "Échographe 4D Gynéco-obstétrique", budget: "450 000 DH" },
      { id: 2, nom: "Échographe Doppler Cardio-vasculaire", budget: "600 000 DH" }
    ],
    fichiers: ["Cahier_Charges_Echographes_CIM.pdf"]
  },
  {
    id: "AO-2026-0202",
    objet: "Fourniture de consommables stériles pour bloc de chirurgie esthétique",
    maitreOuvrage: "Hôpital Privé de Casablanca - Akdital (Secteur Privé)",
    secteur: "Privé",
    clientFinal: "Hôpital Privé de Casablanca",
    datePublication: "14/07/2026",
    dateLimite: "06/08/2026",
    categorisation: "Dispositifs à usage unique",
    affectation: "Youssef El Amrani",
    similarityScore: 91,
    priorite: "Élevée",
    statut: "Détecté",
    workflowStep: 1,
    isFavorite: false,
    description: "Approvisionnement en gants stériles micro-chirurgicaux, fils de suture non résorbables de haute précision, et pansements techniques cicatrisants.",
    lots: [
      { id: 1, nom: "Fils de suture esthétique", budget: "90 000 DH" },
      { id: 2, nom: "Gants chirurgicaux micro", budget: "120 000 DH" }
    ],
    fichiers: ["CPS_Consommables_Akdital.pdf"]
  },
  {
    id: "AO-2026-0146",
    objet: "Achat de médicaments et produits pharmaceutiques",
    maitreOuvrage: "Ministère de la Santé",
    secteur: "Public",
    clientFinal: "Pharmacie Centrale - Casablanca",
    datePublication: "10/07/2026",
    dateLimite: "30/07/2026",
    categorisation: "Produits pharmaceutiques",
    affectation: "Imane Benali",
    similarityScore: 58,
    priorite: "Faible",
    statut: "Détecté",
    workflowStep: 1,
    isFavorite: false,
    description: "Approvisionnement en antibiotiques injectables et solutés massifs pour le compte des hôpitaux publics.",
    lots: [
      { id: 1, nom: "Lot 1: Antibiotiques", budget: "1 200 000 DH" },
      { id: 2, nom: "Lot 2: Solutés et sérums", budget: "400 000 DH" }
    ],
    fichiers: ["CPS_Pharma_2026.pdf"]
  },
  {
    id: "AO-2026-0147",
    objet: "Fourniture de dispositifs de protection individuelle",
    maitreOuvrage: "Ministère de la Santé",
    secteur: "Public",
    clientFinal: "Délégations de la Santé (Régional)",
    datePublication: "25/06/2026",
    dateLimite: "15/07/2026",
    categorisation: "Équipements de protection",
    affectation: "Khalid Benjelloun",
    similarityScore: 64,
    priorite: "Moyenne",
    statut: "Validation",
    workflowStep: 4,
    isFavorite: false,
    description: "Achat de masques chirurgicaux, masques FFP2, visières de protection et blouses jetables pour le personnel soignant.",
    lots: [
      { id: 1, nom: "Lot unique: Équipements de protection individuelle (EPI)", budget: "900 000 DH" }
    ],
    fichiers: ["CPS_EPI_Sante.pdf", "Offre_Technique_MHS.pdf"]
  },
  {
    id: "AO-2026-0148",
    objet: "Maintenance des équipements biomédicaux",
    maitreOuvrage: "CHU Ibn Rochd - Casablanca",
    secteur: "Public",
    clientFinal: "Service de Réanimation - Casablanca",
    datePublication: "01/07/2026",
    dateLimite: "22/07/2026",
    categorisation: "Services",
    affectation: "Meriem Abbassi",
    similarityScore: 45,
    priorite: "Faible",
    statut: "Déposé",
    workflowStep: 5,
    isFavorite: false,
    description: "Prestation de maintenance préventive et curative des respirateurs artificiels et moniteurs multiparamétriques.",
    lots: [
      { id: 1, nom: "Lot unique: Maintenance annuelle respirateurs", budget: "250 000 DH" }
    ],
    fichiers: ["Contrat_Maintenance_Draft.pdf", "Dossier_Final_Depose.pdf"]
  }
];

// Options de solutions proposées pour les marchés perdus
const solutionsPerduesOptions = [
  "Offre 15% moins chère avec meilleur délai",
  "Matériel avec certification complète et SAV inclus",
  "Livraison sous 48h avec stock local",
  "Renforcer références et présentation de l'équipe",
  "Ajuster l'offre technique avec démonstration",
  "Certification ISO 13485 et garantie de 3 ans"
];

// Liste des marchés perdus (MHS) pour le tableau Résultats -> AO perdu
const lostMarketsData = [
  {
    ref: "AO-2026-0125",
    objet: "Fourniture de consommables de laboratoire",
    raison: "Prix plus élevé",
    concurrent: "MedLab SARL",
    solution: "Offre 15% moins chère avec meilleur délai"
  },
  {
    ref: "AO-2026-0108",
    objet: "Équipements médicaux pour bloc opératoire",
    raison: "Spécifications techniques non conformes",
    concurrent: "HealthTech Maroc",
    solution: "Matériel avec certification complète et SAV inclus"
  },
  {
    ref: "AO-2026-0097",
    objet: "Réactifs et produits chimiques",
    raison: "Délai de livraison plus long",
    concurrent: "BioSolutions",
    solution: "Livraison sous 48h avec stock local"
  },
  {
    ref: "AO-2026-0081",
    objet: "Maintenance équipements biomédicaux",
    raison: "Expérience insuffisante référencée",
    concurrent: "TechMed Services",
    solution: "Renforcer références et présentation de l'équipe"
  }
];

// Options pour les marchés gagnés
const solutionsGagneesOptions = [
  "Produits certifiés CE avec livraison rapide",
  "Matériel dernière génération avec formation incluse",
  "Lits électriques haute qualité avec accessoires",
  "Solution complète avec support 24/7",
  "Offre optimisée sur le lot technique majeur"
];

const ameliorationsOptions = [
  "Proposer conditionnement éco-responsable et tarifs dégressifs",
  "Ajouter extension de garantie et contrat de maintenance préventive",
  "Proposer options personnalisées et livraison/installation gratuite",
  "Ajouter module IA d'analyse et tableaux de bord avancés",
  "Renforcer la formation des utilisateurs sur site"
];

// Liste des marchés gagnés (MHS) pour le tableau Résultats -> AO gagné
const wonMarketsData = [
  {
    ref: "AO-2026-0112",
    objet: "Masques et gants médicaux",
    montant: "320 000 MAD",
    solution: "Produits certifiés CE avec livraison rapide",
    amelioration: "Proposer conditionnement éco-responsable et tarifs dégressifs"
  },
  {
    ref: "AO-2026-0099",
    objet: "Équipements de radiologie",
    montant: "1 250 000 MAD",
    solution: "Matériel dernière génération avec formation incluse",
    amelioration: "Ajouter extension de garantie et contrat de maintenance préventive"
  },
  {
    ref: "AO-2026-0087",
    objet: "Lits médicalisés et accessoires",
    montant: "890 000 MAD",
    solution: "Lits électriques haute qualité avec accessoires",
    amelioration: "Proposer options personnalisées et livraison/installation gratuite"
  },
  {
    ref: "AO-2026-0076",
    objet: "Solutions informatiques hospitalières",
    montant: "2 100 000 MAD",
    solution: "Solution complète avec support 24/7",
    amelioration: "Ajouter module IA d'analyse et tableaux de bord avancés"
  }
];

// Performances individuelles des commerciaux
const commercialPerformances = [
  { nom: "Meriem Abbassi", realises: 42, gagnes: 24, perdus: 18, montantGagne: "2 450 000 MAD", montantPerdu: "1 650 000 MAD", taux: 57, color: "var(--success-color)" },
  { nom: "Youssef El Amrani", realises: 35, gagnes: 18, perdus: 17, montantGagne: "1 780 000 MAD", montantPerdu: "1 420 000 MAD", taux: 51, color: "var(--success-color)" },
  { nom: "Imane Benali", realises: 28, gagnes: 12, perdus: 16, montantGagne: "1 210 000 MAD", montantPerdu: "1 350 000 MAD", taux: 43, color: "var(--warning-color)" },
  { nom: "Khalid Benjelloun", realises: 23, gagnes: 8, perdus: 15, montantGagne: "805 000 MAD", montantPerdu: "900 000 MAD", taux: 35, color: "var(--danger-color)" }
];

// Appels d'offres en attente de synchronisation automatique au chargement (du site marchespublics.gov.ma)
const autoGovTenders = [
  {
    id: "AO-2026-0151",
    objet: "Achat de masques de protection et gel hydroalcoolique",
    maitreOuvrage: "Ministère de la Santé",
    secteur: "Public",
    clientFinal: "Hôpitaux Régionaux du Maroc",
    datePublication: "19/07/2026",
    dateLimite: "10/08/2026",
    categorisation: "Équipements de protection",
    description: "Acquisition de 1 000 000 de masques chirurgicaux 3 plis et 10 000 flacons de solution hydroalcoolique pour la protection des établissements régionaux.",
    lots: [{ id: 1, nom: "Lot unique: Masques et gel", budget: "400 000 DH" }],
    fichiers: ["CPS_Masques_Gel_v2.pdf"]
  },
  {
    id: "AO-2026-0152",
    objet: "Fourniture d'autoclaves de stérilisation pour blocs chirurgicaux",
    maitreOuvrage: "CHU Hassan II Fès",
    secteur: "Public",
    clientFinal: "Bloc opératoire Central - Fès",
    datePublication: "18/07/2026",
    dateLimite: "12/08/2026",
    categorisation: "Stérilisation",
    description: "Installation et mise en service d'autoclaves de stérilisation par la vapeur d'eau saturée pour blocs chirurgicaux.",
    lots: [{ id: 1, nom: "Lot 1: Autoclave à vapeur 150L", budget: "950 000 DH" }],
    fichiers: ["CPS_Stérilisateur_Fes.pdf"]
  },
  {
    id: "AO-2026-0153",
    objet: "Acquisition de consommables pour dialyse péritonéale",
    maitreOuvrage: "Hôpital Militaire d'Instruction Mohammed V",
    secteur: "Public",
    clientFinal: "Service de Néphrologie - Rabat",
    datePublication: "17/07/2026",
    dateLimite: "08/08/2026",
    categorisation: "Consommables spécialisés",
    description: "Fourniture de lignes et kits de dialyse péritonéale pour insuffisants rénaux à domicile ou hospitalisés.",
    lots: [{ id: 1, nom: "Lot unique: Consommables dialyse", budget: "750 000 DH" }],
    fichiers: ["CPS_Dialyse_Militaire.pdf"]
  },
  {
    id: "AO-2026-0203",
    objet: "Fourniture de dispositifs médicaux jetables pour blocs opératoires",
    maitreOuvrage: "Hôpital Privé d'Agadir - Akdital (Secteur Privé)",
    secteur: "Privé",
    clientFinal: "Hôpital Privé d'Agadir",
    datePublication: "19/07/2026",
    dateLimite: "15/08/2026",
    categorisation: "Dispositifs à usage unique",
    description: "Acquisition de trousses d'anesthésie, seringues autobloquantes et gants chirurgicaux de protection renforcée pour l'établissement privé d'Agadir.",
    lots: [{ id: 1, nom: "Trousses et seringues", budget: "210 000 DH" }],
    fichiers: ["CPS_Bloc_Agadir_Akdital.pdf"]
  }
];
