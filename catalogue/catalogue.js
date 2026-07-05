const items = document.querySelectorAll('.nav-item');
const sections = document.querySelectorAll('main section');
const indicator = document.getElementById('navIndicator');
const nav = document.getElementById('nav');

function moveIndicator(activeItem) {
    if (!activeItem)
		return;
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
      	if (isActive) 
			moveIndicator(item);
    });
}

items.forEach(item => {
	item.addEventListener('click', () => {
    	const target = document.getElementById(item.dataset.target);
      	target.scrollIntoView({ behavior: 'smooth' });
    });
});

  // la section visible détermine l'item actif
const observer = new IntersectionObserver((entries) => {
	entries.forEach(entry => {
    	if (entry.isIntersecting) {
        	setActive(entry.target.id);
      	}
    });
}, { rootMargin: '-40% 0px -50% 0px', threshold: 0 });

sections.forEach(section => observer.observe(section));

  // Recalcule la position si la fenêtre est redimensionnée
window.addEventListener('resize', () => {
	const activeItem = document.querySelector('.nav-item.active');
    if (activeItem)
		moveIndicator(activeItem);
});

	/* ============================================
     				DONNÉES VÉHICULES
    ============================================ */

const vehiclesData = {
	citadine:
	[
    	{
			marque: "Citroën", modele: "C3", img: "image/citroen_c3.jpg",
    	  	tarif: "100 000", motorisation: "Essence", places: 4, annee: 2015,
    	  	boite: "Manuelle", conso: 5.0, transmission: "2 roues motrices",
    	  	caution: 1000000, statut: "dispo"
		},
    	{
			marque: "Renault", modele: "Clio", img: "image/clio_4.jpg",
    	  	tarif: "120 000", motorisation: "Essence", places: 4, annee: 2013,
    	  	boite: "Manuelle", conso: 5.0, transmission: "2 roues motrices",
    	  	caution: 1000000, statut: "dispo"
		},
    	{
			marque: "Peugeot", modele: "208", img: "image/208_hybride.jpg",
    	 	 tarif: "150 000", motorisation: "Hybride", places: 4, annee: 2023,
    	  	boite: "Automatique", conso: 3.5, transmission: "2 roues motrices",
    	  	caution: 1000000, statut: "reserve"
		},
    	{ 
			marque: "Toyota", modele: "Yaris", img: "image/yaris_hybride.jpg",
    	  	tarif: "150 000", motorisation: "Hybride", places: 4, annee: 2023,
    	  	boite: "Automatique", conso: 4.2, transmission: "2 roues motrices",
    	  	caution: 1000000, statut: "dispo"
		},
    	{ 
			marque: "Fiat", modele: "500", img: "image/fiat_500.jpg",
    	  	tarif: "135 000", motorisation: "Essence", places: 4, annee: 2020,
    	  	boite: "Manuelle", conso: 5.0, transmission: "2 roues motrices",
    	 	caution: 1000000, statut: "dispo"
		},
    	{
			marque: "Hyundai", modele: "i10", img: "image/i10.jpg",
    	  	tarif: "90 000", motorisation: "Essence", places: 4, annee: 2020,
    		boite: "Manuelle", conso: 5.1, transmission: "2 roues motrices",
    		caution: 1000000, statut: "entretien"
		},
    	{ 
			marque: "Volkswagen", modele: "Polo", img: "image/polo.jpg",
    	  	tarif: "150 000", motorisation: "Essence", places: 4, annee: 2015,
    	  	boite: "Manuelle", conso: 5.5, transmission: "2 roues motrices",
    	  	caution: 1000000, statut: "dispo"
		},
    	{ 
			marque: "Dacia", modele: "Sandero", img: "image/dacia_sandero.jpg",
    	  	tarif: "110 000", motorisation: "Essence", places: 4, annee: 2015,
    	  	boite: "Manuelle", conso: 5.8, transmission: "2 roues motrices",
    	  	caution: 1000000, statut: "dispo"
		}
	],

	berline:
	[
    {
		marque: "Peugeot", modele: "508", img: "image/508.jpg",
    	tarif: "190 000", motorisation: "Diesel", places: 5, annee: 2016,
    	boite: "Automatique", conso: 5.3, transmission: "2 roues motrices",
    	caution: 1000000, statut: "dispo"
	},
    {
		marque: "Volkswagen", modele: "Passat", img: "image/passat.jpg",
      	tarif: "200 000", motorisation: "Diesel", places: 5, annee: 2020,
      	boite: "Automatique", conso: 5.6, transmission: "2 roues motrices",
      	caution: 1000000, statut: "dispo"
	},
    { 	
		marque: "Skoda", modele: "Octavia", img: "image/octavia.jpg",
      	tarif: "200 000", motorisation: "Diesel", places: 5, annee: 2020,
      	boite: "Manuelle", conso: 5.1, transmission: "2 roues motrices",
      	caution: 1000000, statut: "reserve"
	},
    {
		marque: "Renault", modele: "Talisman", img: "image/talisman.jpg",
    	tarif: "200 000", motorisation: "Diesel", places: 5, annee: 2020,
    	boite: "Automatique", conso: 5.4, transmission: "2 roues motrices",
    	caution: 1000000, statut: "dispo"
	},
    {
		marque: "Audi", modele: "A6 Break", img: "image/a6.jpg",
    	tarif: "250 000", motorisation: "Hybride", places: 5, annee: 2020,
    	boite: "Automatique", conso: 4.8, transmission: "2 roues motrices",
    	caution: 1000000, statut: "dispo"
	},
    {
		marque: "BMW", modele: "330E Touring", img: "image/330e_touring.jpg",
    	tarif: "225 000", motorisation: "Diesel", places: 5, annee: 2020,
    	boite: "Automatique", conso: 5.9, transmission: "2 roues motrices",
    	caution: 1000000, statut: "entretien"
	},
    {
		marque: "Audi", modele: "A4 Break", img: "image/a4.jpg",
    	tarif: "220 000", motorisation: "Diesel", places: 5, annee: 2020,
    	boite: "Automatique", conso: 5.7, transmission: "4 roues motrices",
    	caution: 1000000, statut: "dispo"
	},
    {
		marque: "Mercedes", modele: "Classe C 300DE", img: "image/classe_c_300de.jpg",
    	tarif: "300 000", motorisation: "Diesel", places: 5, annee: 2020,
    	boite: "Automatique", conso: 6.0, transmission: "2 roues motrices",
    	caution: 1000000, statut: "dispo"
	}
	],

	suv:
	[
    {
		marque: "Volkswagen", modele: "Amarok", img: "image/amarok.jpg",
    	tarif: "350 000", motorisation: "diesel", places: 5, annee: 2020,
      	boite: "Automatique", conso: 5.9, transmission: "4x4",
      	caution: 1000000, statut: "dispo"
	},
    { 
		marque: "Range Rover", modele: "Velar", img: "image/range_rover_velar.jpg",
      	tarif: "370 000", motorisation: "Hybride", places: 5, annee: 2023,
      	boite: "Automatique", conso: 5.7, transmission: "4x4",
      	caution: 1000000, statut: "dispo"
	},
    {
		marque: "Toyota", modele: "Hilux", img: "image/toyota_hilux.jpg",
      	tarif: "350 000", motorisation: "Hybride", places: 5, annee: 2019,
      	boite: "Automatique", conso: 5.5, transmission: "4x4",
      	caution: 1000000, statut: "reserve"
	},
    {
		marque: "Ford", modele: "F-150", img: "image/f-150.jpg",
      	tarif: "400 000", motorisation: "Essence", places: 5, annee: 2020,
      	boite: "Automatique", conso: 6.2, transmission: "4x4",
      	caution: 1000000, statut: "dispo"
	},
    {
		marque: "Mitsubishi", modele: "Triton", img: "image/triton.jpg",
      	tarif: "310 000", motorisation: "Diesel", places: 5, annee: 2020,
      	boite: "Automatique", conso: 5.8, transmission: "4x4",
      	caution: 1000000, statut: "dispo"
	},
    { 
		marque: "Toyota", modele: "Fortuner", img: "image/fortuner.jpg",
      	tarif: "380 000", motorisation: "Diesel", places: 5, annee: 2020,
      	boite: "Manuelle", conso: 6.5, transmission: "4x4",
      	caution: 1000000, statut: "entretien"
	},
    { 
		marque: "Nissan", modele: "Navara", img: "image/navara.jpg",
      	tarif: "300 000", motorisation: "Diesel", places: 5, annee: 2015,
      	boite: "Automatique", conso: 5.6, transmission: "4x4",
      	caution: 1000000, statut: "dispo"
	},
    {
		marque: "Jeep", modele: "Wrangler", img: "image/jeep_wrangler.jpg",
      	tarif: "400 000", motorisation: "Diesel", places: 5, annee: 2020,
      	boite: "Automatique", conso: 6.4, transmission: "4x4",
      	caution: 1000000, statut: "dispo" 
	}
	],

  	sportive:
  	[
    {
    	marque: "BMW", modele: "M3 F80", img: "image/m3f80.jpg",
    	tarif: "500 000", motorisation: "Essence", places: 4, annee: 2020,
    	boite: "Manuelle", conso: 6.5, transmission: "propulsion",
    	caution: 1000000, statut: "dispo"
    },
    {
    	marque: "Volkswagen", modele: "Golf 7R", img: "image/golf7.jpg",
    	tarif: "450 000", motorisation: "Essence", places: 4, annee: 2018,
    	boite: "Manuelle", conso: 6.8, transmission: "4 roues motrices",
    	caution: 1000000, statut: "reserve"
    },
    {
    	marque: "Mitsubishi", modele: "Evo X", img: "image/evo_x.jpg",
    	tarif: "500 000", motorisation: "Essence", places: 4, annee: 2012,
    	boite: "Manuelle", conso: 7.0, transmission: "4 roues motrices",
		caution: 1000000, statut: "dispo"
    },
    {
    	marque: "Audi", modele: "RS 5", img: "image/rs5.jpg",
    	tarif: "550 000", motorisation: "Essence", places: 5, annee: 2020,
    	boite: "Automatique", conso: 7.2, transmission: "4 roues motrices",
    	caution: 1000000, statut: "entretien"
    },
    {
    	marque: "Ford", modele: "Mustang", img: "image/mustang.jpg",
    	tarif: "800 000", motorisation: "Essence", places: 2, annee: 2020,
    	boite: "Manuelle", conso: 6.9, transmission: "propulsion",
    	caution: 3000000, statut: "dispo"
    },
    {
    	marque: "Subaru", modele: "Impreza", img: "image/impreza.jpg",
    	tarif: "500 000", motorisation: "Essence", places: 4, annee: 2013,
    	boite: "Manuelle", conso: 8.2, transmission: "4 roues motrices",
    	caution: 1200000, statut: "dispo"
    },
    {
    	marque: "Mercedes", modele: "190E EVO2", img: "image/190e.jpg",
    	tarif: "600 000", motorisation: "Essence", places: 4, annee: 2000,
    	boite: "Manuelle", conso: 6.5, transmission: "4 roues motrices",
    	caution: 2000000, statut: "dispo"
    },
    {
    	marque: "Honda", modele: "Civic Type R", img: "image/civic.jpg",
    	tarif: "490 000", motorisation: "Essence", places: 4, annee: 2020,
    	boite: "Manuelle", conso: 8.5, transmission: "4 roues motrices",
    	caution: 1000000, statut: "entretien"
    }
	],

	utilitaire:
	[
    {
		marque: "Renault", modele: "Trafic", img: "image/trafic.jpg",
    	tarif: "440 000", motorisation: "Diesel", places: 3, annee: 2020,
    	boite: "Manuelle", conso: 7.5, transmission: "2 roues motrices",
    	caution: 1000000, statut: "dispo"
	},
    {
		marque: "Citroën", modele: "Jumpy", img: "image/jympy.jpg",
    	tarif: "440 000", motorisation: "Diesel", places: 3, annee: 2020,
    	boite: "Manuelle", conso: 7.3, transmission: "2 roues motrices",
    	caution: 1000000, statut: "dispo"
	},
    {
		marque: "Peugeot", modele: "Expert", img: "image/expert.jpg",
    	tarif: "440 000", motorisation: "Diesel", places: 3, annee: 2020,
    	boite: "Manuelle", conso: 7.4, transmission: "2 roues motrices",
    	caution: 1000000, statut: "reserve"
	},
    {
		marque: "Ford", modele: "Transit Custom", img: "image/transit.jpg",
    	tarif: "440 000", motorisation: "Diesel", places: 3, annee: 2020,
    	boite: "Manuelle", conso: 7.8, transmission: "2 roues motrices",
    	caution: 1000000, statut: "dispo"
	},
    {
		marque: "Fiat", modele: "Ducato", img: "image/ducato.jpg",
    	tarif: "440 000", motorisation: "Diesel", places: 3, annee: 2020,
    	boite: "Manuelle", conso: 8.5, transmission: "2 roues motrices",
    	caution: 1000000, statut: "dispo"
	},
    {
		marque: "Renault", modele: "Master", img: "image/master.jpg",
    	tarif: "440 000", motorisation: "Diesel", places: 3, annee: 2020,
    	boite: "Manuelle", conso: 8.7, transmission: "2 roues motrices",
    	caution: 1000000, statut: "entretien"
	},
    {
		marque: "Mercedes", modele: "Vito", img: "image/vito.jpg",
    	tarif: "440 000", motorisation: "Diesel", places: 6, annee: 2020,
    	boite: "Automatique", conso: 7.9, transmission: "2 roues motrices",
    	caution: 1000000, statut: "dispo"
	},
    {
		marque: "Volkswagen", modele: "Transporter", img: "image/transporter.jpg",
    	tarif: "450 000", motorisation: "Diesel", places: 6, annee: 2020,
    	boite: "Manuelle", conso: 8.0, transmission: "2 roues motrices",
    	caution: 1050000, statut: "dispo"
	}
	]

};

const statutLabels = {
	dispo: "Disponible",
	reserve: "Réservé",
	entretien: "En entretien"
};

function renderVehicleCard(v, index, category) {
    const disabled = v.statut !== "dispo" ? "disabled" : "";
    return `
    	<article class="vehicle-card" data-category="${category}" data-index="${index}">
        	<div class="vehicle-visual">
          		<img class="vehicle-photo" src="${v.img}" alt="${v.marque} ${v.modele}">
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

			// Rend chaque catégorie dans sa grille correspondante (id = "{catégorie}Grid")
Object.keys(vehiclesData).forEach(category => {
    const grid = document.getElementById(category + 'Grid');
    if (!grid)
		return;
    grid.innerHTML = vehiclesData[category].map((v, index) => renderVehicleCard(v, index, category)).join('');
});

			/* ---- Animation d'entrée : slide horizontal */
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
	modalPhoto.src = v.img;
	modalName.textContent = `${v.marque} ${v.modele}`;
	const specs = [
      	{ label: "Motorisation", value: v.motorisation },
      	{ label: "Places", value: v.places, suffix: "" },
      	{ label: "Année", value: v.annee, suffix: "" },
      	{ label: "Boîte", value: v.boite },
      	{ label: "Consommation moy.", value: v.conso, suffix: " L/100km" },
      	{ label: "Transmission", value: v.transmission },
      	{ label: "Caution", value: v.caution, suffix: "MGA" }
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

    // Compte-jusqu'à sur les valeurs numériques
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
    if (!btn)
		return;
    const category = btn.dataset.category;
    const index = parseInt(btn.dataset.index);
    const vehicle = vehiclesData[category][index];
    if (btn.dataset.action === 'details') {
      openModal(vehicle);
	}
	if (btn.dataset.action === 'reserve') {
        console.log('Réservation demandée pour :', vehicle.marque, vehicle.modele);
	}
});

modalClose.addEventListener('click', closeModal);
modalOverlay.addEventListener('click', (e) => {
	if (e.target === modalOverlay)
		closeModal();
});