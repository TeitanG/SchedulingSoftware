Decisiones de diseño

    Decisiones vigentes del proyecto y su motivo. Cuando una decisión cambia, se reescribe en su forma actual y se borra lo que deja de aplicar; el historial de cambios queda en Git. Última actualización: 2026-12-14.

Base de datos

    PostgreSQL en lugar de MongoDB. El dominio es relacional (usuarios, negocios, servicios, horarios, citas). Postgres impone claves foráneas, tipos, UNIQUE y CHECK; muchos bugs del backend de Mongo eran fallos silenciosos que Postgres convierte en errores visibles.
    SQLModel + Alembic. Modelos tipo Pydantic (familiares con FastAPI) y migraciones versionadas en Git desde el primer día.
    IDs UUIDv4 (uuid.uuid4). No se pueden adivinar ni revelan volumen. Se descartaron IDs secuenciales/legibles como clave primaria. Se puede pasar a UUIDv7 más adelante sin migrar (la columna sigue siendo UUID).
    Códigos legibles aparte: las citas tienen booking_code (tipo K7M-29Q) solo para mostrar; el id interno sigue siendo UUID.
    Nombres: tablas en plural y minúsculas (business_members); clases en singular y PascalCase; columnas y restricciones en snake_case minúsculas, con el nombre de la tabla como prefijo (services_price_positive).
    Las reglas viven en dos sitios: en Postgres (CHECK, UNIQUE, NOT NULL) como red de seguridad, y en Pydantic para responder 422 con mensaje claro. Deben decir lo mismo.
    Unicidad sin distinguir mayúsculas con índices sobre lower(...): email de negocio, email de usuario, nombre de servicio por negocio (business_id + lower(name)).
    El nombre del negocio no es único (índice businesses_name_unique eliminado en la migración e125a09dbcbd, 2026-12-01). Motivo: con la creación pública de negocios, el primero que registra un nombre se lo quedaría y un impostor podría bloquear al negocio real; además hay negocios legítimos con el mismo nombre (independientes sin registro mercantil, otras ciudades u otros países). Lo que identifica a un negocio es su link, no su nombre.
    Enums de Postgres con nombre = valor, en minúsculas (Postgres guarda el nombre del miembro del enum). Añadir valores requiere migración.
    active en lugar de borrar (soft delete) para usuarios, negocios, miembros, servicios, horarios y clientes: tienen historia (citas) que no se puede perder. ondelete="RESTRICT" en esas claves foráneas.
    Borrado real en provider_services: la fila solo representa la relación y nada apunta a ella; las citas referencian al miembro y al servicio directamente.
    created_at / updated_at con TIMESTAMPTZ y utc_now(); updated_at con onupdate de SQLAlchemy (no cubre cambios hechos con SQL a mano).
    Índices pensados para consultas frecuentes: appointments(provider_id, starts_at) y appointments_status_history(appointment_id, changed_at). Postgres no indexa claves foráneas automáticamente.
    Bloqueo FOR UPDATE del proveedor al crear citas para evitar overbooking.
    Las migraciones se versionan en Git y nunca se editan una vez compartidas.
    El autogenerado de Alembic no detecta cambios dentro de un CHECK ni CHECK nuevos en tablas existentes: esas migraciones se escriben a mano (ej. 8353b73d7dd1, precio > 0; 49182dd8db94, businesses_slug_format con op.create_check_constraint). El texto del CHECK va fijo en la migración, sin importar constantes del código: una migración debe hacer siempre lo mismo aunque la constante cambie después.
    Añadir una columna obligatoria a una tabla con datos se hace en tres pasos dentro de la migración: columna opcional, rellenar las filas existentes, columna obligatoria (ej. c645a529e598, password_hash).
    Un downgrade que no se puede hacer sin perder o inventar datos no borra nada: comprueba primero y se detiene con un mensaje claro (ej. 0b9d904842cc, 188a2956d872, c645a529e598, 2f16dcb24a57). Si hay varias causas, se juntan en una lista y se lanza un solo error con todas: con varios raise seguidos solo se vería la primera.

Modelo de dominio

    users = la persona; business_members = su papel en un negocio (is_owner, is_admin, is_provider). Una persona puede estar en varios negocios con roles distintos.
    Un miembro debe tener al menos un rol (CHECK (is_admin OR is_provider)) y no puede repetirse en el mismo negocio (UNIQUE (user_id, business_id)).
    Un servicio lo pueden ofrecer varios proveedores → tabla provider_services con clave primaria compuesta (member_id, service_id).
    Capacidad en el servicio, no en el horario.
    Moneda en el negocio (COP / USD), no en el servicio: un negocio cobra en una sola moneda. No se puede cambiar con PATCH (cambiaría el significado de todos los precios).
    Precio en INTEGER (nunca float), en la unidad más pequeña que se usa en la práctica: COP en pesos enteros (20000 = 20.000 pesos, sin centavos) y USD en centavos (2000 = 20 dólares). Aclarado el 2026-12-14: el frontend divide entre 100 solo en USD. No hay servicios gratuitos: price_amount > 0 en Pydantic (gt=0) y en Postgres (CHECK services_price_positive).
    Zona horaria por negocio (nombre IANA, por defecto America/Bogota), lista para negocios en EE. UU. (varias zonas y horario de verano). Con las locaciones pasará a la sede.
    Disponibilidad = hora de reloj local (TIME, una fila por bloque y día). Cita = instante (TIMESTAMPTZ, UTC). Para validar, convertir la cita a la zona del negocio.
    Duración del servicio en minutos (duration).
    Teléfonos en formato internacional E.164 (+573001234567); se exige el prefijo de país, sin columna de región.
    Dirección / descripción vacías se guardan como NULL (empty_to_none); los nombres se limpian con strip() (clean_name).
    Las citas y los bloques no pueden cruzar la medianoche. Si un cliente necesita turnos nocturnos, ver la opción de bloques con end_time < start_time.

    Clientes
        Tabla propia customers, por negocio. appointments.client_id apunta a customers.id.
        Un cliente puede existir sin cuenta: user_id es opcional; si lo tiene, no se repite en el mismo negocio (UNIQUE parcial business_id + user_id).
        customers.user_id nunca viene del cuerpo de la petición (no está en CustomerCreate ni en CustomerUpdate): lo asigna el servidor a partir del usuario autenticado. Motivo: si se aceptara en el JSON, cualquiera podría vincular un cliente a la cuenta de otra persona.
        Al menos un medio de contacto: CHECK (email IS NOT NULL OR phone_number IS NOT NULL). Email único por negocio sin distinguir mayúsculas (lower(email)) y teléfono único por negocio; ambos con índice parcial (solo cuando no son NULL).
        Consentimiento de datos personales obligatorio al crear un cliente (consent = true), guardando consent_at y consent_version. consent_version lo pone el servidor (constante CONSENT_VERSION en App/service/customer.py): los clientes nuevos guardan la versión vigente y los antiguos conservan la que aceptaron.
        email_verified_at / phone_verified_at preparados para verificar el contacto más adelante.

    Citas
        ends_at lo calcula el servidor: starts_at + services.duration. El cliente solo envía starts_at.
        Capacidad: una cita nueva cabe si las citas pending/confirmed del mismo proveedor que se solapan son menos que services.capacity (overlapping >= capacity → 409).
        booking_code: 6 caracteres en formato XXX-XXX con alfabeto sin caracteres confusos (sin I, L, O, 0, 1), generado con secrets. Si choca con appointments_booking_code_unique se responde 409 pidiendo reintentar (31^6 ≈ 887 millones de combinaciones).
        Historial de estados en tabla aparte (appointments_status_history), solo de inserción (sin updated_at). changed_by es opcional: NULL = cambio sin usuario autenticado (reserva pública o sistema). Con usuario, sale siempre del token, nunca de un id del cuerpo ni del id de un cliente (apunta a users, no a customers).
        completed y canceled son estados finales: una cita cancelada no se reactiva (no existe canceled → pending). Para recuperarla se crea una cita nueva. Motivo: mientras estuvo cancelada, otra cita pudo ocupar el hueco; reactivarla obligaría a repetir en update_status todas las comprobaciones de create (bloqueo FOR UPDATE, capacidad, disponibilidad, proveedor y servicio activos). Además, si el cliente la canceló, el negocio no debe volver a ponérsela sin que la pida. Si hace falta, más adelante: acción "volver a reservar" que cree una cita nueva con los datos de la cancelada (opcionalmente con rebooked_from_id).

Negocios

    Creación pública: cualquier usuario con el email verificado puede crear un negocio y queda como su propietario. Motivo: que el negocio empiece a usar el software sin reuniones ni chats; cada paso manual antes de empezar es un cliente que se pierde. No hay versión provisional "solo la plataforma": POST /businesses se construye ya en su forma final (el creador queda como propietario, en la misma transacción) y la comprobación del email verificado se añade cuando exista la verificación. Motivo: no escribir código que se va a tirar. La app no se publica con usuarios reales hasta tener la verificación.
    Varios negocios por propietario (decidido 2026-12-03; sustituye a "un solo negocio por propietario"): una persona puede tener negocios distintos (una peluquería y un restaurante) con la misma cuenta. Motivo: el límite no frenaba el abuso (otro email es gratis), obligaba al usuario honesto a tener varias cuentas (peor seguridad, cuentas que parecen inactivas) e iba contra el modelo de cobro (más negocios = mejor cliente). Cómo:
        Primer negocio: autoservicio (POST /businesses), con email verificado. Es el único con prueba gratuita automática.
        Negocios adicionales: solo los crea la plataforma, a petición del cliente y con su identidad 100 % verificada antes de crearlo (SOP de verificación de identidad, pendiente; ver "Roles"). Un usuario que ya es propietario e intenta crear otro por su cuenta → 409 "Contact customer support to create an additional business" (mensaje en inglés como todos; el frontend lo traduce). Se avisa por email a la cuenta y queda en la auditoría. Motivo: corta el spam de negocios, impide que quien robe una sesión cree negocios y el segundo negocio llega de un cliente ya conocido (con datos de cobro cuando existan los pagos). Más adelante se podrá automatizar (p. ej. permitirlo solo con un negocio pagando y medio de pago registrado).
        La regla vive en el servicio, no en Postgres: el índice business_members_one_business_per_owner se quitará con una migración (pendiente), porque la plataforma sí puede crear segundos negocios.
        La ruta de la plataforma recibe el user_id del propietario en el cuerpo: excepción consciente a "el actor sale del token" (el actor, la plataforma, sí sale del token; el propietario es el dato de la operación).
    Un usuario también puede ser miembro (por ejemplo, proveedor) de otros negocios: un estilista puede trabajar en dos peluquerías con la misma cuenta.
    Propietario: business_members.is_owner. Reglas en Postgres, no solo en el código:
        Un solo propietario por negocio: índice único parcial UNIQUE (business_id) WHERE is_owner.
        (Por quitar) Un usuario es propietario de un solo negocio: índice único parcial UNIQUE (user_id) WHERE is_owner. Sigue en la base de datos hasta la migración que lo elimina (ver "Varios negocios por propietario").
        El propietario siempre es admin: CHECK (NOT is_owner OR is_admin).
        En el servicio, además, quitarle is_admin al propietario o desactivarlo → 409 con mensaje claro ("An owner must be an admin", "The owner cannot be deactivated"), en vez del 500 que daría el CHECK.
        is_owner sale en BusinessMembersPublic (los admins necesitan saber quién es el dueño), pero no está en Create ni en Update: ningún endpoint lo concede.
    Un negocio con un solo profesional es un negocio con un único miembro que es propietario, admin y proveedor.
    Locaciones: un negocio puede tener muchas sedes (ejemplo: Crepes & Waffles, un solo negocio con muchas locaciones). Pendiente de diseñar.
    Prueba gratuita de 15 días solo para el primer negocio de cada cuenta (decidido 2026-12-03), sin pedir tarjeta: pedirla desde el primer día reduce los registros. Los negocios adicionales no tienen prueba salvo que soporte la conceda. Motivo: con una prueba por negocio, bastaría crear negocios nuevos para no pagar nunca. Recordatorios durante los últimos 5 días. Si no paga al terminar la prueba, el negocio pasa a active = false.
    Pagos: fuera de alcance por ahora; el modelo de cobro se diseñará aparte.
    Suplantación: no se verifica a cada negocio (es imposible). Se reduce el daño con términos de uso que la prohíben, un proceso de denuncia (la plataforma desactiva o renombra el negocio falso) y la verificación para aparecer en la página pública (V2).
    Reservas (V1): un cliente llega a reservar mediante el link que cada negocio comparte. No hay listado de negocios.
    Página pública (V2): un negocio puede aparecer como público para cualquier usuario registrado, que puede reservar con él (se crea su Customer con user_id del token). Da visibilidad a los negocios dentro de la plataforma; posible función de pago adicional. Solo pueden ser públicos los negocios verificados con documentos (certificado de existencia y representación legal de la Cámara de Comercio o RUT); en una disputa por un nombre tiene prioridad el verificado. Motivo: en la V1 el riesgo de suplantación es bajo porque los clientes llegan por el link que publica el propio negocio; en la página pública los clientes buscan, y ahí un impostor sí haría daño.

    Rutas de reserva (decidido 2026-12-01; lectura pública, huecos y POST con cuenta hechos, falta la reserva sin cuenta, ver TODO):
        Link por slug: /book/{slug} (columna nueva businesses.slug, única). El negocio lo elige al crearse (el frontend sugiere uno a partir del nombre); ocupado → 409. Solo el propietario lo puede cambiar. Motivo: el link es lo que el negocio comparte y debe poder escribirse a mano; el nombre puede repetirse, el slug no. Formato: minúsculas ASCII, números (también al principio: 24-7-spa) y guiones simples entre palabras (^[a-z0-9]+(-[a-z0-9]+)*$), de 3 a 50 caracteres; lo que envía el cliente se normaliza con strip() y lower() antes de validar (Barberia-Central → barberia-central). Solo ASCII para evitar letras de otros alfabetos que parecen iguales (suplantación). Índice único sobre slug a secas (businesses_slug_unique) y CHECK del formato (businesses_slug_format): como el CHECK garantiza minúsculas, no hace falta lower(slug), y las búsquedas WHERE slug = ... usan el índice. Al cambiarlo, los links ya compartidos dejan de funcionar: no se redirige; se avisa al propietario antes de confirmar el cambio.
        Mirar es público y reservar exige identidad verificada. Público, sin token: datos del negocio, servicios activos, profesionales de un servicio (solo nombre) y huecos libres. Negocio inexistente o inactivo → mismo 404.
        Dos formas de reservar (opción C): con cuenta (el Customer sale del user_id del token) o sin cuenta. Sin cuenta se piden nombre, apellido, email y el consentimiento, y el email se verifica siempre con un código. La verificación va al principio: al abrir el link, un aviso pide verificarse antes de poder agendar. Así no se guarda ningún hueco mientras se verifica (si dos clientes eligen el mismo hueco, el segundo recibe 409 al crear). V1 solo email; celular (SMS/WhatsApp, con coste por mensaje) más adelante. Nombre y apellido en columnas separadas en customers (migración): last_name opcional en la base de datos y obligatorio en la reserva pública.
        Datos de clientes (protección de datos, Ley 1581 de 2012): se guardan (son del negocio, que es el responsable; la plataforma es el encargado) y se reutilizan por email verificado. Solo se borran si el cliente lo pide: entonces se anonimiza su Customer, como con los usuarios (appointments.client_id usa RESTRICT y las citas son del negocio). No se borra automáticamente al completar o cancelar. Pendiente de confirmar con asesoría legal (plazos de conservación en negocios médicos). Depende de las notificaciones y de la verificación (paso 4 del orden acordado).
        Profesional: por defecto se propone el más cercano disponible (closest available) y el cliente confirma ese profesional o elige otro. El POST de la cita lleva siempre el provider_id confirmado: el servidor no asigna a escondidas al crear, solo propone al calcular los huecos. Si ese profesional ya no está libre → 409. Desempate entre profesionales libres a la misma hora: el que tiene menos citas ese día.
        POST de la cita con cuenta (decidido 2026-12-11):
            El cuerpo solo lleva lo que el servidor no puede averiguar: provider_id, service_id, starts_at, notes y consent. Usuario, negocio, cliente, ends_at, booking_code y status los pone el servidor.
            Si el negocio ya tiene un cliente con el email del usuario pero sin vincular a su cuenta → 409. No se vincula solo: el email de la cuenta aún no está verificado, y cualquiera podría registrarse con el de otra persona y quedarse con su ficha.
            starts_at debe coincidir con un hueco ofrecido; si no, se rechaza. Motivo: si no, services.slot_interval no serviría de nada (se podría reservar a las 9:07).
            Consentimiento: se exige al crear el Customer, cuando cambia el texto (consent_version guardada distinta de CONSENT_VERSION) y cada 18 meses (según consent_at; decidido 2026-12-11, plazo por confirmar con asesoría legal). Al renovar se sobrescriben los dos campos: solo queda constancia del último consentimiento. Si está vigente, no hace falta enviarlo (consent es false por defecto). Motivo: confirmar que el cliente sigue de acuerdo.
            starts_at solo admite años entre 2010 y 2100 (validate_year_range en common.py; también en las citas de gestión) → 422. Motivo: con fechas extremas (año 1 o 9999), pasar a la zona del negocio o sumar la duración se sale del rango de Python (OverflowError → 500). Es solo un margen: las reglas reales (pasado, ventana de reserva) siguen en el servicio.
            Falta el consentimiento → 409 (no 422): la petición está bien formada; que haga falta depende de lo guardado. Cliente desactivado → 409.
            El Customer se crea con el nombre y el email de la cuenta (users), nunca con datos del cuerpo. Sin teléfono: users no lo tiene y basta con el email.
            La respuesta lleva booking_code, starts_at, ends_at, provider_name, service_name, status y notes. Sin ids internos.
        Las respuestas de reserva usan schemas propios (no los de gestión) para no filtrar datos internos (email del profesional, active, etc.). Qué sale (decidido 2026-12-03; regla: solo lo que el cliente necesita para reservar):
            Negocio: name, business_type, address, phone_number, timezone, currency, slug y booking_window_days (añadido 2026-12-06: el calendario del frontend necesita saber hasta qué día dejar elegir; si no, el cliente elige una fecha y recibe un 422 sin entender por qué). No salen id, email, active ni created_at. El email del negocio no es público (blanco de spam; el teléfono basta como contacto; añadirlo después es más fácil que quitarlo).
            Servicio: id, name, description, price_amount y duration. No salen capacity (dato interno: el cliente solo necesita saber si hay huecos, y eso lo dicen los slots), active, business_id ni las fechas.
            Profesional: id del miembro (lo necesita el POST de la cita) y name del usuario. No salen email ni roles. Solo se muestran miembros con is_provider, activos, con el usuario activo y vinculados al servicio.
        El slug de la URL se normaliza con lower() antes de buscar: /book/Barberia-Central encuentra barberia-central. No hay ambigüedad porque los slugs se guardan siempre en minúsculas (CHECK businesses_slug_format).
        Estructura: router App/routers/booking.py (prefix /book, sin autenticación), servicio propio BookingService y schemas en App/db/models/booking.py.

        Huecos libres (decidido 2026-12-03): GET /book/{slug}/slots?service_id=…&date=…[&provider_id=…].
            date es una fecha local del negocio (su zona horaria decide el día de la semana y los bloques de disponibilidad).
            Un hueco se ofrece si cabe entero en un bloque de disponibilidad del profesional, no ha pasado la anticipación mínima y las citas pending/confirmed que se solapan son menos que services.capacity: la misma regla que al crear la cita (si no coinciden, el cliente vería huecos que luego dan 409).
            Configurable por cada negocio según lo que vende (motivo: un corte de pelo y una tintura de 2–4 h, o el envío de una carga Medellín–Bogotá, no se agendan igual):
                Límites (cambiados el 2026-12-06; sustituyen a "múltiplo de 5, 5–240" y "1–30"): se deja libertad al negocio en lugar de imponer valores "redondos"; cada uno elige si sus huecos empiezan cada 1, 7 o 50 minutos.
                services.slot_interval: cada cuántos minutos empieza un hueco. Por defecto 15; > 0, sin máximo ni múltiplo obligatorio. No puede ser 0: es el paso con el que avanza el generador de huecos, y con 0 el bucle no avanza nunca (petición colgada).
                services.min_notice: anticipación mínima en minutos (5 min para un corte, 360 para preparar una carga). Por defecto 15; ≥ 0 (0 = se puede reservar para ya mismo).
                businesses.booking_window_days: hasta cuántos días adelante se puede reservar. Por defecto 30; entre 0 y 365 (0 = solo hoy). Por negocio y no por servicio: hasta dónde abre su agenda es una decisión de todo el negocio. Fecha pasada o fuera de la ventana → 422.
                Los límites van en Pydantic (Base y Update) y en CHECK, con los mismos valores. Las columnas llevan server_default, así que la migración rellena las filas existentes en un solo paso. Las constantes (SLOT_DEFAULT, MIN_NOTICE_DEFAULT, BOOKING_WINDOW_DAYS_DEFAULT / _MAX) viven en common.py; la migración lleva los valores fijos.
            Profesional propuesto por hueco: entre los libres a esa hora, el que tiene menos citas ese día; si empatan, el de menor id (resultado estable). Con provider_id solo se calculan los de ese profesional. Para el desempate solo cuentan las citas pending/confirmed (decidido 2026-12-09): es la misma lista que ya se trae para la capacidad (sin otra consulta) y una cita completada o cancelada ya no ocupa al profesional.
            Horas en la respuesta con la zona del negocio (ISO 8601 con offset, ej. 2026-12-05T09:00:00-05:00): es un instante exacto, y el frontend lo convierte a la zona del navegador del cliente. Recomendación para el frontend: mostrar la hora del negocio y, si el navegador está en otra zona, también la del cliente ("9:00 hora de Bogotá (15:00 tu hora)"), para que nadie llegue a la hora equivocada.
            Implementación: pocas consultas (disponibilidades y citas de los profesionales de ese día) y el cálculo en una función pura sin base de datos ni HTTP (App/service/slots.py), la primera con tests de pytest (tests/test_slots.py). Sin paginación: el día ya es la "página".
                Cinco consultas en total (negocio, servicio, profesionales, disponibilidades, citas), sin importar cuántos profesionales o huecos haya: los repositorios traen los datos de todos los profesionales de una vez (in_) y la función cuenta en memoria. Se añaden métodos nuevos en vez de cambiar los existentes: list_active_providers está paginado (con limit, un negocio grande perdería profesionales en silencio) y list_active_by_member_and_day / count_overlapping son de un solo profesional o un solo hueco (una consulta por cada uno). Los existentes los siguen usando la ruta pública de profesionales y la creación de citas.
                La función pura usa sus propios tipos (dataclasses), no los modelos de SQLModel ni BookingSlotPublic: no necesita nombres (solo ids) y el schema es el contrato con el frontend, que cambia por otros motivos. El servicio añade provider_name al construir la respuesta. El instante actual (now) entra como parámetro para que el resultado no dependa de cuándo se ejecuta.
                AwareDatetime (Pydantic) donde un datetime entra de fuera (JSON del cliente) o se construye a mano (los huecos), para que un naive falle al validar en vez de llegar al cliente sin zona. En los datetimes que vienen de TIMESTAMPTZ o de utc_now() basta datetime (siempre vuelven aware); en las tablas no sirve (no validan al construirse).
            La duración del servicio sigue siendo fija: para servicios de duración variable (tintura de 2–4 h), el negocio pone la máxima o crea variantes.

Autenticación y autorización

    Prioridad: seguridad. Ante la duda, la opción que revela menos información y concede menos permisos.

    Contraseñas
        Se guarda solo el hash (Argon2, pwdlib), en users.password_hash. Nunca la contraseña, nunca en texto plano. password_hash no aparece en ningún modelo Public ni en ninguna respuesta.
        Hash lento a propósito (Argon2/bcrypt, no SHA-256): hace inviable probar contraseñas en masa si se roba la base de datos.
        Contraseña de 8 a 128 caracteres. Cambiar la contraseña será un endpoint aparte que pida la actual (no va en UserUpdate).
        Los usuarios creados antes de las contraseñas tienen password_hash = '!', que nunca coincide: deben restablecer su contraseña.

    Tokens y sesión
        Access token: JWT firmado con SECRET_KEY (en .env, nunca en el código ni en Git), algoritmo HS256. Dura 10 minutos. Contenido mínimo: sub = user_id y exp. El contenido de un JWT se puede leer (no está cifrado): nunca se mete nada sensible.
        Al leer un token se exigen la firma, exp y sub, y solo se acepta HS256 (protege contra tokens con alg: none).
        En cada petición se carga el usuario de la base de datos: desactivar una cuenta tiene efecto inmediato aunque su token siga vigente.
        Refresh token: sirve solo para pedir un access token nuevo sin volver a escribir la contraseña. Dura 10 minutos y cada uso entrega uno nuevo de otros 10 (sesión deslizante): la sesión sigue viva mientras el usuario esté activo y termina tras unos 10–20 minutos de inactividad, al cerrar sesión o a las 8 horas como máximo absoluto. Se guarda en la base de datos solo como hash, es de un solo uso y se puede revocar (cerrar sesión, desactivar cuenta).
        Almacenamiento en el frontend: refresh token en una cookie httpOnly (con Secure y SameSite), que el JavaScript de la página no puede leer; access token solo en memoria. Nunca en localStorage ni en caché: cualquier script inyectado (XSS) podría robarlos.

    Login
        Email inexistente y contraseña incorrecta devuelven el mismo 401 con el mismo mensaje ("Incorrect email or password"): no se revela quién tiene cuenta. Excepción consciente a la regla 404 de la API.
        El email se busca sin distinguir mayúsculas (lower(email)).
        Credenciales correctas pero usuario inactivo: 403 "Account is inactive" (ya demostró ser el dueño) y se le indica el proceso de reactivación.
        Límite de intentos: a partir de 4 fallos, bloqueo temporal y creciente (no cambio de contraseña obligatorio), contando por IP. Motivo: forzar un cambio de contraseña permitiría a cualquiera bloquear a otra persona solo con conocer su email. Pendiente de confirmar: contar por la pareja IP + cuenta, para que un atacante no pueda bloquear al usuario real, que entra desde otra IP.

    Registro y prevención de spam
        Registro libre: cualquiera puede crear una cuenta (POST /users público). Una cuenta nueva no tiene ningún permiso sobre ningún negocio.
        Contra las cuentas falsas y el spam: para crear un negocio hace falta el email verificado; por autoservicio solo se crea el primero (los adicionales los crea la plataforma tras verificar la identidad) y la prueba gratuita es una por cuenta. Los negocios que no pagan tras la prueba quedan inactivos.
        Medidas adicionales propuestas (pendientes de decidir el detalle): límite de registros y de creación de negocios por IP; CAPTCHA invisible en el registro y en la creación de negocios; rechazo de emails desechables; limpieza de cuentas que nunca verifican su email; proceso de denuncia de negocios falsos.

    Roles
        Propietario: quien crea el negocio. Todo lo del admin, más crear, ascender (is_admin) y desactivar admins. Siempre es admin.
        Admin: gestiona el negocio (proveedores, servicios, clientes, citas). No puede tocar a otros admins ni al propietario, ni editarse a sí mismo (403): un admin es un admin más; lo que necesite cambiar de sí mismo lo cambia el propietario. Motivo: ante la duda, menos permisos.
        Proveedor: su propia disponibilidad y sus propias citas.
        Administrador de la plataforma (users.is_platform_admin): desactivar y reactivar negocios, cambiar el propietario de un negocio, crear negocios adicionales para un propietario verificado y dar soporte con autorización del cliente.
        Trabajadores de la plataforma (por pensar, sin decidir): hoy is_platform_admin es un booleano que lo permite todo, y vale mientras el único administrador sea el fundador. Cuando haya trabajadores (soporte), no deben tener el mismo acceso: harán falta roles o permisos de plataforma con límites (mínimo privilegio) y, probablemente, dependencias propias. Las rutas nuevas de la plataforma deben diseñarse sabiendo que esto llegará.
        SOP de verificación de identidad (pendiente de escribir; se automatizará más adelante): cómo comprueba la plataforma, fuera del sistema, que quien pide algo es el dueño real de la cuenta. Lo necesitan el cambio de propietario y la creación de negocios adicionales (verificación completa antes de crear). Un solo SOP para todos los casos.
        Cambiar el propietario es solo del administrador de la plataforma, siguiendo un SOP pendiente de escribir. Motivo: el propietario es la llave del negocio; si le roban la cuenta, el ladrón no puede quedarse el negocio transfiriéndolo a otra cuenta, y si el dueño real pierde el acceso, la plataforma lo recupera verificando su identidad fuera del sistema. Se hará en una ruta propia, PATCH /businesses/{business_id}/owner (solo plataforma), cuando el SOP esté escrito; hasta entonces no hay cambios de propietario. No va dentro de "desactivar usuario": cada ruta tiene una sola regla, el traspaso también hace falta sin desactivar a nadie (venta del negocio) y tiene sus propias comprobaciones (nuevo dueño activo, que no sea dueño de otro negocio, viejo y nuevo cambiados en una sola transacción por los índices únicos parciales).
        Acceso de soporte: el administrador de la plataforma no entra a los datos de un negocio por defecto. Solo con un código único que genera el propio cliente; el acceso caduca, se puede revocar y queda en la auditoría. Motivo: privacidad de los clientes y que la cuenta de la plataforma no sea una llave a todos los datos.
        is_platform_admin no está en UserCreate, UserUpdate ni UserPublic: ningún endpoint lo puede conceder. Para concederlo se usará un código generado en el servidor, de un solo uso y con caducidad corta, guardado solo como hash e invalidado al usarse. Nunca un secreto fijo en el código, en un script del repositorio ni en el .env: si se filtrara, cualquiera podría hacerse administrador de toda la plataforma. Diseño exacto pendiente: quién genera el código y cómo llega a quien lo usa.

    Permisos por endpoint
        Usuarios: registrarse → público. Listar todos → plataforma. Ver uno → el propio usuario o la plataforma. Editar nombre y email → solo el propio usuario. Cambiar active → plataforma (PATCH /users/{user_id}/active), con tres reglas al desactivar (409):
            Nadie se desactiva a sí mismo: a un administrador de la plataforma lo desactiva otro. Es el control de dos personas.
            No se puede desactivar al último administrador de la plataforma activo. No necesita consulta propia: quien llama a la ruta es un administrador activo y no puede desactivarse a sí mismo, así que siempre queda al menos uno (salvo dos desactivaciones mutuas simultáneas, caso que se acepta y se arregla a mano).
            No se puede desactivar al propietario de un negocio activo: antes hay que traspasar el negocio (cuando exista la ruta del propietario) o desactivar el negocio.
            Motivo: nombrar al reemplazo en la misma petición convertiría ese endpoint en uno que concede is_platform_admin (prohibido: con una sesión robada, un atacante se nombraría administrador y desactivaría al real). Los nuevos administradores se nombran con el código de un solo uso. La confirmación "¿seguro?" va en el frontend; el backend garantiza las reglas aunque alguien se salte el frontend.
        Negocios: crear el primero → usuario con email verificado (hasta que exista la verificación, cualquier usuario autenticado); si ya es propietario de otro → 409 "Contact customer support to create an additional business". Crear negocios adicionales → plataforma (ruta propia, pendiente), con la identidad verificada según el SOP. Listar todos → plataforma. Ver uno → miembros. Editar datos → propietario y admins (PATCH /businesses/{business_id}). Cambiar active → plataforma, en una ruta propia (PATCH /businesses/{business_id}/active); active no está en BusinessCreate ni en BusinessUpdate. Motivo: cada ruta tiene una sola regla de permiso, decidida por una dependencia; el administrador de la plataforma no es miembro del negocio (get_admin le daría 404) y no entra en los datos del negocio por defecto.
        Miembros: añadir, activar o desactivar proveedores → propietario y admins. Añadir, ascender (is_admin) o desactivar admins → propietario. Cambiar el propietario → plataforma. Listar y ver → propietario y admins. Regla en el servicio (el actor viene de AdminDep): un PATCH de alguien que no es propietario → 403 si el miembro destino es admin (incluido él mismo y el propietario) o si los cambios incluyen is_admin, sea cual sea su valor.
        Servicios y proveedores de un servicio: crear, editar y asignar → propietario y admins. Ver → miembros.
        Rutas de gestión y rutas de reserva separadas: las rutas actuales (/businesses/{business_id}/...) son el panel del negocio y exigen ser miembro; un token válido no basta, porque el registro es libre y cualquiera consigue uno en segundos. Lo que el cliente necesita para reservar (servicios activos con nombre, duración y precio) irá en rutas de reserva aparte, a las que se llega por el link del negocio, con sus propias reglas. Motivo: el panel y la vista del cliente muestran datos distintos (filtros como active, servicios inactivos) y mezclarlos en un mismo endpoint lo llena de condiciones según quién pregunta.
        Disponibilidad: propietario y admins gestionan la de cualquier proveedor; un proveedor gestiona solo la suya. Ver → miembros.
        Clientes: crear, ver y editar → miembros.
        Citas: crear → propietario y admins para cualquier proveedor; un proveedor solo para sí mismo (otro provider_id → 403). Listar → propietario y admins todas; un proveedor solo las suyas. Estado, notas e historial → propietario y admins; un proveedor solo los de sus citas.
            Un proveedor que lista citas recibe sus citas filtradas, no un 403: ver su agenda es su trabajo normal.
            Un proveedor que intenta cambiar el estado o las notas de la cita de otro proveedor del mismo negocio recibe 403, no 404: ya sabe que el negocio existe y que hay otros proveedores, así que un 404 no oculta nada.
            Ver una cita (GET /appointments/{id}) sigue la misma regla: un proveedor solo ve las suyas; la de otro proveedor → 403. Motivo: coherencia con la lista, donde solo ve las suyas (si no, el detalle mostraría lo que la lista oculta: cliente, hora y notas).

    Códigos de error
        401: sin token, token inválido o caducado, o el usuario del token no existe o está inactivo. Mismo mensaje en todos los casos ("Could not validate credentials") y cabecera WWW-Authenticate: Bearer.
        404: el usuario no es miembro del negocio de la URL, el miembro está desactivado o el negocio no existe. Mismo código en todos los casos para no revelar qué negocios existen.
        403: es miembro del negocio, pero su rol no le permite la acción (ya sabe que el negocio existe, no se revela nada).
        Negocio desactivado: nadie trabaja en él. Quien no es miembro recibe 404 (como siempre); un miembro recibe 403 "Business is inactive".

    Cómo se aplica (dependencias, no middleware)
        Autenticación y autorización son dependencias de FastAPI, no middleware. Motivo: el middleware se ejecuta antes de elegir la ruta, así que no conoce business_id ni qué permiso pide cada endpoint (habría que mantener una tabla aparte de rutas y roles, fácil de desincronizar), afecta también a las rutas públicas y Scalar no sabe qué rutas piden token. El middleware queda para lo que vale igual en todas las peticiones (CORS, logs).
        CORS sí es middleware (CORSMiddleware en main.py): vale igual para todas las rutas y debe responder el preflight OPTIONS antes de que exista ruta. Orígenes en CORS_ORIGINS (lista JSON en .env), por defecto [] (si falta la configuración no entra nadie). Nunca "*": con allow_credentials=True (cookie del refresh) el navegador no lo acepta y abriría la API a cualquier web. Solo GET/POST/PATCH/DELETE y las cabeceras Authorization y Content-Type. CORS solo lo aplica el navegador: no sustituye a la autenticación.
        Capa 1, autenticación: CurrentUserDep (get_current_user).
        Capa 2, autorización por negocio: dependencias que usan CurrentUserDep + business_id de la URL + require_member, y comprueban el rol (MemberDep, AdminDep, OwnerDep). Los roles son por negocio (business_members), nunca un rol global en users.
        Se aplican en el router cuando todas sus rutas comparten nivel y en el endpoint cuando una ruta pide más.
        Las reglas que dependen de los datos (un proveedor solo sus citas y su disponibilidad, un admin no toca a otros admins) van en el servicio, que recibe el miembro.

    Actor
        El usuario que hace la acción sale siempre del token, nunca del cuerpo de la petición (changed_by del historial, customers.user_id).

    Reactivación
        Usuarios y clientes: solo mediante verificación por correo electrónico (enlace o código de un solo uso y con caducidad).
        Negocios: solo el administrador de la plataforma.

    Cuentas inactivas (decidido 2026-12-01; se construye después de terminar la protección de los routers)
        Un usuario que lleva 6 meses sin actividad pasa a active = false; si sigue inactivo 6 meses más (12 en total), se anonimiza.
        Motivo: no el almacenamiento (una fila de users pesa menos de 1 KB; un millón de cuentas ≈ 1 GB, coste despreciable), sino la ley de datos personales (Ley 1581 de 2012 y Decreto 1377 de 2013: guardar los datos solo mientras sean necesarios para su finalidad; detalle por confirmar con un abogado) y la seguridad (una cuenta abandonada se puede robar sin que nadie lo note).
        Anonimizar, no borrar: users está referenciada con RESTRICT desde business_members, customers.user_id y appointments_status_history.changed_by, y las citas y el historial son datos del negocio. La fila se queda (el id sigue existiendo) y se borran los datos personales: nombre → "Deleted user", email → deleted-<id>@invalid, password_hash → '!'.
        Excluidos: los usuarios que son miembros activos de un negocio activo. Siguen el ciclo de vida del negocio (prueba gratuita, active = false si no paga), no el suyo propio. Así no se desactiva a un propietario (regla "el propietario no se puede desactivar") ni a un proveedor que trabaja aunque no inicie sesión.
        Fuera de esta regla: los clientes sin cuenta (customers). Son datos que el negocio guarda de sus clientes; su retención se decide aparte.
        Actividad = users.last_login_at (columna nueva), actualizada en el login y, cuando exista, en el refresh token (si no, una sesión que se renueva sin volver a escribir la contraseña parecería inactiva). Ese dato no se puede reconstruir hacia atrás: solo existe desde que se empieza a guardar.
        Avisos por email antes de desactivar (p. ej. a 30 y 7 días) y reactivación por email (ver "Reactivación"). Requiere las notificaciones.
        Cómo se ejecuta: un script aparte (scripts/), no un temporizador dentro de FastAPI (con varios procesos se ejecutaría una vez por proceso), lanzado por un programador externo (cron o el de la nube) cada día, no cada mes (con un proceso mensual "6 meses" serían entre 6 y 7). Debe poder ejecutarse dos veces sin daño. Cada desactivación y anonimización se registra en la auditoría. El mismo mecanismo servirá para la prueba gratuita de 15 días.

    Auditoría
        Obligatoria: se registran los intentos de login (fallidos y correctos), los bloqueos, los accesos de soporte y las acciones del administrador de la plataforma (quién, qué, cuándo y desde qué IP).

    Notificaciones
        Se empieza solo con email. Se diseña para crecer: los servicios envían a través de una interfaz abstracta (como los repositorios, con ABC) y el email es la primera implementación; SMS y WhatsApp se añaden después como implementaciones nuevas sin tocar la lógica que las usa.

API

    Capas: router (HTTP) → servicio (reglas de negocio, decide códigos HTTP) → repositorio (solo base de datos).
    Las reglas de permisos que comparten varios servicios viven en App/service/permissions.py (ej. check_appointment_access, usada por citas e historial), no en errors.py: errors.py solo construye respuestas de error y no decide nada.
    Rutas anidadas para recursos que pertenecen a otro (/businesses/{business_id}/members/...). El servicio siempre comprueba que el recurso pertenece al padre de la URL (404 si no).
    PATCH idempotente: enviar el valor que ya está guardado responde 200 con el recurso, no 409 (ej. PATCH /businesses/{id}/slug con el mismo slug). Motivo: si la respuesta se pierde y el frontend reintenta, el segundo intento no debe dar error cuando el cambio ya se hizo.
    Solo PATCH para actualizar (sin PUT). model_dump(exclude_unset=True): solo se cambian los campos enviados; null explícito solo en campos opcionales (los obligatorios lo rechazan con reject_null).
    Códigos de error (además de los de autenticación):
        404: el recurso (o un id referenciado, como user_id) no existe o no pertenece al padre.
        409: conflicto con el estado actual (duplicado, recurso inactivo, solapamiento, transición de estado no permitida).
        422: dato inválido (validaciones de Pydantic y reglas que combinan campos, como roles o start_time < end_time).
        Listas vacías → 200 con [], nunca 404.
    Formato de error: detail={"Error": "mensaje"} en todos los HTTPException. Mensajes en inglés.
    Paginación en todos los listados (limit 1–100, offset ≥ 0) y siempre con order_by estable (id como último criterio).
    Errores de unicidad se traducen a 409 por el nombre de la restricción (UNIQUE_MESSAGES); cualquier otra violación de integridad se deja pasar (500) para detectar validaciones que faltan.
    Endpoints síncronos (def) porque la sesión de base de datos es síncrona.
    Comprobaciones previas en el servicio (existencia y active de usuario/negocio/miembro) además de las claves foráneas, porque la base de datos no puede comprobar el estado active.
    Repositorios escritos a mano (sin clase base genérica) por legibilidad; revisar con la "regla de tres" si la repetición molesta.

Herramientas y entorno

    PostgreSQL 17 en Docker, puerto local 5433.
    Configuración con pydantic-settings: la app no arranca si faltan DATABASE_URL, SECRET_KEY o ALGORITHM.
    ESLint (no Oxlint, por ahora) y Prettier para el frontend; Ruff y Pyright para el backend.
    Animaciones del frontend con Motion (decidido 2026-12-21): el paquete `motion` (antes Framer Motion; no instalar `framer-motion`), importado desde `motion/react`. Motivo: en React, al quitar un componente se borra del DOM al instante y con CSS no queda nada que animar al salir; Motion lo resuelve con `AnimatePresence` + `exit`. Una sola librería para CrossFade, Shared Elements (`layoutId`), Magnification (`useMotionValue` / `useTransform`) y Blur. El CSS de Tailwind se queda para lo trivial (colores o sombra al pasar el ratón). GSAP solo si algún día hay una landing con mucho scroll; React Spring y solo CSS (`@starting-style`) descartados (las salidas siguen siendo el problema). Reglas:
      - `MotionConfig` con `reducedMotion="user"` desde el principio (respeta "reducir movimiento" del sistema operativo). Comprobar el nombre exacto en la documentación al instalar.
      - Magnification: en un solo sitio, en escritorio y para navegación (p. ej. una barra de accesos del panel), nunca en la elección de huecos ni en formularios (mueve a los vecinos y hace fallar el clic). Solo con `(hover: hover) and (pointer: fine)` (`window.matchMedia`); en el móvil, `whileTap` (un pequeño "apretón"). Énfasis equivalente con `:focus-visible` para el teclado. Todo debe poder leerse y pulsarse sin ella (áreas táctiles de unos 44 px; verificar la cifra de WCAG).
      - El tamaño del paquete varía según la fuente: comprobarlo (p. ej. bundlephobia) si llega a preocupar.
    Componentes de interfaz con shadcn sobre Tailwind CSS v4 (decidido 2026-12-17). shadcn no es una dependencia: copia el código de cada componente en src/components/ui/ (npx shadcn@latest add <nombre>), que pasa a ser código del proyecto. Motivo: botones, inputs y formularios accesibles y con buen aspecto sin escribir el CSS a mano. Alias @ → src/ en tsconfig.json, tsconfig.app.json (sin baseUrl: en TypeScript 6 da error TS5101) y vite.config.ts.
    Frontend: React + TypeScript + Vite, con una capa api/ aislada y contra la API real (decidido 2026-12-14; sustituye a "con datos falsos primero"). Motivo: los endpoints de reserva ya existen y el objetivo es ponerlos a prueba; unos datos falsos esconderían justo lo que se quiere descubrir.
    Orden del frontend (decidido 2026-12-14): primero solo la página de reserva (/book/:slug), antes que las notificaciones; el panel del negocio, después del refresh token. Motivo: cambiar la API es barato mientras nadie la usa, así que conviene probarla pronto con una pantalla real; pero el frontend completo retrasaría demasiado las notificaciones, de las que dependen la verificación de email, la reserva sin cuenta y "olvidé mi contraseña". La página de reserva no necesita el refresh token: el access token de 10 minutos en memoria basta.
    Página de reserva como formulario por pasos (decidido 2026-12-18; sustituye a "todos los pasos apilados con lo elegido resaltado"): una pregunta por pantalla (servicio → profesional → día → hora → confirmar); elegir una opción avanza sola y "Atrás" borra la última elección. El paso actual se calcula a partir de lo elegido, no se guarda en un estado aparte. Motivo: la página apilada se veía cargada, y el formulario por pasos es más rápido en el móvil; con el paso calculado no hay dos fuentes de verdad que se contradigan (un "paso 3" sin profesional elegido), igual que ends_at lo calcula el servidor. Opciones en cuadrícula con Button de shadcn: Card no es interactiva (se reserva para el resumen antes de confirmar), Combobox sobra con pocas opciones, Hover Card no funciona en táctil, teclado ni lector de pantalla, y ToggleGroup (value siempre string[]) queda para probar más adelante. El estado del formulario vive en un hook (useBookingSelection) que expone lo elegido, el paso y acciones (select..., Atrás), nunca los set...: las reglas del formulario quedan en un solo sitio, como las reglas de negocio en el servicio del backend (decidido 2026-12-18). Diseño (2026-12-18): una caja exterior (negocio + barra) y dentro una Card con el paso actual; barra de progreso continua con checkpoints y el nombre debajo de cada círculo (al lado no cabía: las líneas quedaban en 0 px). La caja no se centra en vertical, porque cada paso mide distinto y saltaría; lleva un margen fijo arriba.
    graphify-out/ (grafo de conocimiento generado con graphify) va en .gitignore: se regenera, contiene rutas absolutas de la máquina y ensucia los diffs.
    La lista de pendientes es personal y no forma parte del repositorio.
