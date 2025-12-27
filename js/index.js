let currentLang = 'ES';
let perfilesData = [];
let configData = {};

window.onload = function () {
    const params = new URLSearchParams(window.location.search);
    currentLang = params.get('lang') || 'ES';

    if (!params.get('lang')) {
        let url = window.location.href;
        url += (url.indexOf('?') > -1 ? '&' : '?') + 'lang=ES';
        window.location.href = url;
        return;
    }

    if (typeof config !== 'undefined') {
        configData = config;
    }
    if (typeof perfiles !== 'undefined') {
        perfilesData = perfiles;
    }

    const ciParam = params.get('ci');
    if (ciParam && /^\d{8}$/.test(ciParam)) {
        setTimeout(() => loadStudentProfile(ciParam), 100);
    } else {
        renderStudentGrid(perfilesData);
        setupEventListeners();
    }
};

function renderStudentGrid(students) {
    const grid = document.querySelector('.alumnos-grid');
    if (!grid) return;
    grid.innerHTML = '';

    students.forEach(function (student) {
        const li = document.createElement('li');
        li.className = 'alumno-card';
        li.dataset.ci = student.ci;

        const imagePath = student.imagen.startsWith('/') ? student.imagen : '/' + student.imagen;

        li.innerHTML = `
            <img src="${imagePath}" alt="${student.nombre}" />
            <div class="nombre">${student.nombre}</div>
        `;
        li.style.cursor = 'pointer';
        grid.appendChild(li);
    });
}

function setupEventListeners() {
    const navLeft = document.querySelector('.nav-left');
    if (navLeft && configData.sitio) {
        navLeft.innerHTML = configData.sitio[0] + '<span>' + configData.sitio[1] + '</span> ' + configData.sitio[2];
        document.title = configData.sitio[0] + configData.sitio[1] + ' ' + configData.sitio[2];
    }

    const navUser = document.querySelector('.nav-user');
    if (navUser && configData.saludo) {
        const userName = perfilesData.length > 0 ? perfilesData[0].nombre : 'Usuario';
        navUser.textContent = configData.saludo + ', ' + userName;
    }

    const footer = document.querySelector('footer');
    if (footer && configData.copyRight) {
        footer.textContent = configData.copyRight;
    }

    const btnBuscar = document.querySelector('.search-form button');
    if (btnBuscar && configData.buscar) {
        btnBuscar.textContent = configData.buscar;
    }

    const inputNombre = document.querySelector('.search-form input[name="nombre"]');
    if (inputNombre && configData.nombre) {
        inputNombre.placeholder = configData.nombre + '...';
    }

    if (inputNombre) {
        inputNombre.addEventListener('keyup', function () {
            const texto = this.value.toLowerCase();
            const filtrados = perfilesData.filter(function (p) {
                return p.nombre.toLowerCase().includes(texto);
            });
            if (filtrados.length === 0) {
                const grid = document.querySelector('.alumnos-grid');
                grid.innerHTML = `<div style="text-align:center; padding:50px; color:#889; font-size:1.2em;">
                    ${configData.no_encontrado || 'No encontrado'} ${this.value}
                </div>`;
            } else {
                renderStudentGrid(filtrados);
                attachStudentClickListeners();
            }
        });
    }

    attachStudentClickListeners();

    const searchForm = document.querySelector('.search-form');
    if (searchForm) {
        searchForm.addEventListener('submit', function (e) {
            e.preventDefault();
        });
    }
}

function attachStudentClickListeners() {
    const cards = document.querySelectorAll('.alumno-card');
    cards.forEach(function (card) {
        card.addEventListener('click', function () {
            const ci = this.dataset.ci;
            loadStudentProfile(ci);
        });
    });
}

function loadStudentProfile(ci) {
    if (!ci || !/^\d{8}$/.test(ci)) {
        console.error('CI invalida:', ci);
        return;
    }

    fetch(`/ATI/index.py?ci=${ci}&lang=${currentLang}`, {
        method: 'GET',
        headers: {
            'Content-Type': 'text/html; charset=utf-8'
        },
        credentials: 'include'
    })
    .then(response => {
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        return response.text();
    })
    .then(html => {
        const url = new URL(window.location.href);
        url.searchParams.set('ci', ci);
        window.history.pushState({}, '', url);

        const mainContent = document.getElementById('main-content');
        mainContent.innerHTML = html;
        window.scrollTo(0, 0);
    })
    .catch(error => {
        console.error('Error cargando perfil:', error);
        alert('Error cargando el perfil. Intenta de nuevo.');
    });
}

function goHome() {
    const url = new URL(window.location.href);
    url.searchParams.delete('ci');
    window.history.pushState({}, '', url);

    const mainContent = document.getElementById('main-content');
    mainContent.innerHTML = '<ul class="alumnos-grid"></ul>';
    renderStudentGrid(perfilesData);
    attachStudentClickListeners();
}
