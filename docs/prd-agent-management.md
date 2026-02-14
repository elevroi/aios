# PRD: Agent Management Platform

**Produto:** CompletePay - Agent Management
**Autor:** Morgan (PM Agent)
**Data:** 2026-02-14
**Status:** Draft v2.0 (Architecture Reviewed)
**Tipo:** Brownfield Enhancement (New Feature Addition)

---

## Change Log

| Change | Date | Version | Description | Author |
|--------|------|---------|-------------|--------|
| Criacao inicial | 2026-02-14 | 1.0 | PRD inicial completo | Morgan (PM) |
| Architecture Review | 2026-02-14 | 2.0 | Incorpora mudancas da Aria (data model, indexes, RLS, tools isolation), pricing revisado com dados do Alex (WhatsApp research) | Morgan (PM) |

---

## 1. Intro Project Analysis and Context

### 1.1 Existing Project Overview

**Analysis Source:** IDE-based fresh analysis + Agno Agent Architecture doc (`docs/architecture/agno-agent-architecture.md`)

**Current Project State:**
O CompletePay e uma plataforma fintech/pagamentos que esta adicionando capacidades de IA via Agno Framework. A arquitetura de agentes backend ja foi proposta pela Aria (Architect) com agentes especializados (Payment, Support, Fraud, Analytics). O que falta e a **camada de gestao self-service** onde clientes criam, configuram e gerenciam seus proprios agentes de atendimento.

### 1.2 Enhancement Scope

- **Type:** New Feature Addition + Integration with New Systems
- **Impact:** Significant (nova vertical de produto)

### 1.3 Goals

- Permitir que clientes criem agentes de IA para seus negocios sem conhecimento tecnico
- Oferecer templates pre-configurados por categoria (atendimento, triagem, onboarding, suporte, conteudo)
- Suportar deployment multi-canal (chat widget, WhatsApp, email)
- Gerar receita recorrente via modelo SaaS (agentes como feature premium)
- Reduzir custo de suporte dos clientes CompletePay com automacao inteligente

### 1.4 Background Context

Clientes do CompletePay lidam com volume crescente de interacoes: atendimento pre-venda, triagem de solicitacoes, onboarding de novos clientes, suporte pos-venda e producao de conteudo. A maioria nao tem equipe tecnica para implementar chatbots. Uma plataforma visual self-service que abstrai a complexidade do Agno Framework resolve essa dor, posicionando o CompletePay como plataforma all-in-one (pagamentos + IA).

---

## 2. Requirements

### 2.1 Functional Requirements

**FR1:** O sistema deve permitir criar um novo agente selecionando uma categoria pre-definida (atendimento, triagem, onboarding, suporte, conteudo) ou criando um agente custom.

**FR2:** Cada agente deve ser configuravel com: nome, avatar, tom de voz (formal/casual/tecnico), idioma, instrucoes de comportamento, e knowledge base (upload de documentos).

**FR3:** O sistema deve oferecer templates prontos por categoria, com instrucoes, tools e knowledge base pre-configurados, prontos para usar com personalizacao minima.

**FR4:** O sistema deve permitir conectar agentes a multiplos canais: chat widget (embed no site do cliente), WhatsApp Business API, e email.

**FR5:** O dashboard deve exibir metricas por agente: total de conversas, taxa de resolucao, tempo medio de resposta, satisfacao (CSAT), e custo estimado de tokens.

**FR6:** O sistema deve permitir testar o agente em um sandbox antes de publicar (modo preview/playground).

**FR7:** O sistema deve permitir pausar, ativar, duplicar e excluir agentes.

**FR8:** O sistema deve suportar escalacao automatica para humano (handoff) quando o agente nao consegue resolver, com regras configuraveis.

**FR9:** O sistema deve permitir upload de documentos (PDF, TXT, MD, CSV) para a knowledge base do agente, com processamento automatico (chunking + embedding).

**FR10:** O sistema deve manter historico de conversas por agente, pesquisavel e filtravel.

**FR11:** O sistema deve permitir configurar guardrails por agente: topicos proibidos, limites de escopo, respostas obrigatorias para determinados triggers.

**FR12:** O sistema deve suportar multi-tenancy: cada cliente ve apenas seus agentes, dados isolados por organization.

### 2.2 Non-Functional Requirements

**NFR1:** Latencia de resposta do agente deve ser < 3s para 95% das interacoes (P95).

**NFR2:** O sistema deve suportar ate 100 agentes ativos por tenant no plano Enterprise.

**NFR3:** Knowledge base deve suportar ate 50MB de documentos por agente (plano Pro).

**NFR4:** Disponibilidade de 99.5% para os agentes em producao.

**NFR5:** Dados de cada tenant devem ser completamente isolados (RLS no Supabase).

**NFR6:** Interface deve ser responsiva (desktop-first, mas funcional em tablet).

**NFR7:** Conformidade com LGPD: dados pessoais em conversas devem ser anonimizaveis sob demanda.

**NFR8:** Rate limiting por tenant para prevenir abuso de API LLM (token budget configuravel).

### 2.3 Compatibility Requirements

**CR1:** Integrar com a arquitetura Agno Framework ja proposta sem alteracao dos agentes backend existentes (Payment, Support, Fraud, Analytics).

**CR2:** Utilizar PostgreSQL/Supabase como unica fonte de dados, compartilhando a infra existente.

**CR3:** Manter consistencia visual com o design system existente do CompletePay (shadcn/ui + Tailwind).

**CR4:** API REST deve seguir os padroes ja estabelecidos no backend CompletePay (FastAPI).

---

## 3. User Interface Enhancement Goals

### 3.1 Novas Telas e Views

| # | Tela | Descricao | Prioridade |
|---|------|-----------|------------|
| 1 | **Agent List** | Dashboard com todos os agentes do tenant, status, metricas resumidas | P0 |
| 2 | **Agent Creator** | Wizard de criacao com selecao de categoria + template | P0 |
| 3 | **Agent Editor** | Configuracao completa do agente (instrucoes, knowledge, canais, guardrails) | P0 |
| 4 | **Agent Playground** | Sandbox para testar o agente antes de publicar | P0 |
| 5 | **Conversations** | Historico de conversas do agente, com filtros e busca | P1 |
| 6 | **Analytics** | Metricas detalhadas por agente (conversas, resolucao, CSAT, custo) | P1 |
| 7 | **Knowledge Base Manager** | Upload, listagem e gestao de documentos do agente | P0 |
| 8 | **Channel Config** | Configuracao de canais (widget embed code, WhatsApp connect, email setup) | P1 |
| 9 | **Handoff Rules** | Regras de escalacao para humano | P2 |

### 3.2 UI Consistency

- Utilizar componentes shadcn/ui existentes
- Seguir tokens de design (cores, espacamento, tipografia) ja definidos
- Navegacao: nova secao "Agentes" no sidebar principal do dashboard
- Responsivo desktop-first

### 3.3 Fluxo Principal do Usuario

```
Dashboard → [+ Novo Agente] → Seleciona Categoria → Escolhe Template
→ Personaliza (nome, tom, instrucoes) → Upload Knowledge Base
→ Testa no Playground → Configura Canal → Publica
```

---

## 4. Technical Constraints and Integration

### 4.1 Tech Stack

**Frontend:** Next.js 16+, React, TypeScript, Tailwind CSS, shadcn/ui, Zustand
**Backend:** FastAPI (Python) + Agno Framework v2.5.x
**Database:** PostgreSQL via Supabase (RLS para multi-tenancy)
**Vector Store:** PgVector (extensao PostgreSQL, para RAG)
**Cache:** Redis (sessoes de agentes, rate limiting)
**LLM:** Anthropic Claude Sonnet 4.5 (primario), GPT-4.1-mini (fallback)
**File Storage:** Supabase Storage (documentos da knowledge base)
**Channels:** Chat widget (JS embed), WhatsApp Business API, SMTP/IMAP

### 4.2 Integration Approach

**Database:**
- Novas tabelas: `agents`, `agent_configs`, `agent_knowledge_docs`, `agent_conversations`, `agent_messages`, `agent_channels`, `agent_metrics`
- RLS policies por `organization_id` em todas as tabelas
- PgVector para embeddings dos documentos da knowledge base

**API:**
- Novos endpoints REST em `/api/v1/agents/*`
- WebSocket para chat em tempo real (`/ws/agent/{agent_id}/chat`)
- Webhook receiver para WhatsApp Business API

**Frontend:**
- Nova rota `/dashboard/agents` com sub-rotas
- Zustand store para estado de agentes
- React Query para cache de dados server-side

**Agno Integration:**
- Factory pattern para criar agentes dinamicamente a partir de configs do banco
- Cada agente e instanciado on-demand com as configs do tenant
- Knowledge base carregada do PgVector por agent_id

### 4.3 Architecture: Agent Lifecycle

```
[Tenant cria agente via UI]
        |
        v
[Config salva no Supabase]  →  agents + agent_configs tables
        |
        v
[Upload docs KB]  →  Supabase Storage → chunking → PgVector embeddings
        |
        v
[Playground test]  →  Agno Agent instanciado temporariamente
        |
        v
[Publish]  →  Agent status = 'active'
        |
        v
[Incoming message (chat/whatsapp/email)]
        |
        v
[API recebe]  →  Carrega config do agent  →  Instancia Agno Agent
        |
        v
[Agent processa]  →  Memory + KB + Tools  →  Responde
        |
        v
[Metrics atualizadas]  →  agent_metrics table
```

### 4.4 Data Model (Core Tables)

> **v2.0:** Schema revisado pela Aria (Architect). Mudancas: `organization_id` em todas as tabelas para RLS sem JOIN, soft-delete, CHECK constraints, novos campos para Agno integration, tabela de embeddings, tabela de templates, tabela de API keys, tabela de audit log. Ver review completo em `docs/architecture/agent-management-architecture-review.md`.

```sql
-- ============================================================
-- EXTENSIONS
-- ============================================================
CREATE EXTENSION IF NOT EXISTS vector;

-- ============================================================
-- HELPER FUNCTION (RLS)
-- ============================================================
CREATE OR REPLACE FUNCTION auth.organization_id()
RETURNS UUID AS $$
  SELECT (current_setting('request.jwt.claims', true)::jsonb ->> 'organization_id')::UUID;
$$ LANGUAGE sql STABLE;

-- IMPORTANTE: organization_id no JWT DEVE vir de app_metadata (seguro),
-- NUNCA de user_metadata (editavel pelo usuario final).

-- ============================================================
-- CORE TABLES
-- ============================================================

-- Agentes criados pelos clientes
CREATE TABLE agents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id),
    created_by UUID NOT NULL REFERENCES auth.users(id),
    name VARCHAR(100) NOT NULL,
    slug VARCHAR(100) NOT NULL,
    category VARCHAR(50) NOT NULL CHECK (category IN ('atendimento', 'triagem', 'onboarding', 'suporte', 'conteudo', 'custom')),
    template_id VARCHAR(100), -- Template que originou o agente
    status VARCHAR(20) DEFAULT 'draft' CHECK (status IN ('draft', 'active', 'paused', 'archived')),
    avatar_url TEXT,
    version INT DEFAULT 1,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    deleted_at TIMESTAMPTZ, -- Soft-delete (nunca deletar agentes com historico)
    UNIQUE(organization_id, slug)
);

-- Configuracoes do agente
CREATE TABLE agent_configs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id),
    agent_id UUID NOT NULL REFERENCES agents(id) ON DELETE CASCADE,
    tone VARCHAR(30) DEFAULT 'professional' CHECK (tone IN ('formal', 'casual', 'professional', 'technical')),
    language VARCHAR(10) DEFAULT 'pt-BR',
    system_prompt TEXT, -- Prompt de sistema completo
    instructions TEXT[], -- Array de instrucoes adicionais
    greeting_message TEXT,
    fallback_message TEXT,
    max_turns INT DEFAULT 20,
    model_strategy VARCHAR(20) DEFAULT 'quality' CHECK (model_strategy IN ('quality', 'speed', 'cost')),
    temperature FLOAT DEFAULT 0.7,
    enabled_tools TEXT[] DEFAULT '{}', -- Tool IDs habilitados (do TENANT_TOOLS_REGISTRY)
    tools_config JSONB DEFAULT '{}', -- Config especifica por tool
    guardrails JSONB DEFAULT '{}', -- Schema: { prohibited_topics: [], mandatory_responses: [{trigger, response_hint}] }
    handoff_rules JSONB DEFAULT '{}', -- Schema: { enabled: bool, conditions: [{type, threshold, action}] }
    token_budget_daily INT DEFAULT 100000,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Templates pre-configurados (sistema + custom por tenant)
CREATE TABLE agent_templates (
    id VARCHAR(100) PRIMARY KEY, -- ex: 'atendente-virtual'
    organization_id UUID REFERENCES organizations(id), -- NULL = template sistema
    category VARCHAR(50) NOT NULL CHECK (category IN ('atendimento', 'triagem', 'onboarding', 'suporte', 'conteudo', 'custom')),
    name VARCHAR(100) NOT NULL,
    description TEXT,
    icon VARCHAR(50),
    config_defaults JSONB NOT NULL, -- Defaults de agent_configs
    is_system BOOLEAN DEFAULT false,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Documentos da Knowledge Base
CREATE TABLE agent_knowledge_docs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id),
    agent_id UUID NOT NULL REFERENCES agents(id) ON DELETE CASCADE,
    filename VARCHAR(255) NOT NULL,
    file_type VARCHAR(20) NOT NULL CHECK (file_type IN ('pdf', 'txt', 'md', 'csv')),
    file_size_bytes BIGINT NOT NULL,
    storage_path TEXT NOT NULL,
    chunk_count INT DEFAULT 0,
    embedding_model VARCHAR(50) DEFAULT 'text-embedding-3-small',
    status VARCHAR(20) DEFAULT 'processing' CHECK (status IN ('processing', 'ready', 'error')),
    error_message TEXT, -- Motivo do erro quando status = 'error'
    metadata JSONB DEFAULT '{}', -- Metadata extraida do documento
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Embeddings da Knowledge Base (PgVector)
CREATE TABLE agent_kb_embeddings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL,
    agent_id UUID NOT NULL REFERENCES agents(id) ON DELETE CASCADE,
    doc_id UUID NOT NULL REFERENCES agent_knowledge_docs(id) ON DELETE CASCADE,
    chunk_index INT NOT NULL,
    content TEXT NOT NULL,
    embedding vector(1536), -- Dimensao do text-embedding-3-small
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Canais conectados
CREATE TABLE agent_channels (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id),
    agent_id UUID NOT NULL REFERENCES agents(id) ON DELETE CASCADE,
    channel_type VARCHAR(30) NOT NULL CHECK (channel_type IN ('chat_widget', 'whatsapp', 'email')),
    config JSONB NOT NULL DEFAULT '{}',
    is_active BOOLEAN DEFAULT false,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(agent_id, channel_type) -- Um agente nao pode ter 2 configs do mesmo canal
);

-- API Keys para autenticacao de canais (chat widget, webhooks)
CREATE TABLE agent_api_keys (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id),
    agent_id UUID NOT NULL REFERENCES agents(id) ON DELETE CASCADE,
    key_hash VARCHAR(64) NOT NULL, -- SHA-256 da key (nunca armazenar plaintext)
    key_prefix VARCHAR(10) NOT NULL, -- Primeiros caracteres para identificacao (ex: 'cpay_ak_')
    scopes TEXT[] DEFAULT '{chat}', -- Permissoes: 'chat', 'webhook', 'admin'
    rate_limit_per_minute INT DEFAULT 60,
    is_active BOOLEAN DEFAULT true,
    last_used_at TIMESTAMPTZ,
    expires_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Conversas
CREATE TABLE agent_conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id),
    agent_id UUID NOT NULL REFERENCES agents(id),
    session_id VARCHAR(100), -- Mapeia com session do Agno Framework
    channel_type VARCHAR(30) NOT NULL,
    external_user_id VARCHAR(255),
    external_user_name VARCHAR(255),
    external_user_metadata JSONB DEFAULT '{}',
    status VARCHAR(20) DEFAULT 'active' CHECK (status IN ('active', 'resolved', 'escalated', 'expired')),
    is_sandbox BOOLEAN DEFAULT false, -- true = conversa de playground (nao conta para metricas)
    started_at TIMESTAMPTZ DEFAULT NOW(),
    ended_at TIMESTAMPTZ,
    total_messages INT DEFAULT 0,
    total_tokens INT DEFAULT 0,
    csat_score INT CHECK (csat_score BETWEEN 1 AND 5),
    metadata JSONB DEFAULT '{}'
);

-- Mensagens (particionada por created_at para performance)
CREATE TABLE agent_messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID NOT NULL REFERENCES agent_conversations(id),
    role VARCHAR(20) NOT NULL CHECK (role IN ('user', 'assistant', 'system')),
    content TEXT NOT NULL,
    tokens_used INT DEFAULT 0,
    response_time_ms INT, -- Latencia por mensagem
    model_used VARCHAR(50), -- Qual modelo gerou a resposta
    metadata JSONB DEFAULT '{}', -- Sources da KB, guardrails ativados, tool calls
    created_at TIMESTAMPTZ DEFAULT NOW()
) PARTITION BY RANGE (created_at);

-- Particoes mensais (criar via pg_cron ou migration)
CREATE TABLE agent_messages_2026_02 PARTITION OF agent_messages
    FOR VALUES FROM ('2026-02-01') TO ('2026-03-01');
CREATE TABLE agent_messages_2026_03 PARTITION OF agent_messages
    FOR VALUES FROM ('2026-03-01') TO ('2026-04-01');

-- Metricas agregadas (populada por pg_cron, nao por triggers)
CREATE TABLE agent_metrics_daily (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id),
    agent_id UUID NOT NULL REFERENCES agents(id),
    channel_type VARCHAR(30), -- Metricas por canal (NULL = total)
    date DATE NOT NULL,
    total_conversations INT DEFAULT 0,
    resolved_conversations INT DEFAULT 0,
    escalated_conversations INT DEFAULT 0,
    avg_response_time_ms INT DEFAULT 0,
    avg_csat FLOAT,
    total_tokens_used BIGINT DEFAULT 0,
    estimated_cost_usd FLOAT DEFAULT 0,
    UNIQUE(agent_id, channel_type, date)
);

-- Audit log de mudancas em configs de agentes
CREATE TABLE agent_audit_log (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL,
    agent_id UUID NOT NULL REFERENCES agents(id),
    user_id UUID NOT NULL REFERENCES auth.users(id),
    action VARCHAR(50) NOT NULL, -- 'config_updated', 'status_changed', 'doc_uploaded', 'channel_connected'
    changes JSONB NOT NULL, -- { field: { old: ..., new: ... } }
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================================
-- INDEXES
-- ============================================================

-- agents
CREATE INDEX idx_agents_org ON agents(organization_id);
CREATE INDEX idx_agents_org_status ON agents(organization_id, status) WHERE deleted_at IS NULL;

-- agent_configs
CREATE INDEX idx_agent_configs_agent ON agent_configs(agent_id);
CREATE INDEX idx_agent_configs_org ON agent_configs(organization_id);

-- agent_knowledge_docs
CREATE INDEX idx_agent_kb_docs_agent ON agent_knowledge_docs(agent_id);
CREATE INDEX idx_agent_kb_docs_org ON agent_knowledge_docs(organization_id);
CREATE INDEX idx_agent_kb_docs_status ON agent_knowledge_docs(agent_id, status);

-- agent_kb_embeddings
CREATE INDEX idx_agent_kb_embeddings_agent ON agent_kb_embeddings(agent_id);
CREATE INDEX idx_agent_kb_embeddings_doc ON agent_kb_embeddings(doc_id);
CREATE INDEX idx_agent_kb_embeddings_vector ON agent_kb_embeddings
    USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);

-- agent_channels
CREATE INDEX idx_agent_channels_agent ON agent_channels(agent_id);
CREATE INDEX idx_agent_channels_org ON agent_channels(organization_id);

-- agent_api_keys
CREATE INDEX idx_agent_api_keys_hash ON agent_api_keys(key_hash) WHERE is_active = true;

-- agent_conversations (tabela mais acessada)
CREATE INDEX idx_agent_convos_agent ON agent_conversations(agent_id);
CREATE INDEX idx_agent_convos_org ON agent_conversations(organization_id);
CREATE INDEX idx_agent_convos_status ON agent_conversations(agent_id, status);
CREATE INDEX idx_agent_convos_started ON agent_conversations(started_at DESC);
CREATE INDEX idx_agent_convos_external_user ON agent_conversations(agent_id, external_user_id);

-- agent_messages (tabela com mais volume)
CREATE INDEX idx_agent_msgs_convo ON agent_messages(conversation_id);
CREATE INDEX idx_agent_msgs_created ON agent_messages(conversation_id, created_at);

-- agent_metrics_daily
CREATE INDEX idx_agent_metrics_org ON agent_metrics_daily(organization_id);
CREATE INDEX idx_agent_metrics_agent_date ON agent_metrics_daily(agent_id, date DESC);

-- agent_audit_log
CREATE INDEX idx_agent_audit_agent ON agent_audit_log(agent_id);
CREATE INDEX idx_agent_audit_org ON agent_audit_log(organization_id);

-- ============================================================
-- RLS POLICIES
-- ============================================================

ALTER TABLE agents ENABLE ROW LEVEL SECURITY;
ALTER TABLE agent_configs ENABLE ROW LEVEL SECURITY;
ALTER TABLE agent_templates ENABLE ROW LEVEL SECURITY;
ALTER TABLE agent_knowledge_docs ENABLE ROW LEVEL SECURITY;
ALTER TABLE agent_kb_embeddings ENABLE ROW LEVEL SECURITY;
ALTER TABLE agent_channels ENABLE ROW LEVEL SECURITY;
ALTER TABLE agent_api_keys ENABLE ROW LEVEL SECURITY;
ALTER TABLE agent_conversations ENABLE ROW LEVEL SECURITY;
ALTER TABLE agent_messages ENABLE ROW LEVEL SECURITY;
ALTER TABLE agent_metrics_daily ENABLE ROW LEVEL SECURITY;
ALTER TABLE agent_audit_log ENABLE ROW LEVEL SECURITY;

-- Pattern: cada tenant so ve seus dados
CREATE POLICY "tenant_isolation" ON agents FOR ALL
    USING (organization_id = auth.organization_id());
CREATE POLICY "tenant_isolation" ON agent_configs FOR ALL
    USING (organization_id = auth.organization_id());
CREATE POLICY "tenant_isolation_or_system" ON agent_templates FOR SELECT
    USING (organization_id = auth.organization_id() OR is_system = true);
CREATE POLICY "tenant_isolation" ON agent_knowledge_docs FOR ALL
    USING (organization_id = auth.organization_id());
CREATE POLICY "tenant_isolation" ON agent_kb_embeddings FOR ALL
    USING (organization_id = auth.organization_id());
CREATE POLICY "tenant_isolation" ON agent_channels FOR ALL
    USING (organization_id = auth.organization_id());
CREATE POLICY "tenant_isolation" ON agent_api_keys FOR ALL
    USING (organization_id = auth.organization_id());
CREATE POLICY "tenant_isolation" ON agent_conversations FOR ALL
    USING (organization_id = auth.organization_id());
-- agent_messages: RLS via conversation JOIN (ou denormalizar org_id)
CREATE POLICY "tenant_isolation" ON agent_metrics_daily FOR ALL
    USING (organization_id = auth.organization_id());
CREATE POLICY "tenant_isolation" ON agent_audit_log FOR SELECT
    USING (organization_id = auth.organization_id());
```

### 4.5 Agno Integration: TenantAgentFactory

> **v2.0:** Adicionado pela Aria. Define COMO instanciar agentes Agno a partir de configs do Supabase.

**Principio critico:** Agentes de tenant sao ISOLADOS dos agentes internos do CompletePay. `learning=True` esta DESABILITADO para agentes de tenant (risco de cross-tenant contamination). Apenas `update_memory_on_run=True` com `user_id` scoped por tenant.

```python
# src/agents/tenant_agent_factory.py

TENANT_TOOLS_REGISTRY = {
    'search_kb': TenantKBSearchTool,       # Busca na KB do agente
    'classify_intent': ClassifyIntentTool,  # Classificacao de intencao
    'route_to_department': RoutingTool,     # Roteamento para departamento
    'collect_form_data': FormCollectorTool, # Coleta de dados estruturados
    'create_ticket': TicketCreatorTool,     # Cria ticket (generico)
    'escalate_to_human': HandoffTool,       # Escalacao para humano
    'generate_content': ContentGenTool,     # Geracao de conteudo
    'classify_priority': PriorityTool,      # Classificacao de prioridade
    'check_onboarding_status': OnboardTool, # Status de onboarding
}

# NUNCA disponíveis para agentes de tenant:
RESTRICTED_TOOLS = [
    'process_payment', 'refund_payment', 'check_balance',
    'verify_identity', 'check_sanctions', 'audit_log',
]
```

**Caching:** Agentes instanciados sao cacheados em Redis com TTL de 5 minutos. Cache invalidado por evento quando config muda.

**Fluxo Next.js -> FastAPI -> Agno:**
```
Next.js (Client) --REST/WebSocket--> FastAPI --TenantAgentFactory--> Agno Agent
                                                                         |
                                                              AsyncPostgresDb + PgVector + LLM
```
O Next.js NAO chama Agno diretamente. FastAPI e o unico ponto de entrada.

### 4.6 WhatsApp Integration

> **v2.0:** Baseado na pesquisa do Alex. Ver `docs/research/whatsapp-business-api-research.md`.

**Decisoes:**
- **API:** WhatsApp Cloud API direta (On-Premises descontinuada out/2025)
- **Biblioteca:** PyWa 3.8+ (`pywa_async`) com suporte nativo FastAPI
- **BSP:** Sem intermediario no MVP (zero custo adicional)
- **Multi-tenancy:** 1 numero/WABA por tenant via Meta Embedded Signup
- **Roteamento:** Webhook unico, roteamento por `phone_number_id`

**Regra de 24h:** Respostas do agente dentro de 24h da mensagem do usuario sao GRATUITAS. Fora da janela, apenas template messages (cobradas).

**Restricao regulatoria (jan/2026):** Meta proibiu chatbots de proposito geral no WhatsApp. Nossos templates de atendimento, triagem, onboarding e suporte sao explicitamente permitidos. Template "Gerador de Conteudo" deve ser posicionado como ferramenta de negocio (FAQs, respostas padrao), NAO como assistente generico.

### 4.7 Risk Assessment

| Risco | Probabilidade | Impacto | Mitigacao |
|-------|---------------|---------|-----------|
| Custo de LLM por tenant excede budget | Alta | Alto | Token budget diario por agente, rate limiting, modelo cost-effective como fallback |
| Abuso de agentes (spam, conteudo proibido) | Media | Alto | Output guardrails, content moderation, terms of service |
| Latencia alta no multi-tenant | Media | Alto | Connection pooling (PgBouncer), Redis cache, instanciacao lazy + cache de agentes |
| Knowledge base muito grande impacta performance | Media | Medio | Limite de 50MB por agente, chunking otimizado, TTL no cache de embeddings |
| WhatsApp API rate limits | Media | Medio | Queue (Redis/Celery) com retry exponencial, rate limiting por canal |
| Vazamento de dados entre tenants | Baixa | Critico | RLS com `organization_id` em todas as tabelas, testes de isolamento, audit logging |
| Agent memory leak cross-tenant | Media | Critico | `learning=True` DESABILITADO para agentes de tenant. Apenas memory per-conversation |
| Embedding cost explosion (5GB docs Enterprise) | Alta | Alto | Cota de re-indexacao/mes, cache de embeddings, custo previsto no pricing |
| Concurrent agent instantiation (100+ simultaneos) | Media | Alto | Pool de agentes com LRU cache no Redis, pre-aquecimento de agentes ativos |
| Prompt injection via knowledge base | Media | Alto | Sanitizar conteudo dos documentos antes do chunking, content safety check |
| Rate limiting por LLM provider (Anthropic) | Media | Alto | Queue de requests LLM com prioridade por plano, circuit breaker com fallback GPT-4.1-mini |
| WhatsApp template "Gerador de Conteudo" viola policy Meta | Baixa | Medio | Restringir escopo ao dominio do negocio do tenant, nao posicionar como assistente generico |

---

## 5. Templates Pre-Configurados

### 5.1 Categorias e Templates

| Categoria | Template Name | Descricao | Tools Incluidas |
|-----------|--------------|-----------|-----------------|
| **Atendimento** | Atendente Virtual | Responde perguntas frequentes, direciona para setores | `search_kb`, `classify_intent`, `route_to_department` |
| **Triagem** | Classificador de Demandas | Classifica e prioriza solicitacoes, coleta dados iniciais | `classify_priority`, `collect_form_data`, `create_ticket` |
| **Onboarding** | Assistente de Onboarding | Guia novos clientes passo a passo pelo setup inicial | `check_onboarding_status`, `send_tutorial`, `schedule_call` |
| **Suporte** | Agente de Suporte Tecnico | Resolve problemas tecnicos com base na knowledge base | `search_kb`, `create_ticket`, `escalate_to_human`, `check_status` |
| **Conteudo** | Gerador de Conteudo | Cria textos, FAQs, respostas padrao com base no tom da marca | `generate_content`, `adapt_tone`, `suggest_topics` |

### 5.2 Template Structure (exemplo: Atendente Virtual)

```yaml
template:
  id: atendente-virtual
  category: atendimento
  name: Atendente Virtual
  description: Responde perguntas frequentes e direciona clientes para o setor correto
  icon: headset

  defaults:
    tone: professional
    language: pt-BR
    greeting: "Ola! Sou o assistente virtual da {{company_name}}. Como posso ajudar?"
    fallback: "Nao encontrei uma resposta para isso. Vou transferir voce para um atendente humano."
    max_turns: 15
    model_strategy: speed
    temperature: 0.5

  instructions:
    - "Voce e o atendente virtual da {{company_name}}."
    - "Responda de forma clara e objetiva."
    - "Se nao souber a resposta, consulte a knowledge base antes de escalar."
    - "Nunca invente informacoes sobre produtos, precos ou politicas."
    - "Sempre ofereca a opcao de falar com um humano."

  suggested_kb_docs:
    - "FAQ do produto/servico"
    - "Politica de trocas e devolucoes"
    - "Tabela de precos"
    - "Horario de funcionamento"

  guardrails:
    prohibited_topics: ["concorrentes", "informacoes financeiras internas"]
    mandatory_responses:
      - trigger: "reclamacao"
        response_hint: "Demonstre empatia e oferea solucao ou escalacao"
      - trigger: "cancelamento"
        response_hint: "Tente reter com beneficios, mas respeite a decisao"
```

---

## 6. Epic and Story Structure

### Epic Approach

**Estrutura:** Single Epic com 8 stories sequenciais. Justificativa: todas as funcionalidades convergem para uma unica experiencia de produto (gestao de agentes). Stories sequenciadas para permitir entrega incremental com valor a cada sprint.

---

## Epic 1: Agent Management Platform

**Epic Goal:** Permitir que clientes CompletePay criem, configurem, testem e publiquem agentes de IA para atendimento, triagem, onboarding, suporte e conteudo, com deployment multi-canal.

### Story 1.1: Agent Data Model & API Foundation

As a **developer**,
I want **the database schema and core CRUD API for agents**,
so that **all subsequent features have a solid data foundation**.

**Acceptance Criteria:**
1. Tabelas `agents`, `agent_configs`, `agent_knowledge_docs`, `agent_channels`, `agent_conversations`, `agent_messages`, `agent_metrics_daily` criadas com migrations
2. RLS policies implementadas em todas as tabelas (isolamento por `organization_id`)
3. API CRUD endpoints: `POST/GET/PUT/DELETE /api/v1/agents`
4. API endpoints para configs: `GET/PUT /api/v1/agents/{id}/config`
5. Validacao de input com Pydantic schemas
6. Testes de isolamento multi-tenant (tenant A nao ve dados de tenant B)

**Integration Verification:**
- IV1: Schema nao conflita com tabelas existentes do CompletePay
- IV2: RLS policies testadas com multiplos tenants
- IV3: Migrations sao reversiveis (rollback testado)

---

### Story 1.2: Agent List Dashboard

As a **CompletePay client**,
I want **a dashboard showing all my agents with their status and key metrics**,
so that **I can manage my agents at a glance**.

**Acceptance Criteria:**
1. Pagina `/dashboard/agents` com listagem em cards/grid
2. Cada card mostra: nome, categoria (icon), status (badge), metricas resumidas (conversas hoje, taxa resolucao)
3. Filtros: por categoria, por status
4. Busca por nome do agente
5. Botao "Novo Agente" com destaque visual
6. Empty state com CTA para criar primeiro agente
7. Acoes rapidas no card: pausar/ativar, editar, duplicar, excluir (com confirmacao)

**Integration Verification:**
- IV1: Navegacao pelo sidebar do dashboard funciona corretamente
- IV2: Loading states e error states implementados
- IV3: Responsivo em desktop e tablet

---

### Story 1.3: Agent Creator Wizard

As a **CompletePay client**,
I want **a guided wizard to create a new agent by selecting a category and template**,
so that **I can set up an AI agent without technical knowledge**.

**Acceptance Criteria:**
1. Step 1: Selecao de categoria (6 cards visuais: atendimento, triagem, onboarding, suporte, conteudo, custom)
2. Step 2: Selecao de template dentro da categoria (com preview de como o agente se comporta)
3. Step 3: Personalizacao basica (nome, avatar upload, tom de voz, mensagem de boas-vindas)
4. Step 4: Review e criacao
5. Templates carregam defaults automaticamente (instrucoes, tone, guardrails)
6. Progresso visual do wizard (step indicator)
7. Pode voltar a qualquer step sem perder dados
8. Ao finalizar, redireciona para o Agent Editor para configuracao avancada

**Integration Verification:**
- IV1: Agente criado aparece corretamente na Agent List
- IV2: Defaults do template sao salvos corretamente no `agent_configs`
- IV3: Upload de avatar funciona com Supabase Storage

---

### Story 1.4: Agent Editor & Configuration

As a **CompletePay client**,
I want **a comprehensive editor to configure all aspects of my agent**,
so that **I can fine-tune behavior, instructions, and guardrails**.

**Acceptance Criteria:**
1. Layout com tabs ou sidebar: Geral, Instrucoes, Knowledge Base, Canais, Guardrails, Avancado
2. Tab Geral: nome, avatar, categoria, tom de voz, idioma, mensagens (greeting, fallback)
3. Tab Instrucoes: editor de texto para instrucoes de comportamento (com sugestoes por categoria)
4. Tab Knowledge Base: upload de documentos, listagem com status de processamento, remocao
5. Tab Canais: ativar/desativar canais, configuracao especifica de cada canal
6. Tab Guardrails: topicos proibidos (tags), triggers com resposta obrigatoria, limite de turnos
7. Tab Avancado: model strategy, temperature, token budget diario
8. Auto-save ou save explicito com feedback visual
9. Botao "Testar no Playground" sempre visivel

**Integration Verification:**
- IV1: Todas as configuracoes sao persistidas e carregadas corretamente
- IV2: Mudancas no editor refletem no comportamento do agente no Playground
- IV3: Validacao de campos (limites de caracteres, formatos)

---

### Story 1.5: Knowledge Base Manager & RAG Pipeline

As a **CompletePay client**,
I want **to upload documents that my agent uses to answer questions**,
so that **the agent has access to my company's specific knowledge**.

**Acceptance Criteria:**
1. Upload de multiplos arquivos (drag & drop + file picker)
2. Formatos suportados: PDF, TXT, MD, CSV (com validacao)
3. Limite de tamanho por arquivo (10MB) e total por agente (50MB)
4. Status de processamento visivel: uploading → processing → ready / error
5. Pipeline backend: upload → Supabase Storage → chunking (semantic) → embedding (OpenAI) → PgVector
6. Listagem de documentos com: nome, tipo, tamanho, status, data upload
7. Acao de remover documento (remove do storage + embeddings)
8. Indicador de "saude" da knowledge base (quantidade de chunks, cobertura)

**Integration Verification:**
- IV1: Agente no Playground responde com base nos documentos uploadados
- IV2: Remocao de documento remove embeddings do PgVector
- IV3: Processamento nao bloqueia a UI (async com polling ou WebSocket)

---

### Story 1.6: Agent Playground (Sandbox)

As a **CompletePay client**,
I want **to test my agent in a sandbox environment before publishing**,
so that **I can validate behavior and refine configurations**.

**Acceptance Criteria:**
1. Interface de chat simulando o usuario final
2. Agente instanciado com as configs atuais do editor
3. Exibe metadata por mensagem: tokens usados, tempo de resposta, sources (quais docs da KB foram usados)
4. Botao "Reset" para limpar conversa e iniciar novo teste
5. Indicador de qual modelo esta sendo usado
6. Mensagens do agente mostram quando KB foi consultada e quando guardrail foi ativado
7. Nao conta para metricas de producao
8. Botao "Publicar" quando satisfeito com o teste

**Integration Verification:**
- IV1: Playground usa exatamente as mesmas configs que producao usara
- IV2: Knowledge base consultada corretamente no playground
- IV3: Guardrails ativos no playground (topicos proibidos bloqueados)

---

### Story 1.7: Channel Integration (Chat Widget + WhatsApp + Email)

As a **CompletePay client**,
I want **to connect my agent to my website, WhatsApp, and email**,
so that **my customers can interact with the agent through their preferred channel**.

**Acceptance Criteria:**
1. **Chat Widget:** Gerar codigo embed (JS snippet) copiavel, com preview visual, customizacao de cores/posicao. Autenticacao via `agent_api_keys`.
2. **WhatsApp:** Meta Embedded Signup flow (popup dentro do CompletePay). Tenant vincula seu numero/WABA. Webhook unico com roteamento por `phone_number_id`. Biblioteca: PyWa 3.8+ (`pywa_async`).
3. **Email:** Configuracao de inbox dedicado (email de entrada), auto-reply setup
4. Cada canal pode ser ativado/desativado independentemente
5. Status de conexao visivel por canal (connected, disconnected, error)
6. Conversas identificam o canal de origem
7. Agente mantém contexto independente por conversa, compartilhado cross-canal para mesmo usuario

**Integration Verification:**
- IV1: Widget embed funciona em sites externos (CORS configurado)
- IV2: Mensagens do WhatsApp chegam e sao processadas pelo agente correto
- IV3: Respostas por email seguem formatacao adequada (nao markdown bruto)

---

### Story 1.8: Analytics Dashboard & Conversation History

As a **CompletePay client**,
I want **to see how my agents are performing and review past conversations**,
so that **I can optimize my agents and ensure quality**.

**Acceptance Criteria:**
1. **Analytics:** Graficos com metricas por periodo (7d, 30d, 90d): total conversas, taxa resolucao, tempo medio resposta, CSAT medio, tokens consumidos, custo estimado
2. Comparacao entre agentes (se tiver mais de um)
3. Top 5 perguntas mais frequentes (baseado em clustering)
4. **Historico:** Lista de conversas com filtros (data, canal, status, CSAT)
5. Detalhe da conversa: todas as mensagens, metadata (canal, duracao, tokens, resolucao)
6. Export de conversas (CSV)
7. Metricas atualizadas com delay maximo de 5 minutos

**Integration Verification:**
- IV1: Metricas sao consistentes com dados reais das conversas
- IV2: Filtros funcionam combinados (data + canal + status)
- IV3: Export CSV contem todos os campos relevantes

---

## 7. Pricing Model (Revisado v2.0)

> **v2.0:** Pricing revisado com base na pesquisa de custos WhatsApp do Alex. O modelo anterior (v1.0) nao cobria o custo da Meta para WhatsApp nos planos Pro e Enterprise. Novo modelo: WhatsApp como add-on com conversas inclusas + excedente.

### 7.1 Planos Base

| Plano | Agentes | Knowledge Base | Conversas/mes | Canais | Preco |
|-------|---------|---------------|---------------|--------|-------|
| **Starter** | 1 agente | 10MB | 500 | Chat widget apenas | Incluso no plano |
| **Pro** | 5 agentes | 50MB/agente | 5.000 | Chat + WhatsApp + Email | +R$147/mes |
| **Enterprise** | 100 agentes | 200MB/agente | Ilimitado | Todos os canais | +R$497/mes (custom acima) |

### 7.2 WhatsApp Add-on (custos Meta repassados)

| Plano | Conversas WhatsApp inclusas | Excedente por conversa |
|-------|----------------------------|----------------------|
| **Starter** | N/A (apenas chat widget) | N/A |
| **Pro** | 1.000/mes | R$0,10/conversa |
| **Enterprise** | 10.000/mes | R$0,08/conversa |

**Nota:** ~80% das conversas sao customer-initiated (respostas gratuitas dentro de 24h). Custo real depende da proporcao service vs template messages. Ver `docs/research/whatsapp-business-api-research.md` para estimativas detalhadas.

---

## 8. Success Metrics

| Metrica | Target (90 dias pos-lancamento) |
|---------|-------------------------------|
| Clientes que criaram pelo menos 1 agente | 30% da base ativa |
| Agentes publicados (status active) | 500+ |
| Conversas processadas por agentes | 50.000/mes |
| Taxa de resolucao media dos agentes | > 60% |
| NPS da feature de agentes | > 40 |
| Receita incremental (upsell Pro/Enterprise) | R$50.000/mes |

---

## 9. Out of Scope (v1)

- Builder visual drag-and-drop de fluxos (Voiceflow-style) - considerado para v2
- Marketplace de templates entre clientes
- Agentes de voz (telefone/VoIP)
- Integracao com CRMs externos (Salesforce, HubSpot)
- A/B testing de agentes
- Treinamento fine-tuned de modelos por tenant
- API publica para clientes criarem agentes programaticamente

---

## 10. Dependencies and Delegation

| Proximo Passo | Responsavel | Status | Output |
|---------------|-------------|--------|--------|
| Revisao arquitetural | @architect (Aria) | CONCLUIDO | `docs/architecture/agent-management-architecture-review.md` |
| Pesquisa WhatsApp Business API | @analyst (Alex) | CONCLUIDO | `docs/research/whatsapp-business-api-research.md` |
| Design de UI/UX | @ux-design-expert (Uma) | CONCLUIDO | `docs/ux/agent-management-wireframes.md` |
| Breakdown em stories detalhadas | @sm (River) | PENDENTE | A criar |
| Data model + migrations | @data-engineer (Dara) | PENDENTE | Baseado no schema v2.0 deste PRD |

---

## 11. Reference Documents

| Documento | Path | Autor |
|-----------|------|-------|
| Architecture Review | `docs/architecture/agent-management-architecture-review.md` | Aria (Architect) |
| WhatsApp Business API Research | `docs/research/whatsapp-business-api-research.md` | Alex (Analyst) |
| Wireframes & UX Spec | `docs/ux/agent-management-wireframes.md` | Uma (UX) |
| Agno Agent Architecture | `docs/architecture/agno-agent-architecture.md` | Aria (Architect) |

---

*-- Morgan, planejando o futuro*
