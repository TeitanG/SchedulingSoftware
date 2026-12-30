Contexto del proyecto: SchedulingSoftware (backend)

    Documento para retomar el trabajo en una conversación nueva o para que alguien nuevo entienda el proyecto. Última actualización: 2026-12-29. Las decisiones de diseño y su motivo están en docs/DECISIONS.md.

1. Qué es

Software de agendamiento de citas (negocios, proveedores, servicios, horarios y citas). Es un proyecto de aprendizaje con objetivo de convertirse en producto (modelo de negocio: licencia vitalicia + cuota de mantenimiento). El backend se migró de MongoDB a PostgreSQL. El frontend (React + TypeScript + Vite) está empezando por la página de reserva: en frontend/ hay una home (/) donde se escribe el slug, un layout común con cabecera y modo oscuro (Tailwind + shadcn) y una página 404. La ruta /book/:slug muestra el negocio (con skeleton mientras carga, y la 404 si no existe), sus servicios con precio, los profesionales del servicio elegido y los días (los que no tienen hueco, en gris; vienen de /days) y las horas (DayList, SlotList), cada paso en su sección con título; ya es un formulario por pasos (una pregunta por pantalla, barra de progreso con checkpoints y la caja del paso en una Card; ver DECISIONS.md). Servicios y profesionales ya van en tarjetas horizontales; sobre la tarjeta del paso se ve lo ya elegido y el foco pasa al título al cambiar de paso (2026-12-28). Faltan las animaciones (sección 10 del TODO), juntar día y hora en un paso (propuesta), los días sin huecos en gris (ruta nueva /days, por decidir). El login, el consentimiento y confirmar la cita funcionan desde el 2026-12-28: la página reserva de principio a fin con cuenta. Estado del 2026-12-28: ver "Retomar aquí" en TODO.md.
2. Stack y versiones
Pieza	Versión / detalle
Python	3.13 (venv en backend/venv)
FastAPI	Endpoints síncronos (def, no async def) porque la sesión de SQLModel es síncrona
SQLModel	0.0.49
SQLAlchemy	2.1.8
Driver	psycopg[binary] (psycopg 3)
Migraciones	Alembic
Config	pydantic-settings (App/config.py, lee .env)
Base de datos	PostgreSQL 17 en Docker (docker-compose.yml en la raíz del repo)
Correo (desarrollo)	Mailpit en Docker: SMTP en localhost:1025, buzón en http://localhost:8025
Docs de la API	Scalar en /scalar
Calidad	Ruff (lint/format) y Pyright (tipos)

.env (en backend/, no se sube a Git):

DATABASE_URL=postgresql+psycopg://app:app@localhost:5433/scheduling
SQL_ECHO=true
SECRET_KEY=<generar con secrets.token_urlsafe(); nunca en Git>
ACCESS_TOKEN_EXPIRE_MINUTES=10
ALGORITHM=HS256
CORS_ORIGINS=["http://localhost:5173"]
SMTP_HOST=localhost
SMTP_PORT=1025
EMAIL_FROM=agenda@example.com

La plantilla está en backend/.env.example. La app no arranca si faltan DATABASE_URL, SECRET_KEY, ALGORITHM, SMTP_HOST, SMTP_PORT o EMAIL_FROM. Sin CORS_ORIGINS arranca, pero ningún frontend puede llamarla desde el navegador.

El puerto es 5433 porque el 5432 daba problemas en Windows (probablemente otro Postgres local).
3. Estructura

backend/
├── main.py
├── alembic.ini / alembic/            ← migraciones (env.py usa get_settings y SQLModel.metadata)
├── scripts/print_ddl.py              ← imprime el CREATE TABLE / CREATE INDEX de todos los modelos
├── scripts/send_test_email.py        ← envía un correo de prueba a Mailpit
└── App/
    ├── config.py                     ← Settings (pydantic-settings) + get_settings()
    ├── security.py                   ← hash de contraseñas (Argon2, pwdlib) y JWT (PyJWT)
    ├── db/
    │   ├── engine.py                 ← engine + get_session()
    │   └── models/                   ← un archivo por entidad + common.py + auth.py (LoginRequest, TokenResponse)
    ├── repositories/                 ← un archivo por entidad: clase abstracta (ABC) + implementación SQL<X>Repository
    ├── notifications/                ← Notifier (contrato, ABC) y EmailNotifier (smtplib)
    ├── service/                      ← lógica de negocio, un archivo por entidad + auth.py + errors.py + permissions.py
    ├── dependencies/dependencies.py  ← SessionDep, los <X>ServiceDep, CurrentUserDep, PlatformAdminDep, SelfDep / SelfOrPlatformAdminDep y MemberDep / AdminDep / OwnerDep / ProviderOrAdminDep
    └── routers/                      ← un router por entidad + auth.py; __init__.py decide cuáles se incluyen

frontend/                             ← React 19 + TypeScript + Vite + ESLint + Tailwind CSS v4 + shadcn. Hoy es una SPA (todo se pinta en el navegador); el usuario planea dejar de serlo pronto (dicho el 2026-12-23; con qué herramienta, por decidir). Afecta al SEO, OpenGraph y meta tags (ver TODO.md, sección 11)
├── vite.config.ts                    ← puerto 5173 fijo (strictPort): es el único origen que permite CORS; plugin de Tailwind y alias @ → src/
├── components.json                   ← configuración de shadcn (lo crea npx shadcn@latest init)
├── .env                              ← VITE_API_URL (plantilla en .env.example; no es secreto: acaba en el navegador)
└── src/                              ← main.tsx (arranque + BrowserRouter), App.tsx (rutas), index.css
    ├── types/booking.ts              ← tipos copiados a mano de los schemas Booking...Public
    ├── api/booking.ts                ← todas las llamadas a la API; si la respuesta no es ok, lanzan ApiError
    ├── api/auth.ts                   ← login (devuelve el access token) y register (crea la cuenta); sus tipos, en types/auth.ts
    ├── api/errors.ts                 ← ApiError (Error con el status HTTP y detail, el mensaje del backend o null) y toApiError (lo crea leyendo el cuerpo; hoy solo lo usa createAppointment)
    ├── pages/                        ← una página por URL: HomePage (/), BookingPage (/book/:slug), NotFoundPage (*, y negocio inexistente)
    ├── components/                   ← Layout (cabecera + <Outlet />) y piezas de una página (ServiceList, ProviderList, DayList, SlotList, StepProgress (barra de pasos), SelectionLine (lo ya elegido), BookingSummary (resumen antes de confirmar), LoginForm y RegisterForm (entrar o crear cuenta dentro del paso Confirmar), BookingSuccess (cita creada, con el booking_code), BookingPageSkeleton)
    │   └── ui/                       ← componentes de shadcn (button, card, input, label, skeleton): generados, se importan con @/components/ui/...
    ├── hooks/                        ← hooks propios de la página de reserva: useBusiness (carga el negocio) y useBookingSelection (lo elegido, el paso actual con getStep, select... y Atrás; también STEPS, la lista de pasos de la barra)
    ├── lib/utils.ts                  ← cn() para combinar clases de Tailwind (lo usa shadcn)
    └── utils/                        ← formatPrice.ts (precio con Intl.NumberFormat: COP sin decimales, USD en centavos) y formatTime.ts (todayIn, dayIn, addDays, formatTime: fechas y horas en la zona del negocio) y formatPhone.ts (teléfono legible con libphonenumber-js)

Ya no quedan archivos de Mongo.
4. El patrón de cada entidad

modelos → repositorio (abstracto + SQL) → servicio → dependencia → router → probar en Scalar

Modelos (App/db/models/<entidad>.py)
Clase	Para qué
<X>Base	Campos comunes a tabla, Create y Public
<X> (table=True)	La tabla: id, claves foráneas, created_at, updated_at, índices y CHECK. No valida al construirse: nunca se usa para recibir datos de la API
<X>Create	Entrada del POST. Valida. Sin id, sin created_at, sin ids que vengan de la URL
<X>Public	Salida de la API (response_model)
<X>Update	Entrada del PATCH. Todo opcional (`| None = None`); los campos obligatorios en la tabla rechazan null explícito con reject_null

Validadores compartidos en App/db/models/common.py: utc_now, clean_name, empty_to_none, normalize_phone, validate_timezone, y constantes (NAME_MAX, EMAIL_MAX, PHONE_MAX, DESCRIPTION_MAX…).
Repositorio

    Recibe una Session. Solo habla con la base de datos; no sabe nada de HTTP.
    Métodos típicos: get (-> X | None), add, update(entity, changes), list_all / list_by_<padre> con limit, offset y order_by.
    add/update: session.add → commit (con try/except IntegrityError: rollback; raise) → refresh.

Servicio

    Recibe los repositorios que necesite (a veces varios).
    get devuelve X (sin None): convierte el None en 404.
    Comprobaciones contra lo guardado (pertenencia al padre de la URL, estado activo, reglas que combinan campos guardados + cambios) van aquí.
    Errores de unicidad: _raise_if_conflict + conflict_message(error, UNIQUE_MESSAGES) (en App/service/errors.py) → 409. UNIQUE_MESSAGES solo contiene restricciones de unicidad (nunca CHECK), con el nombre copiado exactamente del modelo o de Postgres.
    _raise_if_conflict se anota -> NoReturn.

Router

    prefix en plural o anidado (/businesses/{business_id}/...). El nombre de cada {parametro} del prefix debe coincidir exactamente con el parámetro de la función.
    response_model=<X>Public / list[<X>Public], status_code=201 en POST, 204 en DELETE.
    Paginación: limit: Annotated[int, Query(ge=1, le=100)] = 50, offset: Annotated[int, Query(ge=0)] = 0.

5. Estado actual
Entidad	Rutas	Estado
businesses	/businesses	✅ (slug único para el link de reserva; PATCH /slug solo propietario)
users	/users	✅
business_members	/businesses/{business_id}/members	✅
services	/businesses/{business_id}/services	✅
provider_services	/businesses/{business_id}/services/{service_id}/providers	✅ (clave compuesta, DELETE real)
availabilities	/businesses/{business_id}/members/{member_id}/availabilities	✅
customers	/businesses/{business_id}/customers	✅ (user_id opcional, nunca del JSON; consentimiento obligatorio)
appointments	/businesses/{business_id}/appointments	✅ (cita + primera fila de historial en una sola transacción, FOR UPDATE del proveedor)
appointments_status_history	/businesses/{business_id}/appointments/{appointment_id}/history	✅ (solo inserción; changed_by opcional)
auth	/auth/login, /auth/me	⏳ En curso (ver sección 6)
booking (público)	/book/{slug}, /book/{slug}/services, /book/{slug}/services/{service_id}/providers, /book/{slug}/slots, /book/{slug}/days, /book/{slug}/consent (con token: ¿debe aceptar el tratamiento de datos?), /book/{slug}/appointments	✅ lectura sin token y POST de la cita con cuenta (token obligatorio); schemas propios. Falta: reserva sin cuenta

Las reglas de las citas (ends_at calculado por el servidor, zona horaria, capacidad, transiciones de estado, booking_code) están en DECISIONS.md → "Citas".
6. En curso: login y autorización

Hecho:

    Paso 1 – Contraseñas: users.password_hash con Argon2 (migración c645a529e598). POST /users recibe la contraseña; el hash nunca sale en una respuesta.
    Paso 2 – Login: POST /auth/login → access token JWT (HS256, 10 min, sub + exp). Mismo 401 para email inexistente y contraseña incorrecta; 403 si la cuenta está inactiva.
    Paso 3 – Usuario actual: get_current_user / CurrentUserDep (carga el usuario de la BD en cada petición) y GET /auth/me.

    Paso 4 (parte 1) – Columnas de roles (migración c8fa27da7e9a): users.is_platform_admin y business_members.is_owner, ambas con server_default false y fuera de los modelos Create/Update (is_owner sí sale en BusinessMembersPublic; is_platform_admin no sale en ninguno). Índices únicos parciales business_members_one_owner_per_business (business_id) y business_members_one_business_per_owner (user_id), los dos WHERE is_owner, y CHECK business_members_owner_is_admin (NOT is_owner OR is_admin). El downgrade se detiene si hay dueños o administradores de la plataforma. Reglas probadas en psql.

    Paso 4 (parte 2) – Repositorio get_by_user_and_business y BusinessMemberService.require_member: no miembro, miembro desactivado o negocio inexistente → mismo 404; negocio desactivado → 403. El servicio de miembros responde 409 si se le quita is_admin al propietario o se le desactiva. response_409 se dividió en response_409_inactive / _owner_admin / _inactive_owner; response_403 recibe el mensaje.
    Dependencias de autorización (dependencies.py): MemberDep (get_current_member: CurrentUserDep + business_id de la URL + require_member), AdminDep (is_admin; el propietario pasa porque siempre es admin), OwnerDep (is_owner) y ProviderOrAdminDep (get_self_or_admin: el miembro del {member_id} de la URL o un admin); rol insuficiente → 403 "Not allowed". Solo sirven en rutas con {business_id} en la URL. Son dependencias, no middleware (motivo en DECISIONS.md).

    Paso 5 (rutas de gestión protegidas y probadas, 2026-12-01; las rutas de reserva ya están diseñadas: lectura pública, huecos y POST con cuenta hechos, falta la reserva sin cuenta) – Proteger cada endpoint según "Permisos por endpoint" de DECISIONS.md. Cómo se aplica:
        Dependencia en el router (dependencies=[Depends(get_current_member)]) para el mínimo común; en el decorador (dependencies=[Depends(get_admin)]) cuando una ruta pide más y no necesita el miembro.
        Si el servicio necesita al miembro: el endpoint recibe member: MemberDep (nunca BusinessMembers a secas: FastAPI lo leería del cuerpo de la petición y el cliente podría inventarlo) y el servicio recibe BusinessMembers.
        Regla: si el dato que decide el permiso está en la URL, va en una dependencia; si está en el cuerpo o en la base de datos, en el servicio.
    Hecho y probado: servicios (ver → miembros; POST/PATCH → admin), proveedores de un servicio (ver → miembros; POST/DELETE → admin), disponibilidad (ver → miembros; POST/PATCH → él mismo o admin), clientes (todo → miembros).
    Citas (hecho): check_appointment_access(member, provider_id) en App/service/permissions.py → 403 si no es admin ni la cita es suya; AppointmentService la usa en create y get (update_status y update_notes pasan por get); listar filtra por provider_id calculado en el servicio; changed_by = member.user_id; update_notes no escribe en el historial.
    Historial de citas (hecho): router con get_current_member; el servicio usa check_appointment_access con el provider_id de la cita (404 primero, luego 403).
    Negocios (hecho): sin dependencia en el router (cada ruta pide algo distinto). POST /businesses → cualquier usuario autenticado; el creador queda como propietario (is_owner + is_admin) en la misma transacción (BusinessRepository.add_with_owner); ya es dueño de otro → 409. GET /businesses → plataforma (PlatformAdminDep); GET /businesses/{id} → miembros; PATCH /businesses/{id} → admin; PATCH /businesses/{id}/active → plataforma. active solo en Business y BusinessPublic. Pendiente: la comprobación del email verificado en POST /businesses (cuando exista la verificación).
    Miembros (hecho y probado, 2026-12-01): router con get_admin (las 4 rutas piden al menos admin); POST y PATCH reciben el actor (AdminDep) y el servicio decide: crear un admin → solo el propietario; PATCH de un no propietario → 403 si el destino es admin (incluidos él mismo y el propietario) o si los cambios traen is_admin. Las comprobaciones de negocio inexistente / inactivo se quitaron del servicio (ya las hace require_member). En update, las reglas del propietario (409) van antes que la regla genérica del rol (422): la más específica primero.
    Usuarios (hecho y probado, 2026-12-01): POST /users público (active ya no está en UserCreate ni en UserUpdate, solo en User y UserPublic); GET /users → plataforma; GET /users/{id} → get_self_or_platform_admin; PATCH /users/{id} (nombre, email) → get_self (la plataforma tampoco edita perfiles ajenos); PATCH /users/{id}/active → plataforma (UserUpdateActive + set_active). get_self y get_self_or_platform_admin comparan URL con token sin consultar la BD: dan 403 igual a ids existentes e inexistentes.

Siguiente (orden acordado el 2026-12-01; cambiado el 2026-12-14: la página de reserva del frontend va antes que las notificaciones):

    1. (Hecho, 2026-12-01) users.last_login_at (primera pieza de "Cuentas inactivas" en DECISIONS.md): migración c26725356c67 (downgrade protegido) + AuthService.login la actualiza solo en un login correcto. Falta hacerlo también en el refresh cuando exista.
    2. (Hecho, 2026-12-01) Reglas 409 al desactivar usuarios: nadie se desactiva a sí mismo, ni al último administrador de la plataforma, ni al propietario de un negocio activo.
    3. Rutas de reserva (diseño decidido el 2026-12-01; ver "Rutas de reserva" en DECISIONS.md y el plan detallado en TODO.md). Resumen: link /book/{slug} (slug único, solo lo cambia el propietario, sin redirección); mirar es público; reservar con cuenta o sin cuenta (nombre, apellido, email verificado por código al abrir el link; V1 solo email); el sistema propone el profesional más cercano disponible (desempate: menos citas ese día) y el cliente lo confirma; datos de clientes se guardan y solo se anonimizan a petición. Orden: slug → rutas públicas de lectura → huecos libres → POST con cuenta → reserva sin cuenta (tras el paso 4) → customers.last_name.
       Slug terminado y probado (2026-12-03, 24/24): businesses.slug (normalize_slug en common.py, CHECK businesses_slug_format, único businesses_slug_unique), migración 49182dd8db94 (tres pasos; downgrade protegido si hay slugs personalizados), POST /businesses lo recibe, PATCH /businesses/{business_id}/slug solo propietario (get_owner), mismo slug → 200 (idempotente), ocupado → 409. Commit eba98a1.
       Rutas públicas de lectura terminadas y probadas (2026-12-03, 38 pruebas contra la API): router /book sin autenticación, BookingService y schemas Booking...Public en App/db/models/booking.py. GET /book/{slug} (slug con lower(), inexistente o inactivo → mismo 404), GET /book/{slug}/services (solo activos, paginado) y GET /book/{slug}/services/{service_id}/providers (JOIN provider_services → business_members → users; solo proveedores activos con usuario activo; servicio inexistente, inactivo o de otro negocio → mismo 404). Router con prefix /book/{slug}; la ruta del negocio es "" (no "/", que añade barra final y provoca un 307). 
       Huecos libres (terminado 2026-12-10): migración 2f16dcb24a57 aplicada (services.slot_interval > 0, services.min_notice ≥ 0, businesses.booking_window_days 0–365, con server_default, CHECK y downgrade protegido; commit 4eff83d). booking_window_days sale también en BookingBusinessPublic. 2026-12-09: schema BookingSlotPublic terminado (starts_at / ends_at con AwareDatetime), dataclasses AvailabilityBlock / BookedAppointment / Slot, day_bounds y compute_slots terminada en App/service/slots.py (genera candidatos por bloque, aplica anticipación mínima y capacidad, y devuelve un hueco por hora con el profesional de menos citas ese día; empate → menor id; ordenado). 2026-12-10: 20 tests con pytest en backend/tests/test_slots.py (python -m pytest desde backend/). Paso 4 hecho: list_all_providers (ProviderServiceRepository), list_active_by_members_and_day (AvailabilityRepository) y list_active_by_providers_between (AppointmentRepository), probados contra la BD. BookingService.get_slots y la ruta GET /book/{slug}/slots hechos y probados (2026-12-10; 5 consultas). Pruebas contra la API terminadas (2026-12-10; cita de prueba GBT-JUR el 14-dic en business-c0e6976f). Huecos libres terminado y subido (commit c27ea08, push a origin/main). CORS configurado (2026-12-10; orígenes en CORS_ORIGINS del .env). POST /book/{slug}/appointments con cuenta terminado y probado (2026-12-12; BookingService.create_appointment, también con dos clientes a la vez). Sigue: página de reserva /book/:slug en el frontend (TODO.md 1.1) y, después, notificaciones y verificación de email. Límites y reglas en DECISIONS.md → "Huecos libres".
       Commit d6752db (2026-12-03): reglas 409 de set_active, arreglos de la migración e125a09dbcbd y de UNIQUE_MESSAGES y los docs. Incluye también el modelo del slug a medio hacer (sin migración todavía): hasta el commit de la migración, ese commit no arranca contra la BD.
    4. Notificaciones y verificación de email (con ella, la comprobación en POST /businesses).
    Varios negocios por propietario (decidido 2026-12-03, ver DECISIONS.md): el primero por autoservicio; los adicionales solo vía soporte (plataforma) tras verificar la identidad. Se hace después del slug: quitar el índice business_members_one_business_per_owner, regla 409 en el servicio y ruta de la plataforma.
    Cambio de propietario (PATCH /businesses/{business_id}/owner) y negocios adicionales: solo cuando exista el SOP de verificación de identidad.
    Pasos 6–8 – Refresh token, límite de intentos de login y auditoría.

La base de datos se reinició a propósito el 2026-11-29 (docker compose down -v + alembic upgrade head). Datos de prueba para el frontend (2026-12-17): /book/luna, /book/sol y /book/mar, 3 profesionales cada uno, contraseña Prueba123 (detalle en TODO.md). Datos más antiguos: negocio "Claude Test 049e28" con usuarios claudetest-{admin,provA,provB,stranger}-049e28@example.com (contraseña ClaudeTest123), además de los del usuario.

El detalle de cada paso está en la lista personal de pendientes (docs/TODO.md, solo lo pendiente) y lo ya hecho en docs/TODO.completed.md; las dos fuera de Git.
7. Pendiente para más adelante

    Verificación de email (con ella, la comprobación del email verificado en POST /businesses; la creación pública ya está hecha) y notificaciones (email primero).
    Tests con pytest: hechos los de compute_slots y compute_available_days (tests/test_slots.py) y needs_consent (tests/test_customer.py) y EmailNotifier (tests/test_notifier.py, con un servidor SMTP falso); faltan los de servicios y rutas.
    Restricción de solapamiento de disponibilidades a nivel de base de datos (opcional, avanzado).
    Pagos (licencia + mantenimiento): tablas futuras, no afectan al esquema actual.
    Frontend: después de la página de reserva (en curso), el panel del negocio, que necesita antes el refresh token.

8. Comandos del día a día

Todo a la vez (desde la raíz del repo, en PowerShell): .\dev.ps1 arranca Docker, la base de datos, la API y el frontend en una sola terminal; Ctrl+C para la API y el frontend (la base de datos sigue). Reinicia la API al guardar un archivo del backend y aguanta los errores de código (sin uvicorn --reload, que en Windows manda Ctrl+C a toda la terminal). No aplica migraciones ni instala dependencias.

Para montar el proyecto desde cero en otro computador (Git, Python 3.13, Docker, .env, migraciones): docs/clonegit.md (guía personal, fuera de Git).

Docker (desde la raíz del repo, con Docker Desktop abierto):

docker compose up -d
docker compose ps
docker compose logs db          # esperar "ready to accept connections"
docker compose stop
docker compose exec db psql -U app -d scheduling

Backend (desde backend/, con el venv activo):

uvicorn main:app --reload        # Scalar en http://localhost:8000/scalar
python -m scripts.print_ddl
alembic check                    # ¿modelos y BD coinciden? Ejecutar ANTES de generar migraciones
alembic revision --autogenerate -m "mensaje"   # revisar SIEMPRE el archivo generado
alembic upgrade head
pyright App
ruff check App

Frontend (desde frontend/):

npm install                      # solo la primera vez
npm run dev                      # http://localhost:5173 (no comprueba los tipos)
npm run lint
npm run build                    # comprueba los tipos y genera dist/

En psql: \dt, \d tabla, \dT, \x, \q. Las consultas SQL terminan en ;.
9. Errores que ya nos pasaron (lista de revisión)

    Mayúsculas donde no tocan: "Users", created_At, "Appointmentstatus", session.add(User) en vez de user, claves de UNIQUE_MESSAGES.
    Paginación: offset por defecto debe ser 0; no pasar offset=limit.
    Filtros: if active is not None: (no is None).
    Argumentos del mismo tipo intercambiados (dos UUID): usar argumentos por nombre. Pyright no lo detecta.
    Validadores: toda rama termina en return o raise. model_validator devuelve self. En los Update, manejar None primero.
    Tipos: repositorio get -> X | None; servicio get -> X. Un | None que no debe estar genera código muerto en otros sitios.
    Clase en vez de objeto también en las consultas: Appointment.provider_id (la columna) no es un valor; usarlo como valor de un filtro da columna == columna y no filtra nada. Pyright no lo detecta.
    Condiciones negadas: escribir la regla en positivo y negarla entera (if not (a or b)) en vez de negar cada parte a mano (De Morgan).
    Permisos en un update: decidir con el valor guardado (business_member.is_admin) y con qué campos se envían ("is_admin" in changes), nunca con la variable que mezcla guardado + cambios (changes.get(campo, guardado)): esa sirve para validar cómo queda el registro, no para decidir quién puede cambiarlo.
    En un endpoint, un modelo sin Depends (member: BusinessMembers) se lee del cuerpo de la petición: el actor debe ser siempre un ...Dep.
    No silenciar avisos (# type: ignore, # noqa) sin entender la causa. Excepciones legítimas: __tablename__ y Modelo.active == True dentro de .where(...).
    self.session.get/add dentro del repositorio, no self.get/self.add (recursión / doble commit).
    __table_args__ es una tupla (ojo con la coma); los nombres de foreign_key usan el __tablename__.
    Los límites de Pydantic (ge, gt) deben decir lo mismo que los CHECK de Postgres, en Base y en Update.
    alembic check antes de revision --autogenerate; revisar el downgrade (borrar enums con checkfirst, nombres en minúsculas).
    Si Pylance marca algo raro, contrastar con pyright en la terminal y reiniciar el language server.
    Preguntar por un tipo: isinstance(value, str), nunca value is str / is not str (compara con la clase y siempre da lo mismo). En validadores mode="before" llega cualquier cosa del JSON: anotar value: object y devolver sin tocar lo que no sea del tipo esperado (si no, AttributeError → 500).
    sqlmodel.Field no tiene pattern y su regex se ignora en silencio: comprobar la regex a mano (re.fullmatch) en un validador.
    Añadir una clave a UNIQUE_MESSAGES no basta: el método del servicio debe envolver la escritura en try / except IntegrityError + _raise_if_conflict, o el conflicto sale como 500.
    El autogenerado de Alembic no crea los CHECK nuevos ni respeta los tres pasos de una columna obligatoria: leer siempre la migración generada.
    response_model: los campos del schema deben llamarse igual que los atributos del objeto devuelto (id, no service_id) y aceptar todo lo que la tabla pueda guardar (str | None si la columna admite NULL); si no, 500.
    Dependencias: siempre SessionDep, nunca Session a secas (FastAPI intentaría leerla de la petición y falla al registrar la ruta). Pyright no lo detecta.
    Una ruta que devuelve una lista lleva response_model=list[X]; con X a secas, 500 (incluso con la lista vacía).
    Con el {parametro} en el prefix del router, la ruta raíz es "" y no "/": "/" crea la URL con barra final y la URL sin barra recibe un 307.
    Decorador de ruta con @: router.get(...) sin @ no registra nada (la URL da el 404 genérico de FastAPI, sin {"Error": ...}). Pista: Ruff separa con dos líneas en blanco la sentencia suelta del def.
    Python pega strings seguidos sin espacio ("a" "b" → "ab"): el espacio va al final de cada línea del mensaje. También en el SQL de las migraciones ("FROM services" "WHERE" → servicesWHERE).
    Nombres de columna dentro de strings (CHECK, SQL de migraciones, @field_validator): ninguna herramienta los revisa; una errata (booking_window_day) solo aparece al ejecutar.
    Cantidades (minutos, días) son int, no time ni date: time es una hora del reloj y date una fecha.
    lt excluye el límite y le lo incluye: un máximo "hasta 365" es le=365.
    Varios raise seguidos solo muestran el primero: si hay varias causas, juntarlas en una lista y lanzar un solo error.
    Frontend: return con el JSX en la línea siguiente devuelve undefined (página en blanco, sin error): siempre return ( en la misma línea.
    Frontend: un import con otras mayúsculas que el archivo (./components/layout para Layout.tsx) funciona en Windows y falla en Linux (servidor): TypeScript lo marca con TS1261.
    Frontend: @ es src/, hay que escribir el camino completo desde ahí (@/components/ui/skeleton). Si el editor marca error y tsc -b no, comprobar con npx tsc -b --force (caché).
    Frontend: HTMLHeadElement es <head> y HTMLHeadingElement es <h1>…<h6>: un ref a un título usa el segundo.
    Frontend: los hooks (useRef, useEffect…) van antes de cualquier return temprano del componente.
    Frontend: mirar de dónde viene un import automático; hay dos Button (@base-ui sin estilos y @/components/ui con shadcn).

