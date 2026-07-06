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
        if (isActive) moveIndicator(item);
    });
}

items.forEach(item => {
    item.addEventListener('click', () => {
        const target = document.getElementById(item.dataset.target);
        target.scrollIntoView({ behavior: 'smooth' });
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

// Le chemin de base des images, injecté depuis le template (voir catalogue.html)
const IMAGE_BASE = window.CATALOGUE_IMAGE_BASE || '/static/image_catalogue/';

let vehiclesData = {};

function renderVehicleCard(v, index, category) {
    const disabled = v.statut !== "dispo" ? "disabled" : "";
    return `
        <article class="vehicle-card" data-category="${category}" data-index="${index}">
            <div class="vehicle-visual">
                <img class="vehicle-photo" src="${IMAGE_BASE}${v.img}" alt="${v.marque} ${v.modele}">
            </div>
            <div class="vehicle-info">
                <div class="vehicle-availability" data-status="${v.statut}">
                    <span class="dot"></span>${statutLabels[v.statut]}
                </div>
                <h3 class="vehicle-name">${v.marque}<strong>${v.modele}</strong></h3>
                <p class="vehicle-price"><span class="amount">${v.tarif} MGA</span> / jour</p>
                <div class="vehicle-actions">
                    <button class="btn btn-ghost" data-action="details" data-category="${category}" data-index="${index}">Voir les détails</button>
                    <button class="btn btn-primary" data-action="reserve" data-category="${category}" data-index="${index}" ${disabled}>Réserver</button>
                </div>
            </div>
        </article>
    `;
}

function initVehicleCardAnimations() {
    gsap.registerPlugin(ScrollTrigger);

    document.querySelectorAll('.vehicle-card').forEach((card, i) => {
        const fromX = i % 2 === 0 ? -80 : 80;
        const tl = gsap.timeline({ paused: true });
        tl.fromTo(card,
            { opacity: 0, x: fromX },
            { opacity: 1, x: 0, duration: 0.7, ease: "power3.out" }
        )
        .fromTo(card.querySelector('.vehicle-photo'),
            { scale: 1.15 },
            { scale: 1, duration: 0.9, ease: "power2.out" },
            "-=0.6"
        );

        ScrollTrigger.create({
            trigger: card,
            start: "top 75%",
            end: "bottom 15%",
            onEnter: () => tl.play(),
            onLeave: () => tl.reverse(),
            onEnterBack: () => tl.play(),
            onLeaveBack: () => tl.reverse()
        });
    });
}

// Chargement des véhicules depuis l'API Django
fetch('/catalogue/api/vehicules/')
    .then(response => response.json())
    .then(data => {
        vehiclesData = data;
        Object.keys(vehiclesData).forEach(category => {
            const grid = document.getElementById(category + 'Grid');
            if (!grid) return;
            grid.innerHTML = vehiclesData[category].map((v, index) => renderVehicleCard(v, index, category)).join('');
        });
        initVehicleCardAnimations();
    })
    .catch(err => console.error('Erreur chargement véhicules:', err));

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
    modalPhoto.src = IMAGE_BASE + v.img;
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
          <span class="spec-value" ${typeof s.value === 'number' ? `data-target="${s.value}" data-suffix="${s.suffix || ''}"` : ''}>
            ${typeof s.value === 'number' ? '0' + (s.suffix || '') : s.value}
          </span>
        </div>
    `).join('');

    modalOverlay.classList.add('open');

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
}

function closeModal() {
    gsap.to(modal, { scale: 0.94, duration: 0.2 });
    gsap.to(modalOverlay, {
        opacity: 0,
        duration: 0.2,
        onComplete: () => modalOverlay.classList.remove('open')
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
    reserveVehicleName.textContent = `Réserver : ${vehicle.marque} ${vehicle.modele}`;
    reserveError.textContent = '';
    reserveEstimation.textContent = '';
    reserveForm.reset();

    reserveModalOverlay.classList.add('open');
    gsap.to(reserveModalOverlay, { opacity: 1, duration: 0.25 });
    gsap.to(reserveModal, { scale: 1, duration: 0.35, ease: "back.out(1.6)" });
}

function closeReserveModal() {
    gsap.to(reserveModal, { scale: 0.94, duration: 0.2 });
    gsap.to(reserveModalOverlay, {
        opacity: 0,
        duration: 0.2,
        onComplete: () => reserveModalOverlay.classList.remove('open')
    });
}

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
