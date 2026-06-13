window.addEventListener('DOMContentLoaded', function() {
        
    let map;
    let vectorSource;
    let vistaOriginal; // Guardará la posición inicial del mapa para la función Volver

    // Coordenadas fijas para Makkah y Medina
    const coordenadasSalatFijas = {
        makkah: { coords: [39.8262, 21.4225], name: "Makkah (La Meca)" },
        medina: { coords: [39.6122, 24.4686], name: "Medina" }
    };

    // =========================================================================
    // LEER INGREDIENTES DESDE LA BASE DE DATOS
    // =========================================================================
    let coordenadasIngredientes = {};
    const ingredientesDataScript = document.getElementById('ingredientes-data');
    
    if (ingredientesDataScript) {
        try {
            coordenadasIngredientes = JSON.parse(ingredientesDataScript.textContent);
        } catch (e) {
            console.error("Error al parsear los ingredientes dinámicos desde la BD:", e);
        }
    }

    // Inicializar el mapa vacío
    if (typeof ol !== 'undefined') {
        try {
            vectorSource = new ol.source.Vector();
            const vectorLayer = new ol.layer.Vector({ source: vectorSource });

            // Guardamos la configuración de inicio
            const centroInicial = ol.proj.fromLonLat([0, 20]);
            const zoomInicial = 2;

            vistaOriginal = { center: centroInicial, zoom: zoomInicial };

            map = new ol.Map({
                target: 'map',
                layers: [
                    new ol.layer.Tile({
                        source: new ol.source.OSM()
                    }),
                    vectorLayer
                ],
                view: new ol.View({
                    center: centroInicial,
                    zoom: zoomInicial
                })
            });

            setTimeout(function() { map.updateSize(); }, 300);

            // =========================================================================
            // CLICK EN EL MAPA: DETECTAR MARCADOR O EXTRAER HORARIO DE SALAT REGIONAL
            // =========================================================================
            map.on('click', function(evt) {
                // Primero verificamos si el usuario ha pulsado sobre un punto verde de ingredientes existente
                const feature = map.forEachFeatureAtPixel(evt.pixel, f => f);
                
                if (feature) {
                    // Si pulsó un ingrediente, disparamos su modal nativo de la farmacia
                    if (typeof Swal !== 'undefined') {
                        Swal.fire({
                            title: feature.get('name'),
                            text: feature.get('info'),
                            icon: 'info',
                            confirmButtonColor: '#2d6a4f'
                        });
                    }
                    return; // Detenemos la ejecución para que no busque horarios de rezo aquí
                }

                // SI PULSÓ EN CUALQUIER OTRA PARTE DEL MAPA VACÍA: Extraemos Salat por Coordenadas
                const coordenadasClick = ol.proj.toLonLat(evt.coordinate);
                const lon = coordenadasClick[0];
                const lat = coordenadasClick[1];

                // Pasamos las coordenadas. La función se encargará de buscar el nombre de la ciudad de forma automática.
                consultarYMostrarSalat(lat, lon, null);
            });

        } catch (e) {
            console.error("Error en inicialización del mapa:", e);
        }
    }

    // =========================================================================
    // FUNCIÓN: CONSULTAR API DE SALAT (ALADHAN) Y MOSTRAR SWEETALERT (CON NOMBRE DE CIUDAD)
    // =========================================================================
    function consultarYMostrarSalat(lat, lon, nombreFijo) {
        if (typeof Swal === 'undefined') return;

        // Loader estético inicial indicando las coordenadas exactas de la pulsación
        Swal.fire({
            title: 'Consultando Horarios de Salat...',
            html: `Buscando región en coordenadas: [${lat.toFixed(4)}°, ${lon.toFixed(4)}°]<br><br><span style="color:#2d6a4f">Sincronizando ubicación y tiempos de rezo...</span>`,
            allowOutsideClick: false,
            didOpen: () => { Swal.showLoading(); }
        });

        // Llamada a la API pasando latitud y longitud dinámicas
        fetch(`https://api.aladhan.com/v1/timings?latitude=${lat}&longitude=${lon}&method=2`)
        .then(response => response.json())
        .then(res => {
            if (res.code === 200 && res.data && res.data.timings) {
                const t = res.data.timings;
                const fechaHijri = res.data.date.hijri ? `${res.data.date.hijri.day} de ${res.data.date.hijri.month.es || res.data.date.hijri.month.en} (${res.data.date.hijri.year} AH)` : '';

                // DETERMINE EL NOMBRE DEL LUGAR: 
                // Si viene de un botón fijo (Makkah/Medina) usamos ese nombre. 
                // Si viene de un click libre en el mapa, extraemos y formateamos la "timezone" que devuelve la API (Ej: "Europe/Madrid" -> "Madrid (Europe)")
                let nombreLugarDetectado = nombreFijo;
                if (!nombreLugarDetectado && res.data.meta && res.data.meta.timezone) {
                    const partesTimezone = res.data.meta.timezone.split('/');
                    if (partesTimezone.length > 1) {
                        // Cambiamos el orden para que se lea primero la Ciudad y luego el Continente/Región
                        nombreLugarDetectado = `${partesTimezone[partesTimezone.length - 1].replace('_', ' ')} (${partesTimezone[0]})`;
                    } else {
                        nombreLugarDetectado = res.data.meta.timezone;
                    }
                }
                // Si por algún motivo falla lo anterior, dejamos una etiqueta por defecto
                if (!nombreLugarDetectado) {
                    nombreLugarDetectado = `Posición [${lat.toFixed(2)}°, ${lon.toFixed(2)}°]`;
                }

                // Diseño en HTML incluyendo Nombre detectado, coordenadas exactas y la tabla de horarios
                const tablaHTML = `
                    <div style="text-align: left; font-size: 15px; margin-top: 10px;">
                        <p style="text-align: center; margin-bottom: 5px; color:#666; font-size:13px;"><b>Coordenadas:</b> Lat: ${lat.toFixed(4)}° | Lon: ${lon.toFixed(4)}°</p>
                        <p style="text-align: center; margin-bottom: 15px; color:#888; font-size:12px;"><i>Fecha Islámica: ${fechaHijri}</i></p>
                        
                        <div style="display:flex; justify-content: space-between; padding: 8px; border-bottom: 1px solid #eee;"><b>🌅 Fajr (Alba):</b> <span style="font-weight:bold; color:#1b4332;">${t.Fajr}</span></div>
                        <div style="display:flex; justify-content: space-between; padding: 8px; border-bottom: 1px solid #eee;"><b>☀️ Shuruq (Amanecer):</b> <span>${t.Sunrise}</span></div>
                        <div style="display:flex; justify-content: space-between; padding: 8px; border-bottom: 1px solid #eee;"><b>☀️ Dhuhr (Mediodía):</b> <span style="font-weight:bold; color:#1b4332;">${t.Dhuhr}</span></div>
                        <div style="display:flex; justify-content: space-between; padding: 8px; border-bottom: 1px solid #eee;"><b>⛅ Asr (Tarde):</b> <span style="font-weight:bold; color:#1b4332;">${t.Asr}</span></div>
                        <div style="display:flex; justify-content: space-between; padding: 8px; border-bottom: 1px solid #eee;"><b>🌇 Maghrib (Puesta de sol):</b> <span style="font-weight:bold; color:#d90429;">${t.Maghrib}</span></div>
                        <div style="display:flex; justify-content: space-between; padding: 8px;"><b>🌙 Isha (Noche):</b> <span style="font-weight:bold; color:#1b4332;">${t.Isha}</span></div>
                    </div>
                `;

                Swal.fire({
                    title: `🕋 Salat en ${nombreLugarDetectado}`,
                    html: tablaHTML,
                    icon: 'success',
                    confirmButtonColor: '#2d6a4f',
                    confirmButtonText: 'Entendido'
                });
            } else {
                Swal.fire("Error", "No se pudieron calcular los horarios para esta región específica.", "error");
            }
        })
        .catch(err => {
            console.error("Error al obtener Salat:", err);
            Swal.fire("Error de red", "No se pudo sincronizar con los servidores de Salat.", "error");
        });
    }

    // =========================================================================
    // EVENTO: CONTROLADORES DE LOS 3 BOTONES FLOTANTES
    // =========================================================================
    $('.btn-salat').click(function(e) {
        e.preventDefault();
        const destino = $(this).data('place');

        if (!map) return;

        if (destino === 'reset') {
            map.getView().animate({
                center: vistaOriginal.center,
                zoom: vistaOriginal.zoom,
                duration: 1200
            });
            if (typeof toastr !== 'undefined') toastr.success("Mapa restaurado a la vista original.");
        } else {
            const dataLugar = coordenadasSalatFijas[destino];
            if (dataLugar) {
                map.getView().animate({
                    center: ol.proj.fromLonLat(dataLugar.coords),
                    zoom: 12, 
                    duration: 1200
                });

                // Al ser botón fijo, le enviamos el nombre hardcodeado ("Makkah" o "Medina") para asegurar la traducción
                consultarYMostrarSalat(dataLugar.coords[1], dataLugar.coords[0], dataLugar.name);
            }
        }
    });

    // =========================================================================
    // LÓGICA ORIGINAL DEL ASESOR VIVO CON IA (TOTALMENTE INTACTO)
    // =========================================================================
    $('.mood-btn').click(function() {
        const $botonPulsado = $(this);
        const moodTexto = $botonPulsado.text().trim();
        
        const keywordsBoton = $botonPulsado.data('keywords') ? $botonPulsado.data('keywords').toLowerCase() : '';
        const nombreInternoMood = $botonPulsado.data('mood') ? $botonPulsado.data('mood').toLowerCase() : '';
        
        $('.mood-btn').removeClass('active');
        $botonPulsado.addClass('active');

        $('.product-card').removeClass('recommendation-glow');
        if (vectorSource) vectorSource.clear();
        
        if (typeof toastr !== 'undefined') {
            toastr.clear();
            toastr.info("Nuestra IA está analizando el catálogo de la farmacia en tiempo real...", "Consultando Experto", { timeOut: 0 });
        }

        const csrftoken = document.querySelector('[name=csrfmiddlewaretoken]') ? document.querySelector('[name=csrfmiddlewaretoken]').value : '';

        fetch('/asesor-ia-api/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrftoken
            },
            body: JSON.stringify({ mood: moodTexto })
        })
        .then(response => response.json())
        .then(data => {
            if (typeof toastr !== 'undefined') toastr.clear();

            if (data.producto_id) {
                let tarjetaEncontrada = $(`.product-card[data-id="${data.producto_id}"]`);
                let textTarjeta = "";

                if (tarjetaEncontrada.length > 0) {
                    tarjetaEncontrada.addClass('recommendation-glow');
                    $('html, body').animate({
                        scrollTop: tarjetaEncontrada.offset().top - 150
                    }, 800);
                    textTarjeta = tarjetaEncontrada.text().toLowerCase();
                }

                const explicacionIA = data.explicacion ? data.explicacion.toLowerCase() : '';

                Object.keys(coordenadasIngredientes).forEach(ingrediente => {
                    const ingredienteMinuscula = ingrediente.toLowerCase().trim();
                    const palabrasClaveIngrediente = ingredienteMinuscula.split(/\s+/).filter(p => p.replace(/[()]/g, '').length > 2);

                    let hayCoincidencia = false;

                    hayCoincidencia = palabrasClaveIngrediente.some(palabra => {
                        const pLimpia = palabra.replace(/[()]/g, '');
                        return explicacionIA.includes(pLimpia) || 
                               keywordsBoton.includes(pLimpia) || 
                               nombreInternoMood.includes(pLimpia) ||
                               (textTarjeta && textTarjeta.includes(pLimpia));
                    });

                    if (!hayCoincidencia) {
                        if (explicacionIA.includes(ingredienteMinuscula) || ingredienteMinuscula.includes(explicacionIA)) {
                            hayCoincidencia = true;
                        }
                    }

                    if (hayCoincidencia) {
                        const datosOrigen = coordenadasIngredientes[ingrediente];
                        const yaExiste = vectorSource.getFeatures().some(f => f.get('name') === datosOrigen.name);
                        
                        if (!yaExiste) {
                            const feature = new ol.Feature({
                                geometry: new ol.geom.Point(ol.proj.fromLonLat(datosOrigen.coords)),
                                name: datosOrigen.name,
                                info: datosOrigen.info
                            });
                            
                            feature.setStyle(new ol.style.Style({
                                image: new ol.style.Circle({
                                    radius: 11,
                                    fill: new ol.style.Fill({ color: '#2d6a4f' }),
                                    stroke: new ol.style.Stroke({ color: '#ffffff', width: 3 })
                                })
                            }));

                            vectorSource.addFeature(feature);
                        }
                    }
                });

                if (map && vectorSource && vectorSource.getFeatures().length > 0) {
                    const extensionTotal = vectorSource.getExtent();
                    
                    if (vectorSource.getFeatures().length === 1) {
                        const coordenadaUnica = vectorSource.getFeatures()[0].getGeometry().getCoordinates();
                        map.getView().animate({
                            center: coordenadaUnica,
                            zoom: 4,
                            duration: 1000
                        });
                    } else {
                        map.getView().fit(extensionTotal, {
                            size: map.getSize(),
                            padding: [50, 50, 50, 50],
                            duration: 1000
                        });
                    }
                }

                if (typeof toastr !== 'undefined') {
                    toastr.success(data.explicacion, "Recomendación Inteligente", { timeOut: 9000 });
                }

                if (window.speechSynthesis) {
                    window.speechSynthesis.cancel();
                    const msg = new SpeechSynthesisUtterance(data.explicacion);
                    msg.lang = 'es-ES';
                    window.speechSynthesis.speak(msg);
                }

            } else {
                if (typeof toastr !== 'undefined') {
                    toastr.warning("La IA no ha podido asociar un producto específico en este instante.");
                }
            }
        })
        .catch(error => {
            console.error("Error al conectar con el endpoint de IA:", error);
            if (typeof toastr !== 'undefined') {
                toastr.clear();
                toastr.error("No se pudo conectar con el motor inteligente del servidor.");
            }
        });
    });
});