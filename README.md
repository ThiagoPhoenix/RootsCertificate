# RootsCertificate

Sistema de controle de certificados de equipamentos náuticos. Desenvolvido para oficiais de náutica gerenciarem vencimentos, armazenarem PDFs e controlarem o ciclo de vida de certificados a bordo de embarcações.

---

## Sumário

- [Visão Geral](#visão-geral)
- [Stack Tecnológica](#stack-tecnológica)
- [Arquitetura](#arquitetura)
- [Estrutura de Diretórios](#estrutura-de-diretórios)
- [Pré-requisitos](#pré-requisitos)
- [Como Rodar](#como-rodar)
- [Variáveis de Ambiente](#variáveis-de-ambiente)
- [API — Endpoints](#api--endpoints)
- [Controle de Acesso (Roles)](#controle-de-acesso-roles)
- [LGPD](#lgpd)
- [Testes](#testes)
- [Fases de Desenvolvimento](#fases-de-desenvolvimento)
- [Decisões de Arquitetura](#decisões-de-arquitetura)

---

## Visão Geral

| Característica | Detalhe |
|---|---|
| Tipos de certificado | Segurança, Navegação, Classificação, Outros |
| Usuários | Oficiais do mesmo navio com perfis distintos |
| Formato de entrada | PDFs digitais |
| Alertas de vencimento | 30 / 60 / 90 dias — painel + e-mail |
| Operação | Offline-first (PWA) com sync para PostgreSQL |
| Conformidade | LGPD — consentimento, auditoria, anonimização |

---

## Stack Tecnológica

| Camada | Tecnologia |
|---|---|
| Backend | Python 3.12 + FastAPI + SQLAlchemy 2.0 |
| Frontend | React 18 + TypeScript + Vite + PWA |
| Banco (produção) | PostgreSQL 16 |
| Banco (offline / testes) | SQLite + aiosqlite |
| Autenticação | JWT (python-jose) + bcrypt (passlib) |
| Validação | Pydantic v2 |
| E-mail | FastAPI-Mail |
| Scheduler | APScheduler |
| Containerização | Docker + Docker Compose |
| Testes | Pytest + pytest-asyncio (backend) · Vitest (frontend) |

---

## Arquitetura

Clean Architecture com 4 camadas. A regra de dependência é rígida: **camadas internas nunca importam camadas externas.**

```
┌─────────────────────────────────────────────┐
│              presentation/                  │  ← FastAPI routes, Pydantic schemas
├─────────────────────────────────────────────┤
│              infrastructure/                │  ← SQLAlchemy, e-mail, storage
├─────────────────────────────────────────────┤
│              application/                   │  ← Casos de uso
├─────────────────────────────────────────────┤
│              domain/                        │  ← Entidades puras + interfaces
└─────────────────────────────────────────────┘
         ↑ direção das dependências
```

### Entidades do Domínio

```
User
  id, name, email, hashed_password, role (ADMIN|EDITOR|VIEWER)
  is_active, consent_accepted_at (LGPD), created_at

Equipment
  id, name, serial_number, manufacturer, location_onboard
  category (SAFETY|NAVIGATION|CLASSIFICATION|OTHER)
  created_at, updated_at

Certificate
  id, equipment_id, title, issuer, issued_at, expires_at
  file_path, uploaded_by, created_at

AuditLog  (LGPD)
  id, user_id, action, target_type, target_id, ip_address, timestamp
```

---

## Estrutura de Diretórios

```
RootsCertificate/
│
├── docker-compose.yml
├── .gitignore
├── brainstorming.md              ← Decisões de design documentadas
├── PROMPT_DESENVOLVIMENTO.md     ← Prompt de referência para desenvolvimento
├── README.md
│
├── data/
│   └── certificates/             ← Diretório fixo de PDFs (volume Docker)
│       └── {ano}/{equipment_id}/{uuid}_{filename}.pdf
│
├── backend/
│   ├── Dockerfile
│   ├── pyproject.toml
│   ├── .env                      ← Variáveis de ambiente (não comitar)
│   ├── .env.example
│   │
│   ├── src/
│   │   ├── main.py               ← Entrypoint FastAPI
│   │   │
│   │   ├── domain/
│   │   │   ├── entities/
│   │   │   │   ├── user.py
│   │   │   │   ├── equipment.py
│   │   │   │   ├── certificate.py
│   │   │   │   └── audit_log.py
│   │   │   └── repositories/     ← Interfaces (ABCs)
│   │   │       ├── user_repository.py
│   │   │       ├── equipment_repository.py
│   │   │       └── audit_log_repository.py
│   │   │
│   │   ├── application/
│   │   │   └── use_cases/
│   │   │       ├── create_user.py
│   │   │       ├── authenticate_user.py
│   │   │       ├── create_equipment.py
│   │   │       └── list_equipments.py
│   │   │
│   │   ├── infrastructure/
│   │   │   ├── config.py         ← Settings (pydantic-settings)
│   │   │   ├── database/
│   │   │   │   ├── models.py     ← SQLAlchemy 2.0 ORM
│   │   │   │   └── session.py    ← AsyncSession factory
│   │   │   └── repositories/     ← Implementações concretas
│   │   │       ├── user_repository_impl.py
│   │   │       ├── equipment_repository_impl.py
│   │   │       └── audit_log_repository_impl.py
│   │   │
│   │   └── presentation/
│   │       ├── dependencies.py   ← Injeção de dependência + JWT guard
│   │       ├── api/
│   │       │   ├── auth.py       ← POST /api/auth/login
│   │       │   ├── users.py      ← POST /api/users, /api/users/register
│   │       │   └── equipment.py  ← GET/POST /api/equipments
│   │       └── schemas/
│   │           ├── user_schemas.py
│   │           └── equipment_schemas.py
│   │
│   └── tests/
│       ├── conftest.py           ← Fixtures SQLite in-memory
│       ├── test_create_user.py
│       ├── test_create_equipment.py
│       └── test_authenticate_user.py
│
└── frontend/
    ├── Dockerfile
    ├── package.json
    ├── vite.config.ts            ← PWA + proxy /api
    ├── tsconfig.json
    ├── index.html
    └── src/
        ├── main.tsx
        ├── App.tsx               ← Roteamento + PrivateRoute
        ├── index.css
        ├── types/
        │   └── index.ts
        ├── services/
        │   └── api.ts            ← Axios + interceptor JWT
        ├── hooks/
        │   └── useAuth.ts        ← Login/logout + localStorage
        └── pages/
            ├── LoginPage.tsx
            ├── DashboardPage.tsx
            └── EquipmentsPage.tsx
```

---

## Pré-requisitos

- [Docker](https://www.docker.com/) e Docker Compose
- (opcional, para dev local) Python 3.12+ e Node.js 20+

---

## Como Rodar

### Com Docker (recomendado)

```bash
# 1. Clone o repositório
git clone <url>
cd RootsCertificate

# 2. Copie o arquivo de variáveis
cp backend/.env.example backend/.env

# 3. Suba os containers
docker-compose up --build
```

| Serviço | URL |
|---|---|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| Documentação API (Swagger) | http://localhost:8000/docs |
| Banco de dados | localhost:5432 |

---

### Desenvolvimento local (sem Docker)

**Backend:**
```bash
cd backend

# Instalar dependências
pip install -e ".[dev]"

# Variáveis de ambiente (ajuste DATABASE_URL para SQLite se não tiver Postgres)
cp .env.example .env
# DATABASE_URL=sqlite+aiosqlite:///./rootscertificate.db

# Rodar
uvicorn src.main:app --reload
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

---

## Variáveis de Ambiente

Arquivo: `backend/.env`

| Variável | Padrão | Descrição |
|---|---|---|
| `DATABASE_URL` | `postgresql+asyncpg://roots:roots@db:5432/rootscertificate` | String de conexão async |
| `SECRET_KEY` | — | Chave JWT — **troque em produção** |
| `ALGORITHM` | `HS256` | Algoritmo JWT |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `480` | Expiração do token (8h) |
| `CERTIFICATES_DIR` | `/data/certificates` | Diretório fixo de PDFs |
| `MAIL_SERVER` | `smtp.gmail.com` | Servidor SMTP |
| `MAIL_PORT` | `587` | Porta SMTP |
| `MAIL_USERNAME` | — | Usuário SMTP |
| `MAIL_PASSWORD` | — | Senha SMTP |
| `MAIL_FROM` | `noreply@rootscertificate.com` | Remetente dos alertas |

---

## API — Endpoints

### Autenticação

| Método | Rota | Descrição | Auth |
|---|---|---|---|
| `POST` | `/api/auth/login` | Login — retorna JWT | Não |

**Body login:**
```json
{ "email": "user@email.com", "password": "senha1234" }
```

**Response:**
```json
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "user_id": "uuid",
  "user_name": "João Silva",
  "role": "ADMIN"
}
```

---

### Usuários

| Método | Rota | Descrição | Role mínima |
|---|---|---|---|
| `POST` | `/api/users/register` | Auto-registro com aceite LGPD | Público |
| `POST` | `/api/users` | Criar usuário com role específica | ADMIN |

**Body:**
```json
{
  "name": "João Silva",
  "email": "joao@navio.com",
  "password": "senha1234",
  "role": "EDITOR",
  "consent_accepted": true
}
```

> Auto-registro sempre cria conta com role `VIEWER`, independente do campo `role`.

---

### Equipamentos

| Método | Rota | Descrição | Role mínima |
|---|---|---|---|
| `GET` | `/api/equipments` | Listar (filtro por categoria e localização) | VIEWER |
| `POST` | `/api/equipments` | Cadastrar equipamento | EDITOR |

**Query params GET:**
```
/api/equipments?category=SAFETY&location=Maquinas
```

**Body POST:**
```json
{
  "name": "Extintor CO2",
  "serial_number": "EXT-001",
  "manufacturer": "Kidde",
  "location_onboard": "Casa de Máquinas",
  "category": "SAFETY"
}
```

**Categorias disponíveis:** `SAFETY` · `NAVIGATION` · `CLASSIFICATION` · `OTHER`

---

### Health check

```
GET /health
→ { "status": "ok", "service": "RootsCertificate" }
```

---

## Controle de Acesso (Roles)

| Ação | VIEWER | EDITOR | ADMIN |
|---|:---:|:---:|:---:|
| Visualizar equipamentos | ✅ | ✅ | ✅ |
| Cadastrar equipamentos | ❌ | ✅ | ✅ |
| Upload de certificados | ❌ | ✅ | ✅ |
| Criar usuários | ❌ | ❌ | ✅ |
| Alterar roles | ❌ | ❌ | ✅ |
| Receber alertas de e-mail | ❌ | ✅ | ✅ |

---

## LGPD

O sistema implementa os seguintes requisitos da Lei Geral de Proteção de Dados:

| Requisito | Implementação |
|---|---|
| **Consentimento** | Campo `consent_accepted` obrigatório no cadastro; data registrada em `consent_accepted_at` |
| **Minimização de dados** | Apenas nome, e-mail e cargo são coletados do usuário |
| **Audit Trail** | Toda ação sensível (login, criação, edição, upload) gera registro em `audit_logs` com user_id, ação, IP e timestamp |
| **Senhas** | Nunca armazenadas em texto puro — bcrypt com salt |
| **Direito ao esquecimento** | *(Fase 4)* Anonimização de dados pessoais via `DELETE /api/users/me` |
| **Portabilidade** | *(Fase 4)* Exportação dos dados em JSON via `GET /api/users/me/export` |
| **Segurança em trânsito** | HTTPS obrigatório em produção; JWT com expiração |

---

## Testes

```bash
cd backend
pytest                        # Todos os testes
pytest -v                     # Com detalhes
pytest tests/test_create_user.py  # Arquivo específico
pytest --cov=src              # Com cobertura
```

Os testes usam **SQLite in-memory** — sem dependência de banco externo.

**Casos cobertos:**
- `test_create_user.py` — sucesso, sem consentimento LGPD, e-mail duplicado
- `test_create_equipment.py` — sucesso, filtro por categoria
- `test_authenticate_user.py` — sucesso, senha errada

---

## Fases de Desenvolvimento

### ✅ Fase 1 — Fundação (implementada)
- [x] Estrutura Clean Architecture
- [x] Docker Compose (PostgreSQL + backend + frontend)
- [x] Entidades do domínio (User, Equipment, Certificate, AuditLog)
- [x] `CreateUser` com validação LGPD
- [x] `AuthenticateUser` com JWT
- [x] `CreateEquipment`
- [x] `ListEquipments` com filtros
- [x] Controle de roles (ADMIN / EDITOR / VIEWER)
- [x] Audit log automático
- [x] Frontend: Login, Dashboard, Equipamentos (PWA)
- [x] Testes unitários com banco real

### 🔲 Fase 2 — Certificados
- [ ] `UploadCertificate` — PDF → diretório fixo + banco
- [ ] `ListCertificates` — por equipamento + status de vencimento
- [ ] `GetExpiringCertificates` — 30 / 60 / 90 dias

### 🔲 Fase 3 — Alertas
- [ ] `SendExpiryAlerts` — job APScheduler + e-mail
- [ ] `DashboardSummary` — contagem por status (válido / vencendo / vencido)

### 🔲 Fase 4 — LGPD e Controle
- [ ] `DeleteUserAccount` — anonimização (não deleção física)
- [ ] `ExportUserData` — portabilidade JSON
- [ ] Middleware de audit log global

---

## Decisões de Arquitetura

| # | Decisão | Alternativas | Motivo |
|---|---|---|---|
| D1 | Python + FastAPI | Django, NestJS | Leve, tipado, async nativo, fácil manutenção |
| D2 | React + TypeScript | Vue, SvelteKit | Ecossistema maior, PWA maduro |
| D3 | SQLite offline + PostgreSQL produção | Só PostgreSQL | Offline real sem depender de rede |
| D4 | Diretório fixo para PDFs | S3, binário no banco | Simples, auditável pelo SO, portável |
| D5 | Clean Architecture | MVC, Hexagonal | Isola domínio, facilita testes, troca de banco sem impacto |
| D6 | JWT stateless | Sessions + Redis | Funciona offline, sem estado no servidor |

---

## Contribuindo

1. Leia `brainstorming.md` para entender o contexto completo
2. Siga a Clean Architecture — domínio nunca importa infraestrutura
3. Todo caso de uso novo deve ter teste unitário
4. Toda ação sensível deve registrar `AuditLog`
5. Nunca salve PDF no banco — use o diretório fixo

---

*Sistema desenvolvido para uso a bordo de embarcações — opera offline e sincroniza quando há conectividade.*
