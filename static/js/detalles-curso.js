// static/js/detalles-curso.js

document.addEventListener('DOMContentLoaded', function() {
    // Obtener ID del curso de la URL
    const urlPath = window.location.pathname;
    const cursoIdMatch = urlPath.match(/\/curso-detalle\/(\d+)/);
    const cursoId = cursoIdMatch ? cursoIdMatch[1] : null;
    
    if (cursoId) {
        cargarDetallesCurso(cursoId);
        configurarEventosCurso();
        iniciarContadorPromocion();
    }
});

async function cargarDetallesCurso(cursoId) {
    try {
        mostrarLoaderDetalles();
        
        const response = await fetch(`/api/curso-detalle/${cursoId}`);
        const data = await response.json();
        
        if (data.success) {
            mostrarDetallesCurso(data.curso);
            cargarModulosCurso(cursoId);
        } else {
            mostrarErrorDetalles('No se pudo cargar el curso');
        }
    } catch (error) {
        console.error('Error cargando detalles:', error);
        mostrarErrorDetalles('Error al cargar el curso');
    }
}

function mostrarDetallesCurso(curso) {
    // Actualizar título
    if (document.getElementById('cursoTitulo')) {
        document.getElementById('cursoTitulo').textContent = curso.nombre;
    }
    
    // Actualizar descripción
    if (document.getElementById('cursoDescripcion')) {
        document.getElementById('cursoDescripcion').textContent = curso.descripcion_larga;
    }
    
    // Actualizar metadatos
    if (document.getElementById('cursoNivel')) {
        document.getElementById('cursoNivel').textContent = curso.nivel_display;
        document.getElementById('cursoNivelTag').textContent = curso.nivel;
    }
    
    if (document.getElementById('cursoClases')) {
        document.getElementById('cursoClases').textContent = curso.clases_totales;
    }
    
    if (document.getElementById('cursoDuracion')) {
        document.getElementById('cursoDuracion').textContent = curso.duracion_display;
    }
    
    if (document.getElementById('cursoOpiniones')) {
        document.getElementById('cursoOpiniones').textContent = `${curso.rating} · ${curso.rating_count} opiniones`;
    }
    
    // Actualizar estadísticas
    if (document.getElementById('estadisticaEstudiantes')) {
        document.getElementById('estadisticaEstudiantes').textContent = curso.estadisticas.estudiantes.toLocaleString();
        document.getElementById('estadisticaClases').textContent = curso.clases_totales;
        document.getElementById('estadisticaHoras').textContent = curso.duracion_display;
        document.getElementById('estadisticaProyectos').textContent = curso.estadisticas.proyectos;
    }
    
    // Actualizar instructor
    if (document.getElementById('profesorNombre')) {
        document.getElementById('profesorNombre').textContent = curso.instructor_data.nombre;
        document.getElementById('profesorCargo').textContent = curso.instructor_data.cargo;
        document.getElementById('profesorBio').textContent = curso.instructor_data.bio;
        document.getElementById('profesorAvatar').textContent = curso.instructor_data.avatar;
    }
    
    // Actualizar precio si es gratis
    if (curso.es_gratis) {
        const precioElement = document.querySelector('.precio-especial-valor');
        const suscribirseBtn = document.querySelector('.btn-suscribirse-curso');
        
        if (precioElement) {
            precioElement.textContent = 'GRATIS';
            precioElement.style.fontSize = '2.5rem';
        }
        
        if (suscribirseBtn) {
            suscribirseBtn.innerHTML = '<i class="fas fa-play"></i> Comenzar curso gratis';
            suscribirseBtn.onclick = function() {
                inscribirseCursoGratuito(curso.id);
            };
        }
    }
}

async function cargarModulosCurso(cursoId) {
    try {
        const token = localStorage.getItem('access_token');
        const headers = token ? { 'Authorization': `Bearer ${token}` } : {};
        
        const response = await fetch(`/api/curso-detalle/${cursoId}/modulos`, { headers });
        const data = await response.json();
        
        if (data.success) {
            mostrarModulosCurso(data.modulos, data.usuario_suscrito);
        }
    } catch (error) {
        console.error('Error cargando módulos:', error);
    }
}

function mostrarModulosCurso(modulos, usuarioSuscrito) {
    const modulosContainer = document.getElementById('modulosContainer');
    if (!modulosContainer) return;
    
    let html = '';
    
    modulos.forEach((modulo, index) => {
        const moduloDesbloqueado = modulo.desbloqueado || usuarioSuscrito;
        
        html += `
            <div class="modulo">
                <div class="modulo-header ${!moduloDesbloqueado ? 'locked' : ''}" 
                     onclick="toggleModulo(${index}, ${moduloDesbloqueado})">
                    <div class="modulo-titulo">
                        ${moduloDesbloqueado ? '<i class="fas fa-unlock"></i>' : '<i class="fas fa-lock"></i>'}
                        ${modulo.nombre}
                    </div>
                    <div class="modulo-info">
                        <span>${modulo.clases_count} clases</span>
                        <span>${modulo.duracion_total}</span>
                        <i class="fas fa-chevron-down"></i>
                    </div>
                </div>
                
                <div class="modulo-clases" id="modulo-${index}">
                    ${generarClasesHTML(modulo.clases, moduloDesbloqueado)}
                </div>
            </div>
        `;
    });
    
    modulosContainer.innerHTML = html || '<p style="text-align: center; padding: 2rem; color: var(--gray-light);">No hay módulos disponibles</p>';
}

function generarClasesHTML(clases, moduloDesbloqueado) {
    if (!clases || clases.length === 0) {
        return '<p style="text-align: center; padding: 1rem; color: var(--gray-light);">No hay clases disponibles</p>';
    }
    
    let html = '';
    clases.forEach((clase, index) => {
        const claseDesbloqueada = clase.desbloqueado || moduloDesbloqueado;
        
        html += `
            <div class="clase-item ${!claseDesbloqueada ? 'locked' : ''}">
                <div class="clase-numero">${index + 1}</div>
                <div class="clase-info">
                    <div class="clase-titulo">${clase.titulo}</div>
                    <div class="clase-duracion">${clase.duracion}</div>
                </div>
                <div class="clase-acciones">
                    ${claseDesbloqueada ? 
                        `<button class="btn-ver-clase" onclick="verClase(${clase.id})">
                            <i class="fas fa-play"></i>
                            Ver
                        </button>` : 
                        `<span class="btn-ver-clase disabled">
                            <i class="fas fa-lock"></i>
                            Bloqueado
                        </span>`
                    }
                </div>
            </div>
        `;
    });
    
    return html;
}

// Funciones globales para usar en onclick
window.toggleModulo = function(index, desbloqueado) {
    const moduloClases = document.getElementById(`modulo-${index}`);
    const moduloHeader = moduloClases.previousElementSibling;
    
    if (!desbloqueado && moduloHeader.classList.contains('locked')) {
        abrirModalSuscripcion();
        return;
    }
    
    moduloClases.classList.toggle('expanded');
    const icon = moduloHeader.querySelector('.fa-chevron-down');
    if (icon) {
        icon.classList.toggle('fa-chevron-up');
    }
};

window.verClase = function(claseId) {
    // Verificar autenticación primero
    const token = localStorage.getItem('access_token');
    if (!token) {
        window.location.href = '/login-page';
        return;
    }
    
    // Aquí iría la lógica para abrir el reproductor de video
    alert(`Redirigiendo a clase ${claseId}...\nEn una implementación completa, esto abriría el reproductor de video.`);
};

window.inscribirseCursoGratuito = async function(cursoId) {
    try {
        const token = localStorage.getItem('access_token');
        
        if (!token) {
            window.location.href = '/login-page';
            return;
        }
        
        const response = await fetch(`/api/inscribirse-gratis/${cursoId}`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            }
        });
        
        const data = await response.json();
        
        if (data.success) {
            alert('¡Te has inscrito exitosamente!');
            // Recargar los módulos ahora que está inscrito
            cargarModulosCurso(cursoId);
        } else {
            alert('Error: ' + data.error);
        }
    } catch (error) {
        console.error('Error al inscribirse:', error);
        alert('Error al inscribirse en el curso');
    }
};

function configurarEventosCurso() {
    // Botón suscribirse
    const suscribirseBtn = document.getElementById('btnSuscribirse');
    if (suscribirseBtn) {
        suscribirseBtn.addEventListener('click', function() {
            const token = localStorage.getItem('access_token');
            if (!token) {
                window.location.href = '/login-page';
                return;
            }
            abrirModalSuscripcion();
        });
    }
    
    // Botón tomar examen
    const examenBtn = document.getElementById('btnTomarExamen');
    if (examenBtn) {
        examenBtn.addEventListener('click', function() {
            const token = localStorage.getItem('access_token');
            if (!token) {
                window.location.href = '/login-page';
                return;
            }
            alert('Esta función abriría el examen del curso.');
        });
    }
    
    // Botón primera clase
    const primeraClaseBtn = document.getElementById('btnPrimeraClase');
    if (primeraClaseBtn) {
        primeraClaseBtn.addEventListener('click', function() {
            const token = localStorage.getItem('access_token');
            if (!token) {
                window.location.href = '/login-page';
                return;
            }
            alert('Redirigiendo a la primera clase...');
        });
    }
}

function abrirModalSuscripcion() {
    // Aquí mostrarías el modal de suscripción
    alert('Mostrando planes de suscripción...\nEn una implementación completa, esto mostraría un modal con los planes.');
}

function mostrarLoaderDetalles() {
    const elementos = ['cursoTitulo', 'cursoDescripcion', 'modulosContainer'];
    elementos.forEach(id => {
        const el = document.getElementById(id);
        if (el) el.textContent = 'Cargando...';
    });
}

function mostrarErrorDetalles(mensaje) {
    const modulosContainer = document.getElementById('modulosContainer');
    if (modulosContainer) {
        modulosContainer.innerHTML = `
            <div style="text-align: center; padding: 3rem; color: var(--gray-light);">
                <i class="fas fa-exclamation-triangle" style="font-size: 3rem; margin-bottom: 1rem; color: var(--naranja-platzi);"></i>
                <p>${mensaje}</p>
            </div>
        `;
    }
}

function iniciarContadorPromocion() {
    // Simular contador de oferta
    const contadorDias = document.getElementById('contadorDias');
    const contadorHoras = document.getElementById('contadorHoras');
    const contadorMinutos = document.getElementById('contadorMinutos');
    
    if (contadorDias && contadorHoras && contadorMinutos) {
        // Valores iniciales
        let dias = 4, horas = 16, minutos = 45;
        
        setInterval(() => {
            minutos--;
            if (minutos < 0) {
                minutos = 59;
                horas--;
                if (horas < 0) {
                    horas = 23;
                    dias--;
                    if (dias < 0) {
                        dias = 0;
                        horas = 0;
                        minutos = 0;
                    }
                }
            }
            
            contadorDias.textContent = dias;
            contadorHoras.textContent = horas.toString().padStart(2, '0');
            contadorMinutos.textContent = minutos.toString().padStart(2, '0');
        }, 60000); // Actualizar cada minuto
    }
}