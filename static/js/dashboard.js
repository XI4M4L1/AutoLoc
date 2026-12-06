

let revenueChartInstance = null;
let revenueStatsChartInstance = null;

document.addEventListener('DOMContentLoaded', () => {
  initSidebarToggle();
  initRevenueChart();
  initRevenueStatsChart();
  initDeleteButtons();
  initAjaxNavigation();
  initSearch();
});

/** Ouvre/ferme la sidebar sur mobile (< 992px) */
function initSidebarToggle() {
  const sidebar = document.getElementById('sidebar');
  const overlay = document.getElementById('sidebarOverlay');
  const toggle = document.getElementById('menuToggle');

  if (!sidebar || !toggle) return;

  const open = () => {
    sidebar.classList.add('is-open');
    overlay.classList.add('is-visible');
    toggle.setAttribute('aria-expanded', 'true');
    toggle.setAttribute('aria-label', 'Fermer le menu');
  };
  const close = () => {
    sidebar.classList.remove('is-open');
    overlay.classList.remove('is-visible');
    toggle.setAttribute('aria-expanded', 'false');
    toggle.setAttribute('aria-label', 'Ouvrir le menu');
  };

  toggle.addEventListener('click', () => {
    sidebar.classList.contains('is-open') ? close() : open();
  });
  overlay.addEventListener('click', close);
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape') close();
  });

  // Expose close() pour la fermer après un clic de lien en mode mobile
  window.__closeSidebar = close;
}

function initRevenueChart() {
  const canvas = document.getElementById('revenueChart');
  if (revenueChartInstance) {
    revenueChartInstance.destroy();
    revenueChartInstance = null;
  }
  if (!canvas || typeof Chart === 'undefined') return;

  const labels = safeParse(canvas.dataset.labels, ['Jan', 'Fév', 'Mar', 'Avr', 'Mai', 'Jun']);
  const revenue = safeParse(canvas.dataset.revenue, [8000, 12500, 19500, 18500, 26500, 23000]);
  const target = safeParse(canvas.dataset.target, [4500, 8000, 11500, 14000, 17500, 21000]);

  revenueChartInstance = new Chart(canvas.getContext('2d'), {
    type: 'line',
    data: {
      labels,
      datasets: [
        {
          label: 'Revenus',
          data: revenue,
          borderColor: '#B86140',
          backgroundColor: 'rgba(184, 97, 64, 0.12)',
          borderWidth: 3,
          tension: 0.4,
          fill: true,
          pointRadius: 4,
          pointBackgroundColor: '#B86140',
          pointBorderColor: '#fff',
          pointBorderWidth: 2,
        },
        {
          label: 'Objectif',
          data: target,
          borderColor: '#96958A',
          borderDash: [6, 6],
          borderWidth: 2,
          pointRadius: 0,
          fill: false,
          tension: 0,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      animation: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? false : { duration: 400 },
      plugins: { legend: { display: false } },
      scales: {
        y: {
          beginAtZero: true,
          grid: { color: 'rgba(27, 30, 27, 0.09)' },
          ticks: {
            callback: (v) => `${v / 1000}K`,
            color: '#676D67',
            font: { size: 12 },
          },
        },
        x: {
          grid: { display: false },
          ticks: { color: '#676D67', font: { size: 12 } },
        },
      },
    },
  });
}

function initRevenueStatsChart() {
  const canvas = document.getElementById('revenueStatsChart');
  if (revenueStatsChartInstance) {
    revenueStatsChartInstance.destroy();
    revenueStatsChartInstance = null;
  }
  if (!canvas || typeof Chart === 'undefined') return;

  const labels = safeParse(canvas.dataset.labels, []);
  const values = safeParse(canvas.dataset.values, []);
  if (!labels.length || !values.length) {
    const panel = canvas.closest('.stats-chart-panel');
    if (panel) {
      panel.innerHTML = '<p class="stats-chart-empty">Aucune donnée de revenu pour cette période.</p>';
    }
    return;
  }

  const formatAr = (value) => {
    if (Math.abs(value) >= 1_000_000) {
      return `${(value / 1_000_000).toFixed(1).replace(/\.0$/, '')}M`;
    }
    if (Math.abs(value) >= 1_000) return `${(value / 1_000).toFixed(0)}k`;
    return value;
  };

  revenueStatsChartInstance = new Chart(canvas.getContext('2d'), {
    type: 'line',
    data: {
      labels,
      datasets: [{
        label: 'Revenus (Ar)',
        data: values,
        borderColor: '#B86140',
        backgroundColor: 'rgba(184, 97, 64, 0.12)',
        borderWidth: 2,
        pointRadius: 3,
        pointBackgroundColor: '#B86140',
        pointBorderColor: '#11131A',
        pointBorderWidth: 2,
        fill: true,
        tension: 0.35,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      animation: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? false : { duration: 350 },
      plugins: {
        legend: { display: false },
        tooltip: {
          callbacks: {
            label: (context) => `${context.dataset.label}: ${context.parsed.y.toLocaleString('fr-FR')} Ar`,
          },
        },
      },
      scales: {
        y: {
          beginAtZero: true,
          grid: { color: 'rgba(27, 30, 27, 0.09)' },
          ticks: { color: '#676D67', callback: formatAr },
        },
        x: {
          grid: { display: false },
          ticks: { color: '#676D67' },
        },
      },
    },
  });
}

/** Confirmation avant suppression (les boutons portent data-delete-url) */
function initDeleteButtons() {
  document.querySelectorAll('[data-delete-url]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const url = btn.dataset.deleteUrl;
      if (confirm('Confirmer la suppression de cet élément ?')) {
        navigateTo(url);
        // Remplacer par un fetch DELETE + CSRF token si tu veux du vrai AJAX destructif.
      }
    });
  });
}

/**
 * Navigation AJAX : intercepte les clics sur tout lien portant
 * la classe .js-ajax-link, va chercher le HTML du nouveau contenu
 * en fetch, et le swap dans #contentArea sans recharger la page.
 */
function initAjaxNavigation() {
  document.body.addEventListener('click', (e) => {
    const link = e.target.closest('.js-ajax-link');
    if (!link) return;
    if (link.hasAttribute('aria-disabled')) { e.preventDefault(); return; }
    if (link.target === '_blank' || e.metaKey || e.ctrlKey) return; // laisse ouvrir dans un nouvel onglet si demandé

    e.preventDefault();
    navigateTo(link.getAttribute('href'));
  });

  // Bouton précédent / suivant du navigateur
  window.addEventListener('popstate', () => {
    navigateTo(window.location.href, { pushState: false });
  });
}

async function navigateTo(url, { pushState = true, replaceState = false } = {}) {
  const contentArea = document.getElementById('contentArea');
  if (!contentArea) { window.location.href = url; return; }

  contentArea.classList.add('is-loading');

  try {
    const response = await fetch(url, {
      headers: { 'X-Requested-With': 'XMLHttpRequest' },
    });

    if (!response.ok) throw new Error(`HTTP ${response.status}`);

    const html = await response.text();
    contentArea.innerHTML = html;

    // MAJ sur l'URL du navigateur sans recharger la page
    if (pushState) {
      window.history.pushState({}, '', url);
    } else if (replaceState) {
      window.history.replaceState({}, '', url); 
    }

    
    const title = response.headers.get('X-Page-Title');
    if (title) {
      document.getElementById('pageTitle').textContent = `${title} · AutoLoc`;
      const topbarTitle = document.getElementById('topbarTitle');
      if (topbarTitle) topbarTitle.textContent = title;
    }

    updateActiveLink(url);
    syncSearchInput(url);
    reinitPageScripts();

    // Ferme la sidebar sur mobile après un clic de lien
    if (window.__closeSidebar) window.__closeSidebar();

    contentArea.scrollTop = 0;
  } catch (err) {
    console.error('Navigation AJAX échouée, rechargement classique :', err);
    window.location.href = url; // filet de sécurité : navigation normale
  } finally {
    contentArea.classList.remove('is-loading');
  }
}

/** Surligne le bon lien de la sidebar après une navigation AJAX */
function updateActiveLink(url) {
  const path = new URL(url, window.location.origin).pathname;
  document.querySelectorAll('.sidebar__link, .sidebar__sublink').forEach((link) => {
    const linkPath = new URL(link.href, window.location.origin).pathname;
    link.classList.toggle('is-active', linkPath === path);
  });
}

/** Garde le champ de recherche cohérent avec le ?q= de l'URL affichée */
function syncSearchInput(url) {
  const input = document.getElementById('topbarSearch');
  if (!input) return;
  const q = new URL(url, window.location.origin).searchParams.get('q') || '';
  if (document.activeElement !== input) {
    input.value = q; // ne touche pas au champ si l'utilisateur est justement en train d'y taper
  }
}

/** Réinitialise tout ce qui doit l'être sur le nouveau contenu injecté */
function reinitPageScripts() {
  initRevenueChart();
  initRevenueStatsChart();
  initDeleteButtons();
}

/**
 * Barre de recherche de la topbar : tape → attend 350ms de silence →
 * relance la page courante avec ?q=... en AJAX (sans recharger).
 * Fonctionne sur n'importe quelle page dont la vue Django gère
 * request.GET.get('q') (ex: car_list). Sur les autres pages,
 * le paramètre est simplement ignoré côté serveur.
 */
function initSearch() {
  const input = document.getElementById('topbarSearch');
  if (!input) return;

  let debounceTimer;

  input.addEventListener('input', () => {
    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(() => runSearch(input.value.trim()), 350);
  });

  input.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      clearTimeout(debounceTimer);
      runSearch(input.value.trim());
    }
  });
}

function runSearch(query) {
  const url = new URL(window.location.href);
  if (query) {
    url.searchParams.set('q', query);
  } else {
    url.searchParams.delete('q');
  }
  url.searchParams.delete('page'); // repart de la page 1 à chaque nouvelle recherche
  navigateTo(url.toString(), { pushState: false, replaceState: true });
}

function safeParse(value, fallback) {
  try {
    const parsed = JSON.parse(value);
    return Array.isArray(parsed) && parsed.length ? parsed : fallback;
  } catch {
    return fallback;
  }
}

function initDeleteForms() {
  document.querySelectorAll('.js-delete-form').forEach((form) => {
    if (form.dataset.bound) return; // évite les doublons après réinjection AJAX
    form.dataset.bound = "true";
    form.addEventListener('submit', (e) => {
      if (!confirm('Confirmer la suppression ?')) {
        e.preventDefault();
        return;
      }
      e.preventDefault();
      const formData = new FormData(form);
      fetch(form.action, { method: 'POST', body: formData })
        .then(() => navigateTo(window.location.href, { pushState: false, replaceState: true }))
        .catch(() => window.location.reload());
    });
  });
}

function initDeleteForms() {
  document.querySelectorAll('.js-delete-form').forEach((form) => {
    if (form.dataset.bound) return; // évite le double-binding après réinjection AJAX
    form.dataset.bound = "true";
    form.addEventListener('submit', (e) => {
      e.preventDefault();
      if (!confirm('Confirmer la suppression de cette voiture ?')) return;

      fetch(form.action, {
        method: 'POST',
        body: new FormData(form),
      })
        .then(() => navigateTo(window.location.href, { pushState: false, replaceState: true }))
        .catch(() => window.location.reload());
    });
  });
}