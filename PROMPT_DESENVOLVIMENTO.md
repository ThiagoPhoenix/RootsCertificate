# Prompt de Início de Desenvolvimento — RootsCertificate

---

## Contexto do Projeto

Você vai desenvolver o **RootsCertificate**, um sistema de controle de certificados de equipamentos náuticos. O sistema é usado por oficiais de náutica a bordo de embarcações para gerenciar vencimentos e armazenar PDFs de certificados de equipamentos.

Todo o brainstorming e as decisões de design estão documentados em `brainstorming.md`. Leia esse arquivo antes de qualquer ação.

---

## Stack Definida

- **Backend:** Python 3.12 + FastAPI + SQLAlchemy 2.0
- **Frontend:** React 18 + TypeScript + Vite
- **Banco (produção):** PostgreSQL 16
- **Banco (offline):** SQLite
- **Autenticação:** JWT (python-jose) + bcrypt (passlib)
- **E-mail:** FastAPI-Mail
- **Validação:** Pydantic v2
- **Testes:** Pytest (backend) + Vitest (frontend)
- **Containerização:** Docker + Docker Compose

---

## Arquitetura

**Clean Architecture** com 4 camadas:

1. `domain/` — entidades puras e interfaces de repositório (zero dependências externas)
2. `application/` — casos de uso e serviços de aplicação
3. `infrastructure/` — implementações concretas (PostgreSQL, SQLite, sistema de arquivos, e-mail)
4. `presentation/` — rotas FastAPI, schemas Pydantic, middlewares

**Regra de dependência:** camadas internas nunca importam camadas externas.

---

## Entidades Principais

### Equipment (Equipamento)
- `id` (UUID)
- `name` (str)
- `serial_number` (str)
- `manufacturer` (str)
- `location_onboard` (str) — localização a bordo
- `category` (enum: SAFETY, NAVIGATION, CLASSIFICATION, OTHER)
- `created_at`, `updated_at`

### Certificate (Certificado)
- `id` (UUID)
- `equipment_id` (FK → Equipment)
- `title` (str)
- `issuer` (str) — entidade emissora
- `issued_at` (date)
- `expires_at` (date)
- `file_path` (str) — caminho no diretório fixo
- `uploaded_by` (FK → User)
- `created_at`

### User (Usuário)
- `id` (UUID)
- `name` (str)
- `email` (str, único)
- `hashed_password` (str)
- `role` (enum: ADMIN, EDITOR, VIEWER)
- `consent_accepted_at` (datetime) — LGPD
- `is_active` (bool)
- `created_at`

### AuditLog (Log de Auditoria — LGPD)
- `id` (UUID)
- `user_id` (FK → User)
- `action` (str) — ex: "certificate.upload", "equipment.edit"
- `target_id` (UUID)
- `target_type` (str)
- `timestamp` (datetime)
- `ip_address` (str)

---

## Casos de Uso a Implementar (por ordem de prioridade)

### Fase 1 — Fundação
1. `CreateUser` — cadastro com aceite de termo LGPD
2. `AuthenticateUser` — login, retorna JWT
3. `CreateEquipment` — cadastrar equipamento com ficha completa
4. `ListEquipments` — listar com filtros por categoria e localização

### Fase 2 — Certificados
5. `UploadCertificate` — upload de PDF + salvar no diretório fixo + registrar no banco
6. `ListCertificates` — por equipamento, com status de vencimento
7. `GetExpiringCertificates` — certificados que vencem em 30/60/90 dias

### Fase 3 — Alertas
8. `SendExpiryAlerts` — job agendado (APScheduler) que envia e-mail para usuários ADMIN e EDITOR
9. `DashboardSummary` — contagem de certificados por status (válido, vencendo, vencido)

### Fase 4 — LGPD e Controle
10. `DeleteUserAccount` — anonimização de dados pessoais (não deleção física)
11. `ExportUserData` — exportar dados do usuário em JSON (direito de portabilidade)
12. `AuditLog` — registro automático de toda ação sensível via middleware

---

## Estrutura de Diretórios a Criar

```
RootsCertificate/
├── backend/
│   ├── src/
│   │   ├── domain/
│   │   │   ├── entities/
│   │   │   └── repositories/
│   │   ├── application/
│   │   │   ├── use_cases/
│   │   │   └── services/
│   │   ├── infrastructure/
│   │   │   ├── database/
│   │   │   │   ├── postgres/
│   │   │   │   └── sqlite/
│   │   │   ├── storage/
│   │   │   ├── email/
│   │   │   └── repositories/
│   │   └── presentation/
│   │       ├── api/
│   │       ├── schemas/
│   │       └── middlewares/
│   ├── tests/
│   ├── alembic/           # Migrations
│   ├── pyproject.toml
│   └── Dockerfile
│
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   ├── components/
│   │   ├── services/      # Chamadas de API
│   │   ├── hooks/
│   │   └── types/
│   ├── package.json
│   └── Dockerfile
│
├── data/
│   └── certificates/      # Diretório fixo de PDFs
│
├── docker-compose.yml
├── brainstorming.md
└── PROMPT_DESENVOLVIMENTO.md
```

---

## Regras Inegociáveis

1. **Clean Architecture:** domínio nunca importa infraestrutura. Use injeção de dependência.
2. **LGPD:** toda ação que acessa dado pessoal deve registrar AuditLog. Senhas sempre com bcrypt. Consentimento obrigatório no cadastro.
3. **Diretório fixo de PDFs:** estrutura `data/certificates/{ano}/{equipment_id}/{uuid}_{filename}.pdf`. Nunca salvar PDF no banco.
4. **Offline-first:** o frontend deve funcionar como PWA. O backend deve suportar SQLite localmente com sync para PostgreSQL.
5. **Permissões:** toda rota protegida verifica role. VIEWER nunca pode escrever.
6. **Testes:** todo caso de uso deve ter teste unitário. Repositórios testados com banco real (não mock).

---

## Por onde começar

1. Leia `brainstorming.md` para entender o contexto completo
2. Crie a estrutura de diretórios acima
3. Configure `docker-compose.yml` com PostgreSQL + backend + frontend
4. Implemente as entidades do domínio (Fase 1)
5. Implemente os casos de uso da Fase 1 com testes
6. Suba as rotas FastAPI correspondentes
7. Avance pelas fases em ordem

**Não implemente fases futuras antecipadamente. YAGNI.**
