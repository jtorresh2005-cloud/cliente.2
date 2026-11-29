# Meyer Spa — Bloque 1 de la auditoría

## Archivos y conservación

Se modifican incrementalmente `app.py`, `frontend/src/App.jsx`, `frontend/src/AdminApp.jsx`, `frontend/src/ClienteApp.tsx`, `frontend/src/components/Login.jsx`, `GestionRoles.jsx`, `GestionUsuarios.jsx`, `VistaHorario.jsx`, `VistaDetalleCliente.jsx`, `frontend/src/services/api.js`.

Se agregan `frontend/src/components/ToastGlobal.jsx`, `EstablecerContrasena.jsx`, `VistaProcedimientosAsignados.jsx`, `migraciones/2026_11_bloque1_rbac.sql` y `tests/test_bloque1.py`.

Permanecen en su sitio todos los endpoints y componentes previos, incluso cuando requieren posteriores mejoras de otros bloques.

## Cambios de seguridad

- El backend no devuelve cuentas `super_admin` ni el rol `super_admin` a administradores. Los auxiliares tampoco pueden gestionar roles; no pueden acceder a esas cuentas. El rol histórico `especialista` deja de poder autenticarse y ya no aparece en selectores, pero los datos históricos se conservan.
- `horarios.ver` queda separado de `horarios.gestionar`. Concede lectura desde Roles y privilegios y prueba el resultado con la API.
- El usuario cliente no puede abrir el panel administrativo aunque cambie la URL; el portal cliente solicita autenticación.
- La API limita citas, procedimientos y horarios de un auxiliar a su perfil de `auxiliar` vinculado por correo con la cuenta `rbac_usuario`.
- La creación de auxiliares y clientes desde Usuarios exige SMTP, nombre y apellido, y crea también el perfil de `auxiliar` o `cliente` correspondiente (cargo o cédula, respectivamente); envía un enlace temporal de un solo uso. La cuenta nueva permanece inactiva hasta establecer contraseña.
- Los enlaces iniciales pueden activar solo la cuenta que se creó mediante invitación. Desactivar una cuenta invalida sus enlaces pendientes; la recuperación pública no puede reactivar cuentas desactivadas. Un administrador autorizado puede reenviar una invitación expresamente. La contraseña se almacena con `generate_password_hash`.
- La recuperación usa un token generado criptográficamente, de 30 minutos, cuyo SHA-256 se guarda en `rbac_token_contrasena`; tras consumirlo se marca usado. La renovación pública se limita a una solicitud cada cinco minutos por cuenta.

## Configuración

En la raíz de Flask configurar variables de entorno (no incluir credenciales en git):

```bash
export MEYER_SECRET_KEY="valor-aleatorio-de-alta-entropia"
export MEYER_DATABASE_URI="mysql+pymysql://usuario:clave@localhost/meyer_spa_db"
export MEYER_SMTP_HOST="smtp.proveedor.example"
export MEYER_SMTP_PORT="587"
export MEYER_SMTP_FROM="Meyer Spa <notificaciones@example.com>"
export MEYER_SMTP_USER="cuenta@example.com"
export MEYER_SMTP_PASSWORD="secreto-smtp"
export MEYER_SMTP_TLS="1"
export MEYER_FRONTEND_URL="http://localhost:5173"
```

Para SMTP sobre SSL directo (puerto 465), usar `MEYER_SMTP_SSL=1` y `MEYER_SMTP_TLS=0`. En producción, `MEYER_FRONTEND_URL` debe ser HTTPS. Un enlace de contraseña no debe imprimirse en logs.

## Migración

1. **Respaldar MySQL**. El `meyer_spa.sql` proporcionado solo define `rbac_usuario`, aunque `app.py` define muchos más modelos. No importarlo sobre una base activa como si fuera una migración.
2. Ejecutar `migraciones/2026_11_bloque1_rbac.sql` en `meyer_spa_db` para agregar la tabla de tokens y el permiso nuevo. Es idempotente sobre un esquema compatible con el actual.
3. Instalar dependencias Python: `pip install -r requirements.txt`.
4. Configurar SMTP y clave de sesión en el entorno.
5. Iniciar Flask mediante `python app.py` (debug desactivado por defecto; solo en desarrollo local definir `MEYER_DEBUG=1`) (que conserva el `db.create_all()` y la semilla RBAC). En el frontend `cd frontend && npm ci && npm run dev`.
6. Ejecutar pruebas de backend: `python -m unittest discover -s tests -v` y compilación frontend: `cd frontend && npm run build`.

**Cuenta maestra:** la migración crea el rol pero NO convierte automáticamente usuarios existentes en `super_admin`. La elevación a rol maestro debe realizarla el responsable autorizado mediante un procedimiento administrativo fuera de la interfaz pública, validando identidad y auditando la operación. Nunca permitir que el usuario se asigne ese rol a sí mismo desde la web.

**Notas de compatibilidad:** `/api/clientes/registro` mantiene el alta pública con contraseña introducida por el cliente (hasheada inmediatamente); las invitaciones se usan al crear cuentas de cliente o auxiliar desde Usuarios. `ClienteApp.tsx` aún contiene información de agenda/promociones de demostración: la integración de esas pantallas con datos reales corresponde al siguiente bloque. Los nombres de dominio empleados por `app.py` (`cliente`, `auxiliar`, etc.) deben existir en la base real para funcionar.
