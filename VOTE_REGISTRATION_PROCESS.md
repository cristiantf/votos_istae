# Proceso de Registro de Voto y Depuración del Error 404

Este documento describe el flujo completo para registrar un voto en el sistema y detalla el proceso de diagnóstico y solución de un error `404 Not Found` persistente que ocurrió durante el desarrollo.

## Flujo de Registro de Voto: Del Frontend al Backend

El proceso de votación es una secuencia de varios pasos que involucra la interacción del usuario, la captura de datos del navegador y la comunicación segura con el servidor.

1.  **Selección de Lista (Frontend)**:
    *   El usuario visita la página de votación (`/voting/<period_id>/lists`).
    *   El frontend, renderizado a través de la plantilla `show_lists.html`, muestra las listas de candidatos para el período electoral actual.
    *   Cada botón de "Votar" tiene atributos de datos (`data-*`) que contienen la información necesaria: `data-period-id`, `data-list-id`, `data-list-name`, y `data-vote-url` (que es la URL para enviar el voto, generada por `url_for('voting.cast_vote', ...)`).

2.  **Confirmación y Captura de Geolocalización (Frontend)**:
    *   Al hacer clic en "Votar", un script de JavaScript primero pide al usuario que confirme su elección mediante una alerta (`confirm()`).
    *   Si el usuario confirma, el script solicita su geolocalización a través de la API del navegador (`navigator.geolocation.getCurrentPosition`).
    *   Si el usuario deniega el permiso o la API falla, el proceso se detiene con una alerta.

3.  **Captura de Fotografía (Frontend)**:
    *   Tras obtener la ubicación, se abre una ventana modal que activa la cámara del dispositivo (`navigator.mediaDevices.getUserMedia`).
    *   El usuario se toma una foto. La imagen se captura en un elemento `<canvas>` y se convierte a formato Base64 (una cadena de texto que representa la imagen).

4.  **Envío de Datos (Frontend -> Backend)**:
    *   Con el ID de la lista, la latitud, la longitud y la foto en formato Base64, el frontend realiza una petición `POST` a la URL obtenida en el paso 1 (ej: `/voting/1/cast_vote`).
    *   La petición se envía usando la API `fetch` con un `Content-Type` de `application/json`. El cuerpo de la petición es un objeto JSON que contiene todos los datos recopilados.

5.  **Recepción y Validación (Backend)**:
    *   La petición `POST` es recibida por la función `cast_vote` en `src/voting/routes.py`.
    *   El decorador `@login_required` asegura que solo los usuarios autenticados pueden proceder.
    *   La función primero comprueba si el `voter_id` asociado al usuario (`current_user.voter_id`) ya ha votado en este período electoral para evitar votos duplicados.

6.  **Procesamiento y Almacenamiento (Backend)**:
    *   El backend extrae los datos del cuerpo JSON de la petición.
    *   Decodifica la imagen Base64 y la guarda como un archivo `.jpg` en el servidor, en la carpeta `src/static/uploads/vote_photos/`. Se genera un nombre de archivo único para evitar colisiones.
    *   Crea una nueva instancia del modelo `Vote` con todos los datos: `voter_id`, `election_period_id`, `candidate_list_id`, `latitude`, `longitude` y la ruta a la foto guardada.
    *   Utiliza `db.session.add()` y `db.session.commit()` para guardar el nuevo registro de voto en la base de datos.

7.  **Respuesta (Backend -> Frontend)**:
    *   Si todo tiene éxito, el backend devuelve una respuesta JSON con `{'success': True}` y un código de estado `200 OK`.
    *   Si falla, devuelve `{'success': False}` con un mensaje de error y un código de estado apropiado (400, 500, etc.).
    *   El frontend recibe la respuesta. Si fue exitosa, redirige al usuario a la página principal. Si no, muestra una alerta de error.

---

## Proceso de Depuración del Error "404 Not Found"

Durante el desarrollo, la petición `POST` a `cast_vote` fallaba consistentemente con un error 404, a pesar de que la URL y el método parecían correctos. El único indicio en el log era una advertencia de SQLAlchemy: `SAWarning: fully NULL primary key identity cannot load any object`.

1.  **Hipótesis Inicial: URL Incorrecta**:
    *   **Problema**: Se pensó que el prefijo del "blueprint" (`/election/` vs `/voting/`) o un problema de caché del navegador estaban causando que el frontend apuntara a una URL incorrecta.
    *   **Acciones**: Se cambió el prefijo del blueprint y se "hardcodeó" la URL en el HTML del frontend.
    *   **Resultado**: El error persistió, pero el log del servidor confirmó que la petición `POST` ahora llegaba a la URL correcta (`/election/1/cast_vote`), descartando problemas de enrutamiento a nivel de URL.

2.  **Hipótesis 2: `voter_id` Nulo en el Usuario**:
    *   **Problema**: La advertencia `SAWarning` sugería que una consulta se estaba ejecutando con una clave primaria NULA. Se teorizó que `current_user.voter_id` era `None`.
    *   **Acciones**: Se añadió un mensaje de depuración (`flash()`) en la función `show_lists` para mostrar el `voter_id` del usuario en sesión directamente en la página.
    *   **Resultado**: El mensaje mostró un `voter_id` válido (ej: `22`), **refutando la hipótesis**. El problema no era que el usuario no tuviera un `voter_id`.

3.  **Hipótesis 3: Pérdida de Sesión en Peticiones POST**:
    *   **Problema**: Se planteó la posibilidad de que, aunque el usuario estuviera logueado para peticiones GET, el contexto de la sesión (`current_user`) se estuviera perdiendo o cargando incorrectamente solo durante las peticiones POST.
    *   **Acciones**: Se movió el mensaje de depuración a la función `cast_vote` y se cambió a un `print()` para que se mostrara en el log del terminal en el momento exacto de la petición POST.
    *   **Resultado**: **El voto se registró correctamente.** El `print()` de depuración apareció en el log, seguido de un `POST ... 200 OK`.

4.  **Conclusión Final y Solución ("Heisenbug")**:
    *   El error era un "Heisenbug": un fallo que desaparecía al ser observado.
    *   Se concluyó que, por defecto, SQLAlchemy/Flask-Login no estaba cargando la propiedad `voter_id` a tiempo para ser usada dentro del bloque `try...except` de la función `cast_vote`. El acceso a `current_user.voter_id` fallaba silenciosamente, causando el `SAWarning` y la caída de la petición.
    *   El simple acto de añadir `print(f"...{current_user.voter_id}")` forzó a Python a acceder y cargar la propiedad de manera explícita *antes* de que la sesión de la base de datos la necesitara.
    *   **Solución Definitiva**: Se eliminó el `print()` y se reemplazó por una línea al inicio de la función que accede y almacena `current_user.voter_id` en una variable. Esto asegura que el dato se cargue de forma proactiva y segura, solucionando el problema de raíz de una manera limpia y robusta, y se añadió una comprobación para asegurar que el `voter_id` existe.
