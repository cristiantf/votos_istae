# Diario de Desarrollo - Sistema de Votación

Este documento resume el desarrollo de nuevas funcionalidades y el progreso de las historias de usuario.

---

## Funcionalidades Completadas

### Epic: Verificación Avanzada de Votantes

#### Historias de Usuario

- **Confirmación de Voto:** Como **votante**, quiero que el sistema me pida una **confirmación** antes de enviar mi voto para evitar errores.
- **Geolocalización:** Como **administrador**, quiero **capturar la ubicación GPS** del votante al momento de votar para asegurar que el voto se emite desde una ubicación autorizada.
- **Captura de Foto:** Como **administrador**, quiero **capturar una foto del votante** al momento de votar para una verificación de identidad adicional.

#### Procesos Realizados

Para implementar esta funcionalidad, se siguieron los siguientes pasos:

1.  **Modificación de la Base de Datos:**
    - Se actualizó el modelo `Vote` en `src/models.py` para añadir campos para `latitude`, `longitude` y `photo_path`.
    - Se generó y aplicó una migración de base de datos para actualizar el esquema.

2.  **Actualización del Backend (Servidor):**
    - Se modificó la ruta `cast_vote` en `src/voting/routes.py` para aceptar datos JSON.
    - La ruta ahora procesa y guarda la geolocalización y una foto codificada en base64.
    - Las fotos se guardan en el directorio `src/static/uploads/voter_photos`.

3.  **Actualización del Frontend (Navegador):**
    - Se actualizó la plantilla `src/templates/voting/show_lists.html` para incluir JavaScript para la nueva funcionalidad.
    - Se implementó un flujo que pide confirmación, obtiene la geolocalización, abre un modal para tomar una foto con la cámara y envía todos los datos al servidor.

---

### Otras Funcionalidades Completadas Recientemente

- **Historia de Usuario (Completada):** Como **votante**, quiero **ver mi nombre de usuario al iniciar sesión** para una experiencia más personalizada.
- **Historia de Usuario (Completada):** Como **desarrollador**, quiero **evitar la filtración de información sensible** en los mensajes de error para proteger la aplicación contra posibles ataques.
- **Historia de Usuario (Completada):** Como **administrador**, quiero ver los **resultados de la votación en un dashboard con gráficos** para analizar la información de manera más visual e intuitiva.
