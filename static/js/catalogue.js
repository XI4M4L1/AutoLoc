const items = document.querySelectorAll('.nav-item');
const sections = document.querySelectorAll('main section');
const indicator = document.getElementById('navIndicator');
const nav = document.getElementById('nav');

function moveIndicator(activeItem) {
    if (!activeItem) return;
    const navRect = nav.getBoundingClientRect();
    const itemRect = activeItem.getBoundingClientRect();
    const offsetX = itemRect.left - navRect.left - 6;
    indicator.style.width = itemRect.width + 'px';
    indicator.style.transform = `translateX(${offsetX}px)`;
    indicator.classList.add('visible');
}

function setActive(targetId) {
    items.forEach(item => {
        const isActive = item.dataset.target === targetId;
        item.classList.toggle('active', isActive);
        item.setAttribute('aria-pressed', String(isActive));
        if (isActive) moveIndicator(item);
    });
}

items.forEach(item => {
    item.addEventListener('click', () => {
        const target = document.getElementById(item.dataset.target);
        const behavior = window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth';
        target.scrollIntoView({ behavior });
    });
});

const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
        if (entry.isIntersecting) setActive(entry.target.id);
    });
}, { rootMargin: '-40% 0px -50% 0px', threshold: 0 });

sections.forEach(section => observer.observe(section));

window.addEventListener('resize', () => {
    const activeItem = document.querySelector('.nav-item.active');
    if (activeItem) moveIndicator(activeItem);
});

/* ============================================
                DONNÉES VÉHICULES (via API Django)
   ============================================ */

const statutLabels = {
    dispo: "Disponible",
    reserve: "Réservé",
    entretien: "En entretien"
};

function escapeHtml(value) {
    return String(value).replace(/[&<>"']/g, character => ({
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#39;'
    })[character]);
}

let vehiclesData = {};
let selectedVehicle = null;
let modalReturnFocus = null;

function renderVehicleCard(v, index, category) {
    const disabled = v.statut !== "dispo" ? "disabled" : "";
    const name = `${escapeHtml(v.marque)} ${escapeHtml(v.modele)}`;
    const price = new Intl.NumberFormat('fr-FR').format(v.tarif);
    return `
        <article class="vehicle-card" data-category="${escapeHtml(category)}" data-index="${index}">
            <div class="vehicle-visual">
                <img class="vehicle-photo" src="${escapeHtml(v.img)}" alt="${name}" loading="lazy" decoding="async">
            </div>
            <div class="vehicle-info">
                <div class="vehicle-availability" data-status="${escapeHtml(v.statut)}">
                    <span class="dot"></span>${escapeHtml(statutLabels[v.statut] || 'Statut inconnu')}
                </div>
                <h3 class="vehicle-name">${escapeHtml(v.marque)}<strong>${escapeHtml(v.modele)}</strong></h3>
                <p class="vehicle-price"><span class="amount">${price} MGA</span> / jour</p>
                <div class="vehicle-actions">
                    <button type="button" class="btn btn-ghost" data-action="details" data-category="${escapeHtml(category)}" data-index="${index}">Voir les détails</button>
                    <button type="button" class="btn btn-primary" data-action="reserve" data-category="${escapeHtml(category)}" data-index="${index}" ${disabled}>Réserver</button>
                </div>
            </div>
        </article>
    `;
}

function initVehicleCardAnimations() {
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches ||
        typeof gsap === 'undefined' || typeof ScrollTrigger === 'undefined') return;

    gsap.registerPlugin(ScrollTrigger);

    document.querySelectorAll('.vehicle-card').forEach((card, i) => {
        const delay = (i % 4) * 0.04;
        const timeline = gsap.timeline({
            delay,
            scrollTrigger: { trigger: card, start: "top 90%", once: true }
        });
        timeline.fromTo(card,
            { opacity: 0, y: 12 },
            {
                opacity: 1,
                y: 0,
                duration: 0.38,
                ease: "power1.out",
            }
        ).fromTo(card.querySelector('.vehicle-photo'),
            { scale: 1.04 },
            {
                scale: 1,
                duration: 0.55,
                ease: "power1.out",
            },
            "-=0.12"
        );
    });
}

// Chargement des véhicules depuis l'API Django
fetch('/catalogue/api/vehicules/', { headers: { Accept: 'application/json' } })
    .then(response => {
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        return response.json();
    })
    .then(data => {
        vehiclesData = data;
        document.querySelectorAll('.vehicle-grid').forEach(grid => {
            const category = grid.id.replace(/Grid$/, '');
            const vehicles = vehiclesData[category] || [];
            grid.innerHTML = vehicles.length
                ? vehicles.map((v, index) => renderVehicleCard(v, index, category)).join('')
                : '<p class="catalogue-empty">Aucun véhicule dans cette catégorie pour le moment.</p>';
            grid.setAttribute('aria-busy', 'false');
        });
        initVehicleCardAnimations();
    })
    .catch(err => {
        console.error('Erreur chargement véhicules:', err);
        document.querySelectorAll('.vehicle-grid').forEach(grid => {
            grid.textContent = 'Le catalogue est momentanément indisponible. Réessayez dans quelques instants.';
            grid.classList.add('vehicle-grid--error');
            grid.setAttribute('aria-busy', 'false');
        });
    });

/* ============================================
                    POP-UP
   ============================================ */

const modalOverlay = document.getElementById('modalOverlay');
const modal = document.getElementById('modal');
const modalPhoto = document.getElementById('modalPhoto');
const modalName = document.getElementById('modalName');
const specList = document.getElementById('specList');
const modalClose = document.getElementById('modalClose');

function openModal(v) {
    selectedVehicle = v;
    modalReturnFocus = document.activeElement;
    modalPhoto.src = v.img;
    modalPhoto.alt = `${v.marque} ${v.modele}`;
    modalName.textContent = `${v.marque} ${v.modele}`;
    const specs = [
        { label: "Motorisation", value: v.motorisation },
        { label: "Places", value: v.places, suffix: "" },
        { label: "Année", value: v.annee, suffix: "" },
        { label: "Boîte", value: v.boite },
        { label: "Consommation moy.", value: v.conso, suffix: " L/100km" },
        { label: "Transmission", value: v.transmission },
        { label: "Caution", value: v.caution, suffix: " MGA" }
    ];

    specList.innerHTML = specs.map(s => `
        <div class="spec-row">
          <svg viewBox="0 0 40 4"><line x1="0" y1="2" x2="40" y2="2"/></svg>
          <span class="spec-label">${s.label}</span>
          <span class="spec-value" ${typeof s.value === 'number' ? `data-target="${s.value}" data-suffix="${escapeHtml(s.suffix || '')}"` : ''}>
            ${typeof s.value === 'number' ? '0' + escapeHtml(s.suffix || '') : escapeHtml(s.value)}
          </span>
        </div>
    `).join('');

    modalOverlay.classList.add('open');
    modalOverlay.inert = false;
    modalOverlay.setAttribute('aria-hidden', 'false');

    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches || typeof gsap === 'undefined') {
        modalOverlay.style.opacity = '1';
        modal.style.transform = 'scale(1)';
        specList.querySelectorAll('.spec-row line').forEach(line => { line.style.strokeDashoffset = '0'; });
        specList.querySelectorAll('.spec-label, .spec-value').forEach(el => { el.style.opacity = '1'; });
        specList.querySelectorAll('.spec-value[data-target]').forEach(el => {
            el.textContent = `${el.dataset.target}${el.dataset.suffix || ''}`;
        });
        modalClose.focus();
        return;
    }

    const tl = gsap.timeline();
    tl.to(modalOverlay, { opacity: 1, duration: 0.25 })
      .to(modal, { scale: 1, duration: 0.35, ease: "back.out(1.6)" }, "-=0.15")
      .to(specList.querySelectorAll('.spec-row line'), {
        strokeDashoffset: 0,
        duration: 0.5,
        stagger: 0.08,
        ease: "power2.out"
      }, "-=0.1")
      .to(specList.querySelectorAll('.spec-label, .spec-value'), {
        opacity: 1,
        duration: 0.35,
        stagger: 0.04
      }, "-=0.4");

    specList.querySelectorAll('.spec-value[data-target]').forEach(el => {
        const target = parseFloat(el.dataset.target);
        const suffix = el.dataset.suffix || '';
        const counter = { val: 0 };
        gsap.to(counter, {
            val: target,
            duration: 1,
            delay: 0.3,
            ease: "power1.out",
            onUpdate: () => {
                const rounded = Number.isInteger(target) ? Math.round(counter.val) : counter.val.toFixed(1);
                el.textContent = rounded + suffix;
            }
        });
    });
    modalClose.focus();
}

function closeModal(afterClose) {
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches || typeof gsap === 'undefined') {
        modalOverlay.classList.remove('open');
        modalOverlay.style.opacity = '';
        modal.style.transform = '';
        modalOverlay.inert = true;
        modalOverlay.setAttribute('aria-hidden', 'true');
        if (modalReturnFocus instanceof HTMLElement) modalReturnFocus.focus();
        if (afterClose) afterClose();
        return;
    }

    gsap.to(modal, { scale: 0.94, duration: 0.2 });
    gsap.to(modalOverlay, {
        opacity: 0,
        duration: 0.2,
        onComplete: () => {
            modalOverlay.classList.remove('open');
            modalOverlay.inert = true;
            modalOverlay.setAttribute('aria-hidden', 'true');
            if (modalReturnFocus instanceof HTMLElement) modalReturnFocus.focus();
            if (afterClose) afterClose();
        }
    });
}

document.addEventListener('click', (e) => {
    const btn = e.target.closest('[data-action]');
    if (!btn) return;
    const category = btn.dataset.category;
    const index = parseInt(btn.dataset.index);
    const vehicle = vehiclesData[category][index];
    if (btn.dataset.action === 'details') {
        openModal(vehicle);
    }
    if (btn.dataset.action === 'reserve') {
        if (!window.USER_AUTHENTICATED) {
            window.location.href = window.CONNEXION_URL;
            return;
        }
        openReserveModal(vehicle);
    }
});

modalClose.addEventListener('click', closeModal);
document.getElementById('modalReserve').addEventListener('click', () => {
    if (!selectedVehicle) return;
    if (!window.USER_AUTHENTICATED) {
        window.location.href = window.CONNEXION_URL;
        return;
    }
    const vehicle = selectedVehicle;
    closeModal(() => openReserveModal(vehicle));
});
modalOverlay.addEventListener('click', (e) => {
    if (e.target === modalOverlay) closeModal();
});


/* ============================================
                RÉSERVATION
   ============================================ */

const reserveModalOverlay = document.getElementById('reserveModalOverlay');
const reserveModal = document.getElementById('reserveModal');
const reserveForm = document.getElementById('reserveForm');
const reserveVehicleName = document.getElementById('reserveVehicleName');
const reserveEstimation = document.getElementById('reserveEstimation');
const reserveError = document.getElementById('reserveError');
const reserveModalClose = document.getElementById('reserveModalClose');

let currentVehicleForReservation = null;

function getCookie(name) {
    const value = `; ${document.cookie}`;
    const parts = value.split(`; ${name}=`);
    if (parts.length === 2) return parts.pop().split(';').shift();
}

function openReserveModal(vehicle) {
    currentVehicleForReservation = vehicle;
    if (!modalOverlay.classList.contains('open')) modalReturnFocus = document.activeElement;
    reserveVehicleName.textContent = `Réserver : ${vehicle.marque} ${vehicle.modele}`;
    reserveError.textContent = '';
    reserveEstimation.textContent = '';
    reserveForm.reset();

    reserveModalOverlay.classList.add('open');
    reserveModalOverlay.inert = false;
    reserveModalOverlay.setAttribute('aria-hidden', 'false');
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches || typeof gsap === 'undefined') {
        reserveModalOverlay.style.opacity = '1';
        reserveModal.style.transform = 'scale(1)';
        document.getElementById('date_debut').focus();
        return;
    }
    gsap.to(reserveModalOverlay, { opacity: 1, duration: 0.25 });
    gsap.to(reserveModal, { scale: 1, duration: 0.35, ease: "back.out(1.6)" });
    document.getElementById('date_debut').focus();
}

function closeReserveModal() {
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches || typeof gsap === 'undefined') {
        reserveModalOverlay.classList.remove('open');
        reserveModalOverlay.style.opacity = '';
        reserveModal.style.transform = '';
        reserveModalOverlay.inert = true;
        reserveModalOverlay.setAttribute('aria-hidden', 'true');
        if (modalReturnFocus instanceof HTMLElement) modalReturnFocus.focus();
        return;
    }
    gsap.to(reserveModal, { scale: 0.94, duration: 0.2 });
    gsap.to(reserveModalOverlay, {
        opacity: 0,
        duration: 0.2,
        onComplete: () => {
            reserveModalOverlay.classList.remove('open');
            reserveModalOverlay.inert = true;
            reserveModalOverlay.setAttribute('aria-hidden', 'true');
            if (modalReturnFocus instanceof HTMLElement) modalReturnFocus.focus();
        }
    });
}

document.addEventListener('keydown', (event) => {
    const activeOverlay = reserveModalOverlay.classList.contains('open')
        ? reserveModalOverlay
        : modalOverlay.classList.contains('open') ? modalOverlay : null;

    if (event.key === 'Escape') {
        if (activeOverlay === reserveModalOverlay) closeReserveModal();
        else if (activeOverlay === modalOverlay) closeModal();
        return;
    }

    if (event.key !== 'Tab' || !activeOverlay) return;
    const focusable = [...activeOverlay.querySelectorAll(
        'button:not(:disabled), input:not(:disabled), select:not(:disabled), textarea:not(:disabled), a[href], [tabindex]:not([tabindex="-1"])'
    )];
    if (!focusable.length) return;
    const first = focusable[0];
    const last = focusable[focusable.length - 1];

    if (event.shiftKey && document.activeElement === first) {
        event.preventDefault();
        last.focus();
    } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first.focus();
    }
});

// Calcul en direct de l'estimation quand les dates changent
document.getElementById('date_debut').addEventListener('change', updateEstimation);
document.getElementById('date_fin').addEventListener('change', updateEstimation);

function updateEstimation() {
    const d1 = document.getElementById('date_debut').value;
    const d2 = document.getElementById('date_fin').value;
    if (d1 && d2 && currentVehicleForReservation) {
        const jours = (new Date(d2) - new Date(d1)) / (1000 * 60 * 60 * 24);
        if (jours > 0) {
            const total = jours * currentVehicleForReservation.tarif;
            reserveEstimation.textContent = `${jours} jour(s) × ${currentVehicleForReservation.tarif} MGA = ${total.toLocaleString('fr-FR')} MGA`;
        } else {
            reserveEstimation.textContent = '';
        }
    }
}

reserveForm.addEventListener('submit', (e) => {
    e.preventDefault();
    reserveError.textContent = '';

    const formData = new FormData(reserveForm);
    fetch(`/catalogue/reserver/${currentVehicleForReservation.id}/`, {
        method: 'POST',
        headers: { 'X-CSRFToken': getCookie('csrftoken') },
        body: formData,
    })
        .then(res => res.json())
        .then(data => {
            if (data.success) {
                reserveEstimation.textContent = `Réservation confirmée ! Total : ${data.montant_total.toLocaleString('fr-FR')} MGA pour ${data.nombre_jours} jour(s).`;
                reserveError.textContent = '';
                setTimeout(closeReserveModal, 2000);
            } else {
                reserveError.textContent = data.error || "Une erreur est survenue.";
            }
        })
        .catch(() => {
            reserveError.textContent = "Erreur réseau, réessayez.";
        });
});

reserveModalClose.addEventListener('click', closeReserveModal);
reserveModalOverlay.addEventListener('click', (e) => {
    if (e.target === reserveModalOverlay) closeReserveModal();
});
