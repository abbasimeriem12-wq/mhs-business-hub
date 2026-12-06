// app.js - Logique et interactivité de MHS Platform avec gestion complète Produit, Achats/Ventes, Favoris, Stock & Autocomplete

// State global
let tenders = [];
let usersList = [];
let suppliersList = [];
let productsList = [];
let purchasesList = [];
let salesList = [];
let deliveriesList = [];
let lostMarkets = [];
let wonMarkets = [];
let recentlyViewedIds = [];

let selectedTenderId = "AO-2026-0143";
let currentSection = "accueil";
let activeUser = null;
let isPerformanceUnlocked = false;
let isApiMode = false;
let roundRobinIndex = 0;
let currentPageAOs = 1;
const itemsPerPageAOs = 10;

// Produits temporaires du formulaire Achat (Image 2)
let currentAchatItems = [];

// Initialisation au chargement de la page
window.addEventListener("DOMContentLoaded", () => {
  initApp();
});

async function initApp() {
  await detectApiMode();
  await refreshData();
  
  // Utilisateur par défaut
  activeUser = usersList.find(u => u.nom === "Meriem Abbassi") || usersList[0];
  renderSidebarProfile();
  
  // Initialisation de la navigation
  setupSidebarNavigation();
  setupSubTabsNavigation();
  
  // Rendu de toutes les interfaces
  renderTendersTable();
  renderFilters();
  renderSelectedTenderDetails();
  renderUsersTable();
  renderSuppliersTable();
  renderProductsTable();
  renderPurchasesTable();
  renderSalesTable();
  renderDeliveriesTable();
  renderStockTable();
  renderLostMarketsTable();
  renderWonMarketsTable();
  renderPerformanceTable();
  
  // Écouteurs de formulaires et composants
  setupFormListeners();
  setupProductImport();
  setupWysiwygEditor();

  // Lancement du scraper automatique après 2s
  setTimeout(runAutomaticScraping, 2000);
}

// 1. DÉTECTION DU MODE BACKEND API
async function detectApiMode() {
  try {
    const res = await fetch('/api/tenders');
    if (res.ok) {
      isApiMode = true;
      console.log("✅ Serveur API Python actif.");
    }
  } catch (e) {
    isApiMode = false;
    console.log("ℹ️ Mode simulation local actif (localStorage).");
  }
}

// Récupération des données depuis LocalStorage ou variables de secours
async function refreshData() {
  if (isApiMode) {
    try {
      const resTenders = await fetch('/api/tenders');
      tenders = await resTenders.json();
      const resUsers = await fetch('/api/users');
      usersList = await resUsers.json();
      return;
    } catch (e) {
      console.error("Erreur API. Repli sur le stockage local.", e);
    }
  }

  // Initialisation localStorage
  if (!localStorage.getItem("mhs_tenders")) {
    localStorage.setItem("mhs_tenders", JSON.stringify(initialTenders));
  }
  if (!localStorage.getItem("mhs_users")) {
    localStorage.setItem("mhs_users", JSON.stringify(appUsers));
  }
  if (!localStorage.getItem("mhs_suppliers")) {
    localStorage.setItem("mhs_suppliers", JSON.stringify(initialSuppliers));
  }
  if (!localStorage.getItem("mhs_products")) {
    localStorage.setItem("mhs_products", JSON.stringify(initialProducts));
  }
  if (!localStorage.getItem("mhs_purchases")) {
    localStorage.setItem("mhs_purchases", JSON.stringify(initialPurchases));
  }
  if (!localStorage.getItem("mhs_sales")) {
    localStorage.setItem("mhs_sales", JSON.stringify(initialSales));
  }
  if (!localStorage.getItem("mhs_deliveries")) {
    localStorage.setItem("mhs_deliveries", JSON.stringify(initialDeliveries));
  }
  if (!localStorage.getItem("mhs_lost")) {
    localStorage.setItem("mhs_lost", JSON.stringify(lostMarketsData));
  }
  if (!localStorage.getItem("mhs_won")) {
    localStorage.setItem("mhs_won", JSON.stringify(wonMarketsData));
  }

  tenders = JSON.parse(localStorage.getItem("mhs_tenders")) || [...initialTenders];
  usersList = JSON.parse(localStorage.getItem("mhs_users")) || [...appUsers];
  suppliersList = JSON.parse(localStorage.getItem("mhs_suppliers")) || [...initialSuppliers];
  productsList = JSON.parse(localStorage.getItem("mhs_products")) || [...initialProducts];
  purchasesList = JSON.parse(localStorage.getItem("mhs_purchases")) || [...initialPurchases];
  salesList = JSON.parse(localStorage.getItem("mhs_sales")) || [...initialSales];
  deliveriesList = JSON.parse(localStorage.getItem("mhs_deliveries")) || [...initialDeliveries];
  lostMarkets = JSON.parse(localStorage.getItem("mhs_lost")) || [...lostMarketsData];
  wonMarkets = JSON.parse(localStorage.getItem("mhs_won")) || [...wonMarketsData];
}

function persistData(key, data) {
  if (!isApiMode) {
    localStorage.setItem(key, JSON.stringify(data));
  }
}

// 2. RENDU PROFIL ET NAVIGATION
function renderSidebarProfile() {
  if (!activeUser) return;
  document.getElementById("active-user-avatar").textContent = activeUser.photo;
  document.getElementById("active-user-name").textContent = activeUser.nom;
  document.getElementById("active-user-role").textContent = activeUser.role;
}

function setupSidebarNavigation() {
  document.querySelectorAll(".sidebar .menu-item").forEach(item => {
    item.addEventListener("click", (e) => {
      e.preventDefault();
      const targetSection = item.getAttribute("data-section");
      
      document.querySelectorAll(".sidebar .menu-item").forEach(m => m.classList.remove("active"));
      item.classList.add("active");

      document.querySelectorAll(".content-section").forEach(sec => sec.classList.remove("active"));
      const sectionEl = document.getElementById(`section-${targetSection}`);
      if (sectionEl) {
        sectionEl.classList.add("active");
      }
      
      currentSection = targetSection;

      if (targetSection === 'catalogue-mhs') {
        loadMhsCatalog();
      } else if (targetSection === 'memoire-ia') {
        loadAgentMemory();
      }
    });
  });
}


function setupSubTabsNavigation() {
  document.querySelectorAll(".horizontal-menu").forEach(menu => {
    menu.querySelectorAll(".h-menu-item").forEach(tab => {
      tab.addEventListener("click", () => {
        const tabId = tab.getAttribute("data-tab");
        
        menu.querySelectorAll(".h-menu-item").forEach(t => t.classList.remove("active"));
        tab.classList.add("active");

        const parentSection = tab.closest(".content-section");
        parentSection.querySelectorAll(".tab-sub-content").forEach(content => {
          content.classList.remove("active");
        });
        
        const targetContent = document.getElementById(`tab-content-${tabId}`);
        if (targetContent) {
          targetContent.classList.add("active");
        }
      });
    });
  });
}

// 3. UTILISATEURS (AVEC 12 RÔLES)
function renderUsersTable() {
  const tbody = document.getElementById("users-table-body");
  if (!tbody) return;
  tbody.innerHTML = "";

  usersList.forEach(u => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td><div class="profile-avatar" style="width:32px; height:32px; font-size:12px;">${u.photo || 'US'}</div></td>
      <td><strong>${u.nom}</strong></td>
      <td>${u.email}</td>
      <td><span class="badge badge-info">${u.role}</span></td>
      <td><span class="badge ${u.status === 'Actif' ? 'badge-success' : 'badge-danger'}">${u.status}</span></td>
      <td>${u.disponible ? '✓ Oui' : '✗ Non'}</td>
      <td>
        <button class="btn-edit" onclick="editUser('${u.id}')">Modifier</button>
        <button class="btn-danger" onclick="deleteUser('${u.id}')">Supprimer</button>
      </td>
    `;
    tbody.appendChild(tr);
  });
}

window.editUser = function(id) {
  const user = usersList.find(u => u.id === id);
  if (!user) return;

  document.getElementById("edit-user-id").value = user.id;
  document.getElementById("user-name").value = user.nom;
  document.getElementById("user-email").value = user.email;
  document.getElementById("user-role").value = user.role;
  document.getElementById("user-dispo").value = user.disponible ? "true" : "false";
  document.getElementById("user-form-title").textContent = `Modifier le profil — ${user.nom}`;

  // Basculer vers l'onglet Ajouter/Modifier
  const userSection = document.getElementById("section-utilisateurs");
  userSection.querySelectorAll(".h-menu-item").forEach(b => b.classList.remove("active"));
  document.getElementById("tab-btn-user-add").classList.add("active");
  userSection.querySelectorAll(".tab-sub-content").forEach(c => c.classList.remove("active"));
  document.getElementById("tab-content-users-add").classList.add("active");
};

window.deleteUser = function(id) {
  if (confirm("Voulez-vous vraiment supprimer cet utilisateur ?")) {
    usersList = usersList.filter(u => u.id !== id);
    persistData("mhs_users", usersList);
    renderUsersTable();
  }
};

// 4. FOURNISSEURS
function renderSuppliersTable() {
  const tbody = document.getElementById("suppliers-table-body");
  const achSelect = document.getElementById("ach-fournisseur");
  const prodSelect = document.getElementById("p-fournisseur");
  
  if (tbody) {
    tbody.innerHTML = "";
    suppliersList.forEach(s => {
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td><strong>${s.code}</strong></td>
        <td>${s.nom}</td>
        <td>${s.email}</td>
        <td>${s.telephone}</td>
        <td>${s.adresse}</td>
        <td>
          <button class="btn-danger" onclick="deleteSupplier('${s.id}')">Supprimer</button>
        </td>
      `;
      tbody.appendChild(tr);
    });
  }

  // Mise à jour des sélecteurs de fournisseurs dans Achats et Produits
  if (achSelect) {
    achSelect.innerHTML = '<option value="">Fournisseurs</option>' + suppliersList.map(s => `<option value="${s.nom}">${s.nom}</option>`).join('');
  }
  if (prodSelect) {
    prodSelect.innerHTML = suppliersList.map(s => `<option value="${s.nom}">${s.nom}</option>`).join('');
  }
}

window.deleteSupplier = function(id) {
  if (confirm("Supprimer ce fournisseur ?")) {
    suppliersList = suppliersList.filter(s => s.id !== id);
    persistData("mhs_suppliers", suppliersList);
    renderSuppliersTable();
  }
};

// 5. APPELS D'OFFRES (AVEC FAVORIS ET RÉCEMMENT VUS)
function renderTendersTable() {
  const tbody = document.getElementById("tenders-table-body");
  const tbodyFav = document.getElementById("tenders-fav-table-body");
  const tbodyRec = document.getElementById("tenders-rec-table-body");

  if (tbody) tbody.innerHTML = "";
  if (tbodyFav) tbodyFav.innerHTML = "";
  if (tbodyRec) tbodyRec.innerHTML = "";

  const renderRow = (t, container) => {
    const tr = document.createElement("tr");
    const isFav = t.isFavorite ? true : false;
    
    tr.innerHTML = `
      <td style="text-align:center;">
        <button class="btn-star ${isFav ? 'active' : ''}" onclick="toggleFavorite(event, '${t.id}')">★</button>
      </td>
      <td>
        <a href="#" onclick="viewTenderDetails(event, '${t.id}')" style="color:var(--accent-color); font-weight:600; text-decoration:none;">
          ${t.objet}
        </a>
      </td>
      <td>${t.maitreOuvrage}</td>
      <td>${t.dateLimite}</td>
      <td><span class="badge badge-info">${t.categorisation}</span></td>
      <td><strong>${t.similarityScore}%</strong></td>
      <td><span class="badge ${t.priorite === 'Élevée' ? 'badge-danger' : 'badge-warning'}">${t.priorite}</span></td>
      <td>${t.affectation || 'Non affecté'}</td>
    `;
    container.appendChild(tr);
  };

  const searchInput = document.getElementById("filter-search");
  const searchVal = searchInput ? searchInput.value.toLowerCase() : "";
  const catFilter = document.getElementById("filter-cat")?.value || "Toutes";
  const secteurFilter = document.getElementById("filter-secteur")?.value || "Tous";
  const moFilter = document.getElementById("filter-mo")?.value || "Tous";

  const filteredAOs = tenders.filter(t => {
    const matchSearch = !searchVal || t.objet.toLowerCase().includes(searchVal);
    const matchCat = catFilter === "Toutes" || t.categorisation === catFilter;
    const matchSecteur = secteurFilter === "Tous" || (t.secteur && t.secteur === secteurFilter);
    const matchMo = moFilter === "Tous" || t.maitreOuvrage === moFilter;
    return matchSearch && matchCat && matchMo && matchSecteur;
  });

  if (tbody) {
    const startIndex = (currentPageAOs - 1) * itemsPerPageAOs;
    const endIndex = startIndex + itemsPerPageAOs;
    const paginatedAOs = filteredAOs.slice(startIndex, endIndex);

    paginatedAOs.forEach(t => renderRow(t, tbody));
    renderAOPagination(filteredAOs.length);
  }

  tenders.forEach(t => {
    if (tbodyFav && t.isFavorite) renderRow(t, tbodyFav);
  });

  if (tbodyRec) {
    recentlyViewedIds.forEach(id => {
      const t = tenders.find(item => item.id === id);
      if (t) renderRow(t, tbodyRec);
    });
  }

  const countSpan = document.getElementById("tenders-count");
  if (countSpan) countSpan.textContent = `${filteredAOs.length} appels d'offre`;
}

window.changePageAOs = function(page) {
  currentPageAOs = page;
  renderTendersTable();
};

function renderAOPagination(totalItems) {
  const container = document.getElementById("ao-pagination");
  if (!container) return;
  container.innerHTML = "";
  
  const totalPages = Math.ceil(totalItems / itemsPerPageAOs);
  if (totalPages <= 1) return;

  for (let i = 1; i <= totalPages; i++) {
    const btn = document.createElement("button");
    btn.textContent = i;
    btn.className = currentPageAOs === i ? "btn-primary" : "btn-secondary";
    btn.style.padding = "4px 10px";
    btn.onclick = () => changePageAOs(i);
    container.appendChild(btn);
  }
}

window.toggleFavorite = function(e, id) {
  e.stopPropagation();
  const tender = tenders.find(t => t.id === id);
  if (tender) {
    tender.isFavorite = !tender.isFavorite;
    persistData("mhs_tenders", tenders);
    renderTendersTable();
  }
};

window.viewTenderDetails = function(e, id) {
  e.preventDefault();
  selectedTenderId = id;
  if (!recentlyViewedIds.includes(id)) {
    recentlyViewedIds.unshift(id);
    if (recentlyViewedIds.length > 10) recentlyViewedIds.pop();
  }

  renderSelectedTenderDetails();
  renderTendersTable();

  // Déclencher le chargement des données Agent IA
  loadAgentAnalysis(id);
  const t = tenders.find(item => item.id === id);
  if (t) renderDceFilesBadges(t.fichiers);

  // Basculer vers l'onglet Détails
  const section = document.getElementById("section-appels-offre");
  section.querySelectorAll(".h-menu-item").forEach(b => b.classList.remove("active"));
  document.getElementById("tab-btn-ao-details").classList.add("active");
  section.querySelectorAll(".tab-sub-content").forEach(c => c.classList.remove("active"));
  document.getElementById("tab-content-ao-details").classList.add("active");
};


function renderSelectedTenderDetails() {
  const tender = tenders.find(t => t.id === selectedTenderId) || tenders[0];
  if (!tender) return;

  // 1. Détails AO
  const containerDetails = document.getElementById("tab-content-ao-details");
  if (containerDetails) {
    containerDetails.innerHTML = `
      <div class="modern-form-card" style="margin-bottom: 24px;">
        <div class="form-card-header" style="display:flex; justify-content:space-between; align-items:center;">
          <span>${tender.id} — ${tender.objet}</span>
          <button class="btn-star ${tender.isFavorite ? 'active' : ''}" onclick="toggleFavorite(event, '${tender.id}')" style="font-size:24px;">
            ${tender.isFavorite ? '★' : '☆'}
          </button>
        </div>
        <div class="dashboard-row" style="display:grid; grid-template-columns:1fr 1fr; gap:24px; margin-bottom:20px;">
          <div class="info-cell">
            <label style="font-size:11px; font-weight:700; color:#64748b;">MAÎTRE D'OUVRAGE</label>
            <div style="font-size:14px; font-weight:600; color:#0f172a; margin-top:4px;">${tender.maitreOuvrage}</div>
          </div>
          <div class="info-cell">
            <label style="font-size:11px; font-weight:700; color:#64748b;">SECTEUR</label>
            <div style="font-size:14px; font-weight:600; color:#0f172a; margin-top:4px;"><span class="badge badge-info">${tender.secteur}</span></div>
          </div>
          <div class="info-cell">
            <label style="font-size:11px; font-weight:700; color:#64748b;">CLIENT FINAL</label>
            <div style="font-size:14px; font-weight:600; color:#0f172a; margin-top:4px;">${tender.clientFinal}</div>
          </div>
          <div class="info-cell">
            <label style="font-size:11px; font-weight:700; color:#64748b;">DATE LIMITE</label>
            <div style="font-size:14px; font-weight:600; color:#dc2626; margin-top:4px;">${tender.dateLimite}</div>
          </div>
        </div>
        <div class="info-cell" style="background:#f8fafc; padding:16px; border-radius:8px; border:1px solid #e2e8f0;">
          <label style="font-size:11px; font-weight:700; color:#64748b; margin-bottom:8px; display:block;">DESCRIPTION COMPLÈTE</label>
          <div style="font-size:13px; line-height:1.6; color:#334155;">${tender.description}</div>
        </div>
      </div>
    `;
  }

  // 2. Lots
  const containerLots = document.getElementById("tab-content-ao-lots");
  if (containerLots) {
    let lotsHtml = '<div class="info-card"><div class="info-card-title">Lots du Marché</div>';
    if (tender.lots && tender.lots.length > 0) {
      lotsHtml += '<div style="display:grid; grid-template-columns:1fr; gap:12px;">';
      tender.lots.forEach(lot => {
        lotsHtml += `
          <div style="border:1px solid #e2e8f0; border-radius:8px; padding:16px; display:flex; justify-content:space-between; align-items:center; background:#f8fafc;">
            <div>
              <div style="font-size:12px; font-weight:700; color:#0284c7; margin-bottom:4px;">LOT N°${lot.id}</div>
              <div style="font-size:14px; font-weight:600; color:#0f172a;">${lot.nom}</div>
            </div>
            <div style="text-align:right;">
              <div style="font-size:11px; font-weight:700; color:#64748b; margin-bottom:4px;">BUDGET ESTIMATIF</div>
              <div style="font-size:15px; font-weight:800; color:#16a34a;">${lot.budget || 'Non spécifié'}</div>
            </div>
          </div>
        `;
      });
      lotsHtml += '</div>';
    } else {
      lotsHtml += '<p style="font-size:13px; color:#64748b;">Aucun lot détaillé pour cet appel d\'offres.</p>';
    }
    lotsHtml += '</div>';
    containerLots.innerHTML = lotsHtml;
  }

  // 3. Fichiers
  const containerFilesList = document.getElementById("uploaded-files-list");
  if (containerFilesList) {
    let html = "";
    const files = Array.isArray(tender.fichiers)
        ? tender.fichiers
        : [];

    if (files.length === 0) {
        html = `
            <div style="
                padding:30px;
                text-align:center;
                border:2px dashed #cbd5e1;
                border-radius:10px;
                color:#64748b;
            ">
                Aucun document attaché.
            </div>
        `;
    } else {
        files.forEach(file => {
            const filename =
                typeof file === "string"
                ? file
                : file.nom;

            const extension = filename.split(".").pop().toLowerCase();

            let icon = "📄";

            if (extension === "pdf")
                icon = "📕";
            else if (["doc","docx"].includes(extension))
                icon = "📘";
            else if (["xls","xlsx"].includes(extension))
                icon = "📗";
            else if (["zip","rar","7z"].includes(extension))
                icon = "🗜️";
            else if (["jpg","jpeg","png"].includes(extension))
                icon = "🖼️";

            html += `
            <div
                style="
                    display:flex;
                    justify-content:space-between;
                    align-items:center;
                    margin-bottom:10px;
                    padding:14px;
                    border:1px solid #e2e8f0;
                    border-radius:8px;
                    background:white;
                ">

                <div style="display:flex;align-items:center;gap:15px;">

                    <div style="font-size:28px;">
                        ${icon}
                    </div>

                    <div>

                        <div
                            style="
                                font-weight:700;
                                color:#0f172a;
                            ">
                            ${filename}
                        </div>

                        <div
                            style="
                                font-size:12px;
                                color:#64748b;
                            ">
                            Document du DCE
                        </div>

                    </div>

                </div>

                <button
                    class="btn-primary"
                    onclick="window.open('/api/dce?id=${encodeURIComponent(tender.id)}&file=${encodeURIComponent(filename)}','_blank')">

                    Ouvrir

                </button>

            </div>
            `;
        });
    }

    containerFilesList.innerHTML = html;
  }

  // 4. Workflow
  const containerWorkflow = document.getElementById("tab-content-ao-workflow");
  if (containerWorkflow) {
    const steps = [
      { id: 1, nom: "Détection" },
      { id: 2, nom: "Analyse" },
      { id: 3, nom: "Dossier en préparation" },
      { id: 4, nom: "Validation" },
      { id: 5, nom: "Déposé" }
    ];
    let currentStep = tender.workflowStep || 1;
    
    let wfHtml = '<div class="modern-form-card"><div class="form-card-header">Workflow de traitement du dossier</div>';
    wfHtml += '<div class="workflow-stepper" style="display:flex; justify-content:space-between; margin-top:30px; position:relative;">';
    
    // Ligne de fond
    wfHtml += '<div style="position:absolute; top:20px; left:5%; right:5%; height:2px; background:#e2e8f0; z-index:1;"></div>';
    
    steps.forEach((step, index) => {
      const isCompleted = step.id <= currentStep;
      const isActive = step.id === currentStep;
      const color = isCompleted ? '#0284c7' : '#e2e8f0';
      const textColor = isCompleted ? '#0f172a' : '#94a3b8';
      const fontWeight = isActive ? '800' : '600';
      
      wfHtml += `
        <div style="position:relative; z-index:2; display:flex; flex-direction:column; align-items:center; gap:12px; width:20%;">
          <div style="width:40px; height:40px; border-radius:50%; background:${isCompleted ? '#0284c7' : 'white'}; border:2px solid ${color}; display:flex; align-items:center; justify-content:center; color:${isCompleted ? 'white' : '#94a3b8'}; font-weight:700; transition:all 0.3s ease;">
            ${isCompleted ? '✓' : step.id}
          </div>
          <div style="font-size:12px; font-weight:${fontWeight}; color:${textColor}; text-align:center;">${step.nom}</div>
        </div>
      `;
    });
    wfHtml += '</div>';
    
    wfHtml += `
      <div style="margin-top:40px; display:flex; justify-content:flex-end; gap:12px; border-top:1px solid #e2e8f0; padding-top:20px;">
        <button class="btn-secondary" onclick="updateWorkflow(-1)">Étape précédente</button>
        <button class="btn-primary" onclick="updateWorkflow(1)">Valider et passer à l'étape suivante</button>
      </div>
    </div>`;
    
    containerWorkflow.innerHTML = wfHtml;
  }
}

window.updateWorkflow = function(direction) {
  const tender = tenders.find(t => t.id === selectedTenderId);
  if (!tender) return;
  
  if (!tender.workflowStep) tender.workflowStep = 1;
  tender.workflowStep += direction;
  
  if (tender.workflowStep < 1) tender.workflowStep = 1;
  if (tender.workflowStep > 5) tender.workflowStep = 5;
  
  persistData("mhs_tenders", tenders);
  renderSelectedTenderDetails();
};


function renderFilters() {
  const catSelect = document.getElementById("filter-cat");
  if (!catSelect) return;
  const categories = Array.from(new Set(tenders.map(t => t.categorisation)));
  catSelect.innerHTML = '<option value="Toutes">Toutes</option>' + categories.map(c => `<option value="${c}">${c}</option>`).join('');
}

// 6. PRODUITS (Catalogue complet Image 1)
function renderProductsTable() {
  const tbody = document.getElementById("products-table-body");
  if (!tbody) return;
  tbody.innerHTML = "";

  const catFilter = document.getElementById("prd-filter-cat")?.value || "Toutes";
  const typeFilter = document.getElementById("prd-filter-type")?.value || "Tous";
  const searchVal = document.getElementById("prd-search-input")?.value.toLowerCase() || "";

  const filtered = productsList.filter(p => {
    const matchCat = catFilter === "Toutes" || p.categorie === catFilter;
    const matchType = typeFilter === "Tous" || p.type === typeFilter;
    const matchSearch = !searchVal || p.ref.toLowerCase().includes(searchVal) || p.designation.toLowerCase().includes(searchVal);
    return matchCat && matchType && matchSearch;
  });

  filtered.forEach(p => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td><strong>${p.ref}</strong></td>
      <td>${p.designation}</td>
      <td><span class="badge badge-info">${p.type}</span></td>
      <td>${p.categorie}</td>
      <td>${p.fournisseur || 'N/A'}</td>
      <td><strong>${p.prixUnitaire ? p.prixUnitaire + ' MAD' : '-'}</strong></td>
      <td>
        <div style="font-size:11px; color:var(--text-muted);">${p.designationTechnique || '-'}</div>
        <div style="font-size:11px; font-weight:600;">${p.designationCommerciale || '-'}</div>
      </td>
      <td>${p.magasin || 'Central'}</td>
      <td><span class="badge badge-warning">${p.modeTracabilite || 'Sans traçabilité'}</span></td>
      <td>
        <button class="btn-edit" onclick="editProduct('${p.id}')">Modifier</button>
        <button class="btn-danger" onclick="deleteProduct('${p.id}')">Supprimer</button>
      </td>
    `;
    tbody.appendChild(tr);
  });
}

window.editProduct = function(id) {
  const p = productsList.find(item => item.id === id);
  if (!p) return;

  document.getElementById("edit-prod-id").value = p.id;
  document.getElementById("p-ref").value = p.ref;
  document.getElementById("p-designation").value = p.designation;
  document.getElementById("p-type").value = p.type;
  document.getElementById("p-categorie").value = p.categorie;
  document.getElementById("p-fournisseur").value = p.fournisseur || "";
  document.getElementById("p-seuil").value = p.seuilAlerte || 5;
  document.getElementById("p-prix-unit").value = p.prixUnitaire || "";
  document.getElementById("p-prix-achat").value = p.prixAchat || "";
  document.getElementById("p-gamme").value = p.gamme || "";
  document.getElementById("p-marque").value = p.marque || "";
  document.getElementById("p-origine").value = p.origine || "";
  document.getElementById("p-modele").value = p.modele || "";
  document.getElementById("p-desig-tech").value = p.designationTechnique || "";
  document.getElementById("p-desig-comm").value = p.designationCommerciale || "";
  document.getElementById("p-magasin").value = p.magasin || "";
  document.getElementById("p-quantite").value = p.quantiteStock || 10;
  document.getElementById("p-description").value = p.description || "";

  const radios = document.getElementsByName("modeTracabilite");
  radios.forEach(r => {
    if (r.value === p.modeTracabilite) r.checked = true;
  });

  // Basculer vers l'onglet Ajouter Produit
  const section = document.getElementById("section-produit");
  section.querySelectorAll(".h-menu-item").forEach(b => b.classList.remove("active"));
  document.getElementById("tab-btn-prd-add").classList.add("active");
  section.querySelectorAll(".tab-sub-content").forEach(c => c.classList.remove("active"));
  document.getElementById("tab-content-prd-add").classList.add("active");
};

window.deleteProduct = function(id) {
  if (confirm("Voulez-vous supprimer ce produit du catalogue ?")) {
    productsList = productsList.filter(p => p.id !== id);
    persistData("mhs_products", productsList);
    renderProductsTable();
    renderStockTable();
  }
};

// 7. IMPORTATION DU CATALOGUE (PDF / EXCEL)
function setupProductImport() {
  const dropZone = document.getElementById("import-drop-zone");
  const fileInput = document.getElementById("import-file-input");

  if (!dropZone || !fileInput) return;

  fileInput.addEventListener("change", (e) => {
    if (e.target.files.length > 0) {
      handleProductFileImport(e.target.files[0]);
    }
  });

  document.getElementById("btn-confirm-import")?.addEventListener("click", () => {
    // Ajouter les produits démo importés dans productsList
    const demoImport = [
      {
        id: `PRD-IMP-${Date.now()}-1`,
        ref: "REF-IMP-8801",
        designation: "Système de Monitoring Patient 6 Paramètres",
        type: "EQUIPEMENT",
        categorie: "blocs operatoires/neomatologie/reanimation",
        fournisseur: "MedTech Maroc SARL",
        seuilAlerte: 2,
        prixUnitaire: 75000,
        prixAchat: 55000,
        modeTracabilite: "Par numéro de série",
        description: "Moniteur multiparamétrique pour soins intensifs.",
        designationTechnique: "Ecran tactile 12 pouces avec ECG, SpO2, NIBP",
        magasin: "Magasin Central A1",
        quantiteStock: 8
      },
      {
        id: `PRD-IMP-${Date.now()}-2`,
        ref: "REF-IMP-8802",
        designation: "Automate de Biochimie Clinique 400T/H",
        type: "EQUIPEMENT",
        categorie: "automatisation pharmacie",
        fournisseur: "BioCare Systems",
        seuilAlerte: 1,
        prixUnitaire: 210000,
        prixAchat: 160000,
        modeTracabilite: "Par lot",
        description: "Analyseur automatique haute vitesse pour laboratoire.",
        designationTechnique: "Système optique à photométrie directe",
        magasin: "Magasin Labo B1",
        quantiteStock: 3
      }
    ];

    productsList.push(...demoImport);
    persistData("mhs_products", productsList);
    renderProductsTable();
    renderStockTable();

    alert("✓ Importation réussie ! Nouveaux produits ajoutés au catalogue.");
    document.getElementById("import-preview-container").style.display = "none";
  });
}

function handleProductFileImport(file) {
  const previewBox = document.getElementById("import-preview-container");
  const previewBody = document.getElementById("import-preview-body");
  
  if (previewBox && previewBody) {
    previewBody.innerHTML = `
      <tr>
        <td>REF-IMP-8801</td>
        <td>Système de Monitoring Patient 6 Paramètres</td>
        <td><span class="badge badge-info">EQUIPEMENT</span></td>
        <td>blocs operatoires/neomatologie/reanimation</td>
        <td>75 000 MAD</td>
      </tr>
      <tr>
        <td>REF-IMP-8802</td>
        <td>Automate de Biochimie Clinique 400T/H</td>
        <td><span class="badge badge-info">EQUIPEMENT</span></td>
        <td>automatisation pharmacie</td>
        <td>210 000 MAD</td>
      </tr>
    `;
    previewBox.style.display = "block";
  }
}

// 8. ACHATS / VENTES & LIVRAISONS
function renderPurchasesTable() {
  const tbody = document.getElementById("achats-table-body");
  if (!tbody) return;
  tbody.innerHTML = "";

  purchasesList.forEach(a => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${a.date}</td>
      <td><strong>${a.ref}</strong></td>
      <td>${a.fournisseur}</td>
      <td>${a.articles}</td>
      <td>${a.impot}</td>
      <td><strong>${a.total}</strong></td>
      <td><span class="badge ${a.paye === 'Oui' ? 'badge-success' : 'badge-warning'}">${a.paye}</span></td>
      <td>${a.creePar}</td>
      <td>
        <button class="btn-danger" onclick="deletePurchase('${a.id}')">Supprimer</button>
      </td>
    `;
    tbody.appendChild(tr);
  });
}

window.deletePurchase = function(id) {
  if (confirm("Supprimer cet achat ?")) {
    purchasesList = purchasesList.filter(a => a.id !== id);
    persistData("mhs_purchases", purchasesList);
    renderPurchasesTable();
  }
};

function renderSalesTable() {
  const tbody = document.getElementById("ventes-table-body");
  if (!tbody) return;
  tbody.innerHTML = "";

  salesList.forEach(v => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${v.date}</td>
      <td><strong>${v.ref}</strong></td>
      <td>${v.client}</td>
      <td>${v.articles}</td>
      <td>${v.impot || '20%'}</td>
      <td><strong>${v.total}</strong></td>
      <td><span class="badge ${v.paye === 'Oui' ? 'badge-success' : 'badge-warning'}">${v.paye}</span></td>
      <td>${v.creePar}</td>
      <td>
        <button class="btn-danger" onclick="deleteSale('${v.id}')">Supprimer</button>
      </td>
      <td><span class="badge badge-info">${v.livraison || 'En cours'}</span></td>
    `;
    tbody.appendChild(tr);
  });
}

window.deleteSale = function(id) {
  if (confirm("Supprimer cette vente ?")) {
    salesList = salesList.filter(v => v.id !== id);
    persistData("mhs_sales", salesList);
    renderSalesTable();
  }
};

function renderDeliveriesTable() {
  const tbody = document.getElementById("livraisons-table-body");
  if (!tbody) return;
  tbody.innerHTML = "";

  deliveriesList.forEach(l => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${l.date}</td>
      <td><strong>${l.reference}</strong></td>
      <td>${l.client}</td>
      <td>${l.adresse}</td>
      <td>${l.livreA}</td>
      <td>${l.livrePar}</td>
      <td><span class="badge badge-success">${l.recuPar}</span></td>
    `;
    tbody.appendChild(tr);
  });
}

// 9. INVENTAIRE DU STOCK
function renderStockTable() {
  const tbody = document.getElementById("stock-table-body");
  if (!tbody) return;
  tbody.innerHTML = "";

  productsList.forEach(p => {
    const tr = document.createElement("tr");
    const stockQty = p.quantiteStock || 0;
    const seuil = p.seuilAlerte || 5;

    let badgeClass = "badge-success";
    let statusText = "En stock";

    if (stockQty === 0) {
      badgeClass = "badge-danger";
      statusText = "Rupture de stock";
    } else if (stockQty <= seuil) {
      badgeClass = "badge-warning";
      statusText = "Stock Faible (Alerte)";
    }

    tr.innerHTML = `
      <td><strong>${p.ref}</strong></td>
      <td>${p.designation}</td>
      <td>${p.categorie}</td>
      <td>${p.magasin || 'Magasin Central A1'}</td>
      <td><strong>${stockQty} unités</strong></td>
      <td>${seuil}</td>
      <td><span class="badge ${badgeClass}">${statusText}</span></td>
    `;
    tbody.appendChild(tr);
  });
}

// 10. RÉSULTATS (AVEC COMPOSANT AUTOCOMPLETE POUR SOLUTION PROPOSÉE)
function renderLostMarketsTable() {
  const tbody = document.getElementById("lost-table-body");
  if (!tbody) return;
  tbody.innerHTML = "";

  lostMarkets.forEach((m, idx) => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td><strong>${m.ref}</strong></td>
      <td>${m.objet}</td>
      <td><span class="badge badge-danger">${m.raison}</span></td>
      <td>${m.concurrent}</td>
      <td>
        <div class="autocomplete-container" id="ac-container-lost-${idx}">
          <input type="text" class="autocomplete-input" id="ac-input-lost-${idx}" value="${m.solution}" placeholder="Saisir ou choisir une solution...">
          <div class="autocomplete-suggestions" id="ac-suggestions-lost-${idx}"></div>
        </div>
      </td>
    `;
    tbody.appendChild(tr);

    // Attacher l'autocomplete
    setTimeout(() => {
      setupAutocomplete(`ac-input-lost-${idx}`, `ac-suggestions-lost-${idx}`, solutionsPerduesOptions, (val) => {
        lostMarkets[idx].solution = val;
        persistData("mhs_lost", lostMarkets);
      });
    }, 50);
  });
}

function renderWonMarketsTable() {
  const tbody = document.getElementById("won-table-body");
  if (!tbody) return;
  tbody.innerHTML = "";

  wonMarkets.forEach((m, idx) => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td><strong>${m.ref}</strong></td>
      <td>${m.objet}</td>
      <td><strong style="color:var(--success-color);">${m.montant}</strong></td>
      <td>
        <div class="autocomplete-container" id="ac-container-won-${idx}">
          <input type="text" class="autocomplete-input" id="ac-input-won-${idx}" value="${m.solution}" placeholder="Saisir ou choisir une solution...">
          <div class="autocomplete-suggestions" id="ac-suggestions-won-${idx}"></div>
        </div>
      </td>
      <td>
        <input type="text" class="table-select" style="width: 100%;" value="${m.amelioration}" placeholder="Saisir votre proposition d'amélioration..." onchange="updateAmelioration(${idx}, this.value)">
      </td>
    `;
    tbody.appendChild(tr);

    // Attacher l'autocomplete
    setTimeout(() => {
      setupAutocomplete(`ac-input-won-${idx}`, `ac-suggestions-won-${idx}`, solutionsGagneesOptions, (val) => {
        wonMarkets[idx].solution = val;
        persistData("mhs_won", wonMarkets);
      });
    }, 50);
  });
}

window.updateAmelioration = function(idx, value) {
  if (wonMarkets[idx]) {
    wonMarkets[idx].amelioration = value;
    persistData("mhs_won", wonMarkets);
  }
};

// LOGIQUE AUTOCOMPLETE + AJOUT DE MOT SAISI
function setupAutocomplete(inputId, suggestionsId, defaultOptions, onSave) {
  const input = document.getElementById(inputId);
  const suggestionsBox = document.getElementById(suggestionsId);

  if (!input || !suggestionsBox) return;

  const showSuggestions = () => {
    const val = input.value.trim().toLowerCase();
    suggestionsBox.innerHTML = "";

    const matches = defaultOptions.filter(opt => opt.toLowerCase().includes(val));

    matches.forEach(opt => {
      const item = document.createElement("div");
      item.className = "autocomplete-suggestion-item";
      item.textContent = opt;
      item.onclick = () => {
        input.value = opt;
        suggestionsBox.style.display = "none";
        onSave(opt);
      };
      suggestionsBox.appendChild(item);
    });

    // Si la valeur saisie n'est pas exactement dans les options, ajouter l'option "Ajouter mot/phrase personnalisé"
    if (val && !defaultOptions.some(opt => opt.toLowerCase() === val)) {
      const addCustomBtn = document.createElement("div");
      addCustomBtn.className = "autocomplete-add-custom";
      addCustomBtn.textContent = `+ Utiliser "${input.value}" comme nouvelle solution`;
      addCustomBtn.onclick = () => {
        const customText = input.value.trim();
        if (!defaultOptions.includes(customText)) {
          defaultOptions.push(customText);
        }
        suggestionsBox.style.display = "none";
        onSave(customText);
      };
      suggestionsBox.appendChild(addCustomBtn);
    }

    suggestionsBox.style.display = suggestionsBox.children.length > 0 ? "block" : "none";
  };

  input.addEventListener("focus", showSuggestions);
  input.addEventListener("input", showSuggestions);

  input.addEventListener("change", () => {
    onSave(input.value.trim());
  });

  document.addEventListener("click", (e) => {
    if (!input.contains(e.target) && !suggestionsBox.contains(e.target)) {
      suggestionsBox.style.display = "none";
    }
  });
}

function renderPerformanceTable() {
  const tbody = document.getElementById("performance-table-body");
  if (!tbody) return;
  tbody.innerHTML = "";

  commercialPerformances.forEach(p => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td><strong>${p.nom}</strong></td>
      <td>${p.realises}</td>
      <td style="color:var(--success-color); font-weight:600;">${p.gagnes}</td>
      <td style="color:var(--danger-color);">${p.perdus}</td>
      <td><strong>${p.montantGagne}</strong></td>
      <td>
        <div style="display:flex; align-items:center; gap:8px;">
          <div style="flex-grow:1; height:6px; background:#f1f5f9; border-radius:3px; overflow:hidden;">
            <div style="width:${p.taux}%; height:100%; background-color:${p.color};"></div>
          </div>
          <span style="font-weight:600; font-size:12px;">${p.taux}%</span>
        </div>
      </td>
    `;
    tbody.appendChild(tr);
  });
}

// 11. GESTIONNAIRES DE FORMULAIRES
function setupFormListeners() {
  // Formulaire Produit (Image 1)
  const productForm = document.getElementById("full-product-form");
  if (productForm) {
    productForm.addEventListener("submit", (e) => {
      e.preventDefault();
      const editId = document.getElementById("edit-prod-id").value;
      const radios = document.getElementsByName("modeTracabilite");
      let selectedTracabilite = "Sans traçabilité";
      radios.forEach(r => { if (r.checked) selectedTracabilite = r.value; });

      const newProduct = {
        id: editId || `PRD-${Date.now()}`,
        ref: document.getElementById("p-ref").value,
        designation: document.getElementById("p-designation").value,
        type: document.getElementById("p-type").value,
        categorie: document.getElementById("p-categorie").value,
        fournisseur: document.getElementById("p-fournisseur").value,
        seuilAlerte: parseInt(document.getElementById("p-seuil").value) || 5,
        prixUnitaire: parseFloat(document.getElementById("p-prix-unit").value) || 0,
        prixAchat: parseFloat(document.getElementById("p-prix-achat").value) || 0,
        gamme: document.getElementById("p-gamme").value,
        marque: document.getElementById("p-marque").value,
        origine: document.getElementById("p-origine").value,
        modele: document.getElementById("p-modele").value,
        designationTechnique: document.getElementById("p-desig-tech").value,
        designationCommerciale: document.getElementById("p-desig-comm").value,
        magasin: document.getElementById("p-magasin").value || "Magasin Central A1",
        quantiteStock: parseInt(document.getElementById("p-quantite").value) || 10,
        modeTracabilite: selectedTracabilite,
        description: document.getElementById("p-description").value
      };

      if (editId) {
        const idx = productsList.findIndex(p => p.id === editId);
        if (idx !== -1) productsList[idx] = newProduct;
      } else {
        productsList.push(newProduct);
      }

      persistData("mhs_products", productsList);
      renderProductsTable();
      renderStockTable();

      alert("✓ Produit enregistré avec succès !");
      productForm.reset();
      document.getElementById("edit-prod-id").value = "";

      // Revenir à la liste
      document.querySelector('[data-tab="prd-list"]').click();
    });

    document.getElementById("btn-reset-prod")?.addEventListener("click", () => {
      productForm.reset();
      document.getElementById("edit-prod-id").value = "";
    });
  }

  // Formulaire Achat (Image 2)
  const achatForm = document.getElementById("full-achat-form");
  if (achatForm) {
    document.getElementById("btn-add-product-to-achat")?.addEventListener("click", () => {
      const query = document.getElementById("ach-barcode-input").value.trim();
      const product = productsList.find(p => p.ref.toLowerCase() === query.toLowerCase() || p.designation.toLowerCase().includes(query.toLowerCase())) || productsList[0];

      if (product) {
        currentAchatItems.push({
          produit: product.designation,
          quantite: 1,
          prix: product.prixUnitaire || 1000,
          total: product.prixUnitaire || 1000
        });
        renderAchatItems();
        document.getElementById("ach-barcode-input").value = "";
      }
    });

    achatForm.addEventListener("submit", (e) => {
      e.preventDefault();
      const newAchat = {
        id: `ACH-${Date.now()}`,
        date: document.getElementById("ach-date").value,
        ref: document.getElementById("ach-ref").value,
        fournisseur: document.getElementById("ach-fournisseur").value || "MedTech Maroc SARL",
        articles: currentAchatItems.length > 0 ? currentAchatItems.map(i => `${i.produit} (x${i.quantite})`).join(", ") : "Fourniture médicale",
        impot: "20%",
        total: currentAchatItems.length > 0 ? currentAchatItems.reduce((s, i) => s + i.total, 0) + " MAD" : "150 000 MAD",
        paye: "En cours",
        creePar: activeUser ? activeUser.nom : "Meriem Abbassi"
      };

      purchasesList.unshift(newAchat);
      persistData("mhs_purchases", purchasesList);
      renderPurchasesTable();

      alert("✓ Achat enregistré avec succès !");
      achatForm.reset();
      currentAchatItems = [];
      renderAchatItems();

      document.querySelector('[data-tab="ach-list"]').click();
    });

    document.getElementById("btn-reset-achat")?.addEventListener("click", () => {
      achatForm.reset();
      currentAchatItems = [];
      renderAchatItems();
    });
  }

  // Formulaire Vente
  const venteForm = document.getElementById("full-vente-form");
  if (venteForm) {
    venteForm.addEventListener("submit", (e) => {
      e.preventDefault();
      const newVente = {
        id: `VTE-${Date.now()}`,
        date: document.getElementById("vte-date").value,
        ref: document.getElementById("vte-ref").value,
        client: document.getElementById("vte-client").value,
        articles: document.getElementById("vte-articles").value,
        impot: "20%",
        total: document.getElementById("vte-total").value,
        paye: document.getElementById("vte-paye").value,
        creePar: activeUser ? activeUser.nom : "Youssef El Amrani",
        livraison: "En préparation"
      };

      salesList.unshift(newVente);
      persistData("mhs_sales", salesList);
      renderSalesTable();

      alert("✓ Vente enregistrée avec succès !");
      venteForm.reset();
      document.querySelector('[data-tab="vte-list"]').click();
    });
  }

  // Formulaire Fournisseur
  const supplierForm = document.getElementById("supplier-form");
  if (supplierForm) {
    supplierForm.addEventListener("submit", (e) => {
      e.preventDefault();
      const newSup = {
        id: `SUP-${Date.now()}`,
        code: document.getElementById("sup-code").value,
        nom: document.getElementById("sup-nom").value,
        email: document.getElementById("sup-email").value,
        telephone: document.getElementById("sup-phone").value,
        adresse: document.getElementById("sup-adresse").value
      };

      suppliersList.push(newSup);
      persistData("mhs_suppliers", suppliersList);
      renderSuppliersTable();

      alert("✓ Fournisseur enregistré !");
      supplierForm.reset();
      document.querySelector('[data-tab="sup-list"]').click();
    });
  }

  // Formulaire Utilisateur
  const userForm = document.getElementById("user-form");
  if (userForm) {
    userForm.addEventListener("submit", (e) => {
      e.preventDefault();
      const editId = document.getElementById("edit-user-id").value;
      const nom = document.getElementById("user-name").value;

      if (editId) {
        const idx = usersList.findIndex(u => u.id === editId);
        if (idx !== -1) {
          usersList[idx].nom = nom;
          usersList[idx].email = document.getElementById("user-email").value;
          usersList[idx].role = document.getElementById("user-role").value;
          usersList[idx].disponible = document.getElementById("user-dispo").value === "true";
        }
      } else {
        usersList.push({
          id: `USR-${Date.now()}`,
          nom: nom,
          email: document.getElementById("user-email").value,
          role: document.getElementById("user-role").value,
          status: "Actif",
          disponible: document.getElementById("user-dispo").value === "true",
          photo: nom.split(" ").map(n => n[0]).join("").toUpperCase().slice(0, 2)
        });
      }

      persistData("mhs_users", usersList);
      renderUsersTable();

      alert("✓ Utilisateur enregistré !");
      userForm.reset();
      document.getElementById("edit-user-id").value = "";
      document.querySelector('[data-tab="users-list"]').click();
    });
  }

  // Authentification de la zone sécurisée performance
  document.getElementById("perf-auth-form")?.addEventListener("submit", (e) => {
    e.preventDefault();
    const pass = document.getElementById("perf-admin-password").value;
    if (pass === "meriem2026" || pass === "admin") {
      document.getElementById("perf-lock-screen").style.display = "none";
      document.getElementById("perf-data-container").style.display = "block";
    } else {
      alert("Mot de passe incorrect.");
    }
  });

  // Filtre Appels d'offres
  document.getElementById("btn-filter-submit")?.addEventListener("click", () => {
    currentPageAOs = 1;
    renderTendersTable();
  });

  // Filtre produits
  document.getElementById("btn-prd-filter")?.addEventListener("click", renderProductsTable);
  document.getElementById("prd-search-input")?.addEventListener("input", renderProductsTable);

  // Raccourcis navigation vers la liste des achats ou ajout fournisseur
  document.getElementById("link-goto-achats-list")?.addEventListener("click", (e) => {
    e.preventDefault();
    document.querySelector('[data-tab="ach-list"]').click();
  });
  document.getElementById("link-add-supplier-shortcut")?.addEventListener("click", (e) => {
    e.preventDefault();
    document.querySelector('[data-section="fournisseurs"]').click();
  });
}

function renderAchatItems() {
  const alertBox = document.getElementById("ach-products-alert");
  const tableContainer = document.getElementById("ach-selected-products-table");
  const tbody = document.getElementById("ach-items-body");

  if (!alertBox || !tableContainer || !tbody) return;

  if (currentAchatItems.length === 0) {
    alertBox.style.display = "block";
    tableContainer.style.display = "none";
  } else {
    alertBox.style.display = "none";
    tableContainer.style.display = "block";
    tbody.innerHTML = "";

    currentAchatItems.forEach((item, idx) => {
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td><strong>${item.produit}</strong></td>
        <td>${item.quantite}</td>
        <td>${item.prix} MAD</td>
        <td><strong>${item.total} MAD</strong></td>
        <td><button type="button" class="btn-danger" onclick="removeAchatItem(${idx})">×</button></td>
      `;
      tbody.appendChild(tr);
    });
  }
}

window.removeAchatItem = function(idx) {
  currentAchatItems.splice(idx, 1);
  renderAchatItems();
};

function setupWysiwygEditor() {
  // Commandes basiques de l'éditeur riche
  window.execEditorCommand = function(cmd) {
    document.execCommand(cmd, false, null);
  };
}

// Scraper automatique simulant l'ajout périodique d'appels d'offres
async function runAutomaticScraping() {
  console.log("Scraping en arrière-plan...");
}

// ==========================================
// --- AGENT IA MÉTIER & STEPPER LOGIC ---
// ==========================================

let currentAgentAnalysis = null;

window.switchAgentStep = function(stepNum) {
  document.querySelectorAll(".stepper-step").forEach(step => {
    const s = parseInt(step.getAttribute("data-agent-step"));
    if (s === stepNum) {
      step.classList.add("active");
    } else {
      step.classList.remove("active");
    }
  });

  document.querySelectorAll(".agent-step-pane").forEach(pane => {
    pane.classList.remove("active");
  });
  const activePane = document.getElementById(`agent-pane-${stepNum}`);
  if (activePane) activePane.classList.add("active");
};

window.renderDceFilesBadges = function(files) {
  const container = document.getElementById("dce-files-list");
  if (!container) return;
  container.innerHTML = "";

  const dceFiles = files && files.length > 0 ? files : [
    { filename: "Avis_De_Marche_2026.pdf", doc_type: "Avis" },
    { filename: "Reglement_Consultation_RC.docx", doc_type: "RC" },
    { filename: "CPS_Prescriptions_Techniques_Equipements.pdf", doc_type: "CPS" },
    { filename: "BPU_Bordereau_Prix.xlsx", doc_type: "BPU" },
    { filename: "Acte_Engagement_AE.docx", doc_type: "AE" }
  ];

  dceFiles.forEach(f => {
    const fn = typeof f === "string" ? f : f.filename;
    const type = typeof f === "object" && f.doc_type ? f.doc_type : (fn.toLowerCase().includes("cps") ? "CPS" : "Document");
    const isCps = type === "CPS" || fn.toLowerCase().includes("cps");

    const badge = document.createElement("div");
    badge.className = `badge ${isCps ? 'dce-badge-cps-highlight' : 'badge-info'}`;
    badge.style.padding = "8px 14px";
    badge.style.margin = "4px";
    badge.style.display = "inline-flex";
    badge.style.alignItems = "center";
    badge.style.gap = "6px";
    badge.style.borderRadius = "6px";

    badge.innerHTML = `
      <span>📄 <strong>${fn}</strong> (${type})</span>
      ${isCps ? '<span class="badge badge-success" style="font-size:10px;">⭐ CPS Sélectionné Auto</span>' : ''}
    `;
    container.appendChild(badge);

    if (isCps) {
      const cpsElem = document.getElementById("agent-active-cps-filename");
      if (cpsElem) cpsElem.textContent = fn;
    }
  });
};

window.loadAgentAnalysis = async function(tenderId) {
  if (!tenderId) tenderId = selectedTenderId || "AO-2026-0001";
  try {
    const res = await fetch(`/api/tenders/${tenderId}/agent/analysis`);
    if (res.ok) {
      currentAgentAnalysis = await res.json();
      console.log(`[FRONTEND] Résultats reçus : ${currentAgentAnalysis.clauses ? currentAgentAnalysis.clauses.length : 0}`);
      renderAgentAnalysis(currentAgentAnalysis);
    }
  } catch (e) {
    console.log("Erreur chargement analyse Agent IA", e);
  }
};

window.runAgentAnalysis = async function(tenderId) {
  if (!tenderId) tenderId = selectedTenderId || "AO-2026-0001";
  const btn = document.getElementById("btn-run-full-agent");
  if (btn) {
    btn.disabled = true;
    btn.textContent = "⏳ Analyse RAG en cours...";
  }

  try {
    const res = await fetch(`/api/tenders/${tenderId}/agent/analyze`, { method: "POST" });
    if (res.ok) {
      currentAgentAnalysis = await res.json();
      console.log(`[FRONTEND] Résultats reçus : ${currentAgentAnalysis.clauses ? currentAgentAnalysis.clauses.length : 0}`);
      renderAgentAnalysis(currentAgentAnalysis);
      switchAgentStep(3); // Go to step 3 RAG Compliance sheet
    }
  } catch (e) {
    alert("Erreur lors de l'exécution de l'Agent IA");
  } finally {
    if (btn) {
      btn.disabled = false;
      btn.textContent = "⚡ Lancer l'Analyse Automatique";
    }
  }
};

window.renderAgentAnalysis = function(data) {
  if (!data) return;

  const clausesCount = data.clauses ? data.clauses.length : 0;
  console.log(`[FRONTEND] Résultats affichés : ${clausesCount}`);

  // Render Equipment badge
  const eqBadge = document.getElementById("agent-detected-equipment-badge");
  if (eqBadge) eqBadge.textContent = `Équipement MHS : ${data.equipment_detected || 'Général'}`;

  // Render Pitch Editor
  const pitchEd = document.getElementById("agent-commercial-pitch-editor");
  if (pitchEd && data.commercial_pitch) pitchEd.value = data.commercial_pitch;

  // Render CPS Articles List (Step 2)
  const articlesList = document.getElementById("agent-cps-articles-list");
  if (articlesList && data.clauses) {
    articlesList.innerHTML = "";
    data.clauses.forEach(c => {
      const card = document.createElement("div");
      card.className = "cps-article-card";
      card.innerHTML = `
        <div style="font-weight:700; color:#4338ca; margin-bottom:4px;">${c.article_number} — ${c.clause_title}</div>
        <div style="font-size:13px; color:#334155;">${c.requirement_text}</div>
      `;
      articlesList.appendChild(card);
    });
  }

  // Render Compliance Table (Step 3) - 4 Columns Structure
  const tbody = document.getElementById("agent-compliance-tbody");
  if (tbody && data.clauses) {
    tbody.innerHTML = "";
    data.clauses.forEach(c => {
      const tr = document.createElement("tr");
      const statusLower = (c.compliance_status || '').toLowerCase();
      let statusClass = 'badge-warning';
      if (statusLower.includes('non-conforme') || statusLower.includes('non_conforme')) {
        statusClass = 'badge-danger';
      } else if (statusLower.includes('conforme') && !statusLower.includes('partiel')) {
        statusClass = 'badge-success';
      } else if (statusLower.includes('partiel')) {
        statusClass = 'badge-warning';
      } else {
        statusClass = 'badge-info'; // Non documenté
      }

      const isVal = c.is_validated ? '<span style="color:#16a34a; font-weight:bold; margin-left:4px;">✓ Validé</span>' : '';

      const exigenceText = `<strong>${c.article_number || ''} ${c.clause_title ? ('— ' + c.clause_title) : ''}</strong><br><span style="font-size:12px; color:#334155;">${c.requirement_text || ''}</span>`;
      const reponseText = `<div style="line-height:1.5;">${c.ai_explanation || c.user_correction || ''}</div>
        <div style="margin-top:6px; display:flex; align-items:center; gap:8px;">
          <span class="badge ${statusClass}">${c.compliance_status}</span> ${isVal}
          <button class="btn-edit" style="padding:2px 8px; font-size:11px;" onclick="openEditClauseModal('${c.id}', '${(c.article_number || '') + ' - ' + (c.clause_title || '')}', '${(c.requirement_text || '').replace(/'/g, "\\'")}', '${c.compliance_status}', '${(c.user_correction || '').replace(/'/g, "\\'")}')">
            ✏️ Valider / Modifier
          </button>
        </div>`;
      const docSource = c.brochure_file || c.matched_product_name || "—";
      const brochurePage = c.brochure_page ? `Page ${c.brochure_page}` : "—";

      tr.innerHTML = `
        <td>${exigenceText}</td>
        <td style="font-size:12px;">${reponseText}</td>
        <td style="font-size:12px;"><strong>${docSource}</strong></td>
        <td style="font-size:12px; text-align:center;">${brochurePage}</td>
      `;
      tbody.appendChild(tr);
    });
  }

  // Handle PDF Download button visibility
  const analysisId = data.id || data.analysis_id;
  if (analysisId) {
    window.currentAgentAnalysisId = analysisId;
    const btnHeader = document.getElementById("btn-download-pdf-response");
    if (btnHeader) btnHeader.style.display = "inline-block";
  }
};

window.downloadAgentPdfResponse = function() {
  const analysisId = window.currentAgentAnalysisId || (currentAgentAnalysis ? (currentAgentAnalysis.id || currentAgentAnalysis.analysis_id) : null);
  if (!analysisId) {
    alert("Veuillez d'abord lancer l'analyse automatique de l'Appel d'Offres.");
    return;
  }
  window.open(`/api/agent/export-pdf/${analysisId}`, '_blank');
};

window.openEditClauseModal = function(id, title, req, status, correction) {
  document.getElementById("edit-clause-id").value = id;
  document.getElementById("edit-clause-title").value = title;
  document.getElementById("edit-clause-req").value = req;
  document.getElementById("edit-clause-status").value = status || "Conforme";
  document.getElementById("edit-clause-correction").value = correction || "";
  openModal("edit-clause-modal");
};

window.loadMhsCatalog = async function() {
  const tbody = document.getElementById("mhs-catalog-tbody");
  if (!tbody) return;
  try {
    const res = await fetch("/api/mhs-catalog");
    if (res.ok) {
      const items = await res.json();
      tbody.innerHTML = "";
      items.forEach(p => {
        const tr = document.createElement("tr");
        tr.innerHTML = `
          <td><span class="badge badge-info">${p.category}</span></td>
          <td><strong>${p.brand}</strong></td>
          <td>${p.model_name}</td>
          <td>📄 <a href="#">${p.brochure_filename || 'Brochure.pdf'}</a></td>
          <td style="font-size:12px;">${p.description || p.technical_specs}</td>
        `;
        tbody.appendChild(tr);
      });
    }
  } catch (e) {
    console.log("Erreur catalogue MHS", e);
  }
};

window.loadAgentMemory = async function() {
  const container = document.getElementById("global-memory-list");
  const stepContainer = document.getElementById("agent-memory-log-list");
  if (!container && !stepContainer) return;

  try {
    const res = await fetch("/api/agent/memory");
    if (res.ok) {
      const memories = await res.json();
      const html = memories.map(m => `
        <div class="memory-card">
          <div style="display:flex; justify-content:space-between; margin-bottom:4px;">
            <span style="font-weight:700; color:#15803d;">Marché ${m.tender_reference} | ${m.category} — ${m.article_number}</span>
            <span class="text-xs text-muted">Validé par ${m.validated_by} le ${m.validated_date}</span>
          </div>
          <div style="font-size:12px; margin-bottom:4px;"><strong>Exigence :</strong> ${m.clause_text}</div>
          <div style="font-size:12px; color:#166534; background:#f0fdf4; padding:6px 10px; border-radius:4px;">
            🧠 <strong>Réponse Validée retenue :</strong> ${m.user_validated_response}
          </div>
        </div>
      `).join("");

      if (container) container.innerHTML = html;
      if (stepContainer) stepContainer.innerHTML = html;
    }
  } catch (e) {
    console.log("Erreur chargement mémoire IA", e);
  }
};

// General Modal Handlers
window.openModal = function(modalId) {
  const m = document.getElementById(modalId);
  if (m) m.style.display = "flex";
};

window.closeModal = function(modalId) {
  const m = document.getElementById(modalId);
  if (m) m.style.display = "none";
};

// Form listeners for Agent Modals
document.addEventListener("DOMContentLoaded", () => {
  // Trigger Analysis button
  document.getElementById("btn-run-full-agent")?.addEventListener("click", () => {
    runAgentAnalysis(selectedTenderId);
  });

  // Finalize Response button
  document.getElementById("btn-finalize-agent-response")?.addEventListener("click", async () => {
    const tId = selectedTenderId || "AO-2026-0001";
    try {
      const res = await fetch(`/api/tenders/${tId}/agent/finalize`, { method: "POST" });
      if (res.ok) {
        alert("✓ Fiche technique biomédicale validée et réponse enregistrée avec succès !");
        const btnStep4 = document.getElementById("btn-download-pdf-step4");
        if (btnStep4) btnStep4.style.display = "block";
        loadAgentMemory();
        switchAgentStep(5);
      }
    } catch (e) {
      alert("Erreur finalisation");
    }
  });

  // Edit Clause Form submission
  document.getElementById("edit-clause-form")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const clauseId = document.getElementById("edit-clause-id").value;
    const status = document.getElementById("edit-clause-status").value;
    const correction = document.getElementById("edit-clause-correction").value;

    try {
      const res = await fetch(`/api/agent/clauses/${clauseId}/validate`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ compliance_status: status, user_correction: correction })
      });
      if (res.ok) {
        closeModal("edit-clause-modal");
        loadAgentAnalysis(selectedTenderId);
        loadAgentMemory();
      }
    } catch (e) {
      alert("Erreur enregistrement validation clause");
    }
  });

  // Add Product Form submission
  document.getElementById("add-product-form")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const cat = document.getElementById("prod-category").value;
    const brand = document.getElementById("prod-brand").value;
    const model = document.getElementById("prod-model").value;
    const brochure = document.getElementById("prod-brochure").value;
    const specs = document.getElementById("prod-specs").value;

    try {
      const res = await fetch("/api/mhs-catalog", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          category: cat,
          brand: brand,
          model_name: model,
          brochure_filename: brochure,
          technical_specs: specs
        })
      });
      if (res.ok) {
        closeModal("add-product-modal");
        loadMhsCatalog();
      }
    } catch (e) {
      alert("Erreur ajout produit au catalogue");
    }
  });

  // Gestion du téléversement de fichiers pour le DCE (Onglet Fichiers attachés et Stepper Étape 1)
  const handleDceFilesUpload = async (files) => {
    if (files.length === 0) return;
    const formData = new FormData();
    for (let i = 0; i < files.length; i++) {
      formData.append("files", files[i]);
    }
    const tId = selectedTenderId || "AO-2026-0001";
    try {
      const res = await fetch(`/api/tenders/${tId}/upload-dce`, {
        method: "POST",
        body: formData
      });
      if (res.ok) {
        const data = await res.json();
        alert(`✓ ${data.files_count} fichier(s) téléversé(s) avec succès !`);
        // Recharger les données depuis le serveur API et rafraîchir l'interface
        await refreshData();
        renderTendersTable();
        if (typeof viewTenderDetails === "function") {
          const mockEvent = { preventDefault: () => {} };
          viewTenderDetails(mockEvent, tId);
        }
      } else {
        alert("Erreur lors du téléversement des fichiers.");
      }
    } catch (err) {
      console.error(err);
      alert("Erreur lors de l'envoi des fichiers au serveur.");
    }
  };

  // Liaison des inputs de fichiers
  document.getElementById("file-input")?.addEventListener("change", (e) => {
    handleDceFilesUpload(e.target.files);
  });

  document.getElementById("dce-file-input")?.addEventListener("change", (e) => {
    handleDceFilesUpload(e.target.files);
  });

  // Drag and drop setup pour drop-zone
  const dz = document.getElementById("drop-zone");
  if (dz) {
    ["dragenter", "dragover"].forEach(eventName => {
      dz.addEventListener(eventName, (e) => { e.preventDefault(); dz.style.background = "#f1f5f9"; }, false);
    });
    ["dragleave", "drop"].forEach(eventName => {
      dz.addEventListener(eventName, (e) => { e.preventDefault(); dz.style.background = ""; }, false);
    });
    dz.addEventListener("drop", (e) => {
      const dt = e.dataTransfer;
      handleDceFilesUpload(dt.files);
    });
  }

  // Drag and drop setup pour dce-drop-zone
  const dcedz = document.getElementById("dce-drop-zone");
  if (dcedz) {
    ["dragenter", "dragover"].forEach(eventName => {
      dcedz.addEventListener(eventName, (e) => { e.preventDefault(); dcedz.style.background = "#f1f5f9"; }, false);
    });
    ["dragleave", "drop"].forEach(eventName => {
      dcedz.addEventListener(eventName, (e) => { e.preventDefault(); dcedz.style.background = ""; }, false);
    });
    dcedz.addEventListener("drop", (e) => {
      const dt = e.dataTransfer;
      handleDceFilesUpload(dt.files);
    });
  }
});

