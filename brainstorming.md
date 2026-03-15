# Brainstorming — Sistema de Controle de Certificados Náuticos

**Data:** 2026-03-15
**Responsável:** Oficial de Náutica
**Status:** ✅ Design validado — pronto para implementação

---

## Respostas do Levantamento

| # | Pergunta | Resposta |
|---|----------|----------|
| 1 | Natureza dos certificados | **D** — Múltiplos tipos: segurança, calibração/instrumentos, conformidade/classe |
| 2 | Usuários do sistema | **B** — Você e outros oficiais do mesmo navio |
| 3 | Formato dos documentos | **A** — PDFs digitais |
| 4 | Ação crítica além do armazenamento | **A** — Alertar sobre vencimentos próximos |
| 5 | Canal de entrega dos alertas | **C** — Painel (dashboard) + e-mail automático |
| 6 | Ambiente de operação | **C** — Híbrido: offline no navio + sincroniza com internet |
| 7 | Escala inicial de equipamentos | **A** — Até 50 equipamentos |
| 8 | Associação a ficha de equipamento | **A** — Cada certificado vinculado a equipamento com ficha cadastral |
| 9 | Controle de permissões | **C** — Hierarquia: admin, editor, visualizador |
| 10 | Integrações externas | **A** — Nenhuma — sistema totalmente independente |

---

## 🔒 Understanding Lock (Confirmado)

### O que está sendo construído
Sistema web híbrido de gestão de certificados de equipamentos náuticos, com operação offline a bordo e sincronização quando há internet.

### Por que existe
Controlar vencimentos e organizar certificados de múltiplos tipos de equipamentos a bordo, evitando não-conformidades operacionais e de segurança.

### Para quem
Oficiais do mesmo navio, com hierarquia de acesso (admin / editor / visualizador).

### Restrições e características-chave
- PDFs como formato de entrada
- Cada certificado vinculado a uma ficha de equipamento (nome, nº série, fabricante, localização)
- Alertas de vencimento via painel + e-mail (30/60/90 dias)
- Até ~50 equipamentos no escopo inicial
- Sem integração externa — sistema totalmente autônomo
- Conformidade com LGPD

### Não-objetivos explícitos
- Sem integração com ERP/SAP ou sistemas do armador
- Sem controle de múltiplos navios no escopo inicial
- Sem histórico de versões de certificados

---

## Premissas Assumidas

| ID | Premissa |
|----|----------|
| P1 | E-mails de alerta enviados para endereços cadastrados por usuário |
| P2 | Modo offline armazena dados localmente (SQLite) e sincroniza com PostgreSQL na nuvem |
| P3 | Escopo inicial = 1 navio; estrutura preparada para escalar para frota |
| P4 | LGPD se aplica aos dados pessoais dos usuários (nome, e-mail, cargo) |

---

## 🏗️ Decisões de Arquitetura

### Stack Tecnológica

| Camada | Tecnologia | Justificativa |
|--------|-----------|---------------|
| Backend | **Python + FastAPI** | Fácil manutenção, tipagem, async nativo, grande ecossistema |
| Frontend | **React + TypeScript** | Componentização, PWA (offline), amplamente mantido |
| Banco (produção) | **PostgreSQL** | Robusto, suporte a JSONB, auditoria, confiável |
| Banco (offline) | **SQLite** | Leve, sem servidor, sincroniza via API |
| Armazenamento PDFs | **Sistema de arquivos local + diretório fixo** | `/data/certificates/{ano}/{equipamento}/` |
| Autenticação | **JWT + bcrypt** | Stateless, seguro, padrão de mercado |
| E-mail | **SMTP (smtplib / FastAPI-Mail)** | Independente, sem dependência de terceiros |

### Arquitetura Limpa (Clean Architecture)

```
src/
├── domain/               # Entidades e regras de negócio puras
│   ├── entities/
│   │   ├── equipment.py
│   │   ├── certificate.py
│   │   └── user.py
│   └── repositories/     # Interfaces (contratos)
│       ├── equipment_repository.py
│       └── certificate_repository.py
│
├── application/          # Casos de uso
│   ├── use_cases/
│   │   ├── create_equipment.py
│   │   ├── upload_certificate.py
│   │   ├── list_expiring_certificates.py
│   │   └── send_expiry_alerts.py
│   └── services/
│       └── alert_service.py
│
├── infrastructure/       # Implementações concretas
│   ├── database/
│   │   ├── postgres/
│   │   └── sqlite/
│   ├── storage/          # Diretório fixo de certificados
│   ├── email/
│   └── repositories/     # Implementações dos contratos
│
└── presentation/         # API FastAPI (controllers/routes)
    ├── api/
    │   ├── equipment.py
    │   ├── certificates.py
    │   ├── users.py
    │   └── alerts.py
    └── schemas/          # Pydantic DTOs
```

### LGPD — Pontos de Conformidade

| Requisito | Implementação |
|-----------|--------------|
| Minimização de dados | Coletar apenas nome, e-mail, cargo do usuário |
| Consentimento | Termo de uso aceito no primeiro acesso (registrado em banco) |
| Direito ao esquecimento | Endpoint de exclusão de conta com anonimização |
| Logs de acesso | Audit trail de quem acessou/editou cada certificado |
| Segurança | Senhas com bcrypt, dados em trânsito via HTTPS, JWT com expiração |
| Transparência | Política de privacidade exibida no sistema |

### Estrutura de Diretório Fixo para Certificados

```
/data/
└── certificates/
    ├── {ano}/
    │   └── {equipment_id}/
    │       └── {uuid}_{nome_original}.pdf
    └── temp/             # Upload temporário antes de validar
```

---

## 📋 Decision Log

| # | Decisão | Alternativas Consideradas | Motivo da Escolha |
|---|---------|--------------------------|-------------------|
| D1 | Python + FastAPI no backend | Django, Node.js/NestJS | FastAPI é mais leve, tipado, fácil de manter; Django traz overhead desnecessário para API |
| D2 | React + TypeScript no frontend | Vue.js, SvelteKit | Maior ecossistema, PWA maduro, TypeScript garante manutenibilidade |
| D3 | SQLite para offline + PostgreSQL para produção | Somente PostgreSQL com modo degradado | Offline real sem depender de conectividade; sync controlado pela aplicação |
| D4 | Diretório fixo para PDFs | S3/MinIO, banco de dados binário | Simples, sem dependência de cloud, auditável pelo SO, portável |
| D5 | Clean Architecture | MVC simples, Hexagonal | Isola regras de negócio, facilita testes, permite trocar banco/storage sem impacto |
| D6 | JWT stateless | Sessions com Redis | Funciona offline, sem estado no servidor, adequado ao contexto náutico |
