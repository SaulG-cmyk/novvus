-- Capa de identidad de la edición empresarial.
-- Vive en el esquema `academico`, separado de los esquemas `mod_*` de negocio.
-- Es idempotente: se puede aplicar sobre una base existente sin borrar datos.

CREATE SCHEMA IF NOT EXISTS academico;

CREATE TABLE IF NOT EXISTS academico.users (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id          UUID NOT NULL,
    username        TEXT NOT NULL,
    email           TEXT NOT NULL,
    display_name    TEXT NOT NULL,
    password_hash   TEXT NOT NULL,
    role            TEXT NOT NULL,
    is_active       BOOLEAN NOT NULL DEFAULT TRUE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    last_login_at   TIMESTAMPTZ,
    CHECK (role IN ('admin', 'finanzas', 'almacen', 'rrhh', 'auditor', 'lectura'))
);

CREATE UNIQUE INDEX IF NOT EXISTS users_org_username_uidx
    ON academico.users (org_id, lower(username));
CREATE UNIQUE INDEX IF NOT EXISTS users_org_email_uidx
    ON academico.users (org_id, lower(email));
CREATE INDEX IF NOT EXISTS users_org_active_idx
    ON academico.users (org_id, is_active);

CREATE TABLE IF NOT EXISTS academico.sessions (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID NOT NULL REFERENCES academico.users(id) ON DELETE CASCADE,
    token_hash      TEXT NOT NULL UNIQUE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    expires_at      TIMESTAMPTZ NOT NULL,
    last_seen_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    ip              TEXT,
    user_agent      TEXT
);

CREATE INDEX IF NOT EXISTS sessions_user_idx
    ON academico.sessions (user_id);
CREATE INDEX IF NOT EXISTS sessions_expira_idx
    ON academico.sessions (expires_at);

CREATE TABLE IF NOT EXISTS academico.audit_log (
    id              BIGSERIAL PRIMARY KEY,
    org_id          UUID NOT NULL,
    user_id         UUID,
    username        TEXT,
    action          TEXT NOT NULL,
    module          TEXT,
    resource        TEXT,
    method          TEXT,
    path            TEXT,
    status_code     INTEGER,
    ip              TEXT,
    detail          JSONB,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS audit_org_fecha_idx
    ON academico.audit_log (org_id, created_at DESC);
CREATE INDEX IF NOT EXISTS audit_usuario_idx
    ON academico.audit_log (user_id, created_at DESC);
