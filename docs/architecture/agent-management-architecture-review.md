# Architecture Review: Agent Management Platform PRD

**Reviewer:** Aria (Architect Agent)
**PRD Author:** Morgan (PM Agent)
**PRD Version:** v1.0 (2026-02-14)
**Review Date:** 2026-02-14
**Status:** APPROVED WITH CHANGES

---

## Parecer Geral

O PRD apresenta uma visao de produto coerente e bem estruturada para uma plataforma self-service de gestao de agentes IA. A proposta se alinha com a arquitetura Agno Framework ja definida em `docs/architecture/agno-agent-architecture.md` e reutiliza a stack existente (Supabase, FastAPI, PgVector). No entanto, identifiquei **gaps criticos no data model**, **riscos de performance nao mitigados**, e **lacunas na integracao Agno <-> Supabase** que precisam ser endererecados antes da implementacao.

**Veredicto: APPROVED WITH CHANGES** -- o PRD pode seguir para breakdown em stories apos incorporar as mudancas listadas abaixo.

---

## 1. Data Model: Validacao Detalhada

### 1.1 Avaliacao Geral

O data model proposto na secao 4.4 e **funcional mas incompleto**. As tabelas cobrem o fluxo principal, porem faltam campos criticos para multi-tenancy seguro, auditoria, e integracao com o Agno Framework.

### 1.2 Tabela `agents` -- Mudancas Necessarias

**Status: NEEDS CHANGES**

| Problema | Severidade | Recomendacao |
|----------|-----------|--------------|
| Falta `created_by` (user_id) | ALTA | Adicionar `created_by UUID NOT NULL REFERENCES auth.users(id)` para auditoria e RLS granular |
| Falta `deleted_at` para soft-delete | ALTA | Adicionar `deleted_at TIMESTAMPTZ` -- nunca deletar agentes com historico de conversas |
| `category` como VARCHAR sem constraint | MEDIA | Usar CHECK constraint ou tabela de lookup: `CHECK (category IN ('atendimento', 'triagem', 'onboarding', 'suporte', 'conteudo', 'custom'))` |
| `status` como VARCHAR sem constraint | MEDIA | Usar CHECK constraint: `CHECK (status IN ('draft', 'active', 'paused', 'archived'))` |
| Falta `template_id` | MEDIA | Adicionar `template_id VARCHAR(100)` para rastrear qual template originou o agente |
| Falta `version` para versionamento de config | MEDIA | Adicionar `version INT DEFAULT 1` para controle de versao |

**Schema corrigido:**

```sql
CREATE TABLE agents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id),
    created_by UUID NOT NULL REFERENCES auth.users(id),
    name VARCHAR(100) NOT NULL,
    slug VARCHAR(100) NOT NULL,
    category VARCHAR(50) NOT NULL CHECK (category IN ('atendimento', 'triagem', 'onboarding', 'suporte', 'conteudo', 'custom')),
    template_id VARCHAR(100),
    status VARCHAR(20) DEFAULT 'draft' CHECK (status IN ('draft', 'active', 'paused', 'archived')),
    avatar_url TEXT,
    version INT DEFAULT 1,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    deleted_at TIMESTAMPTZ,
    UNIQUE(organization_id, slug)
);
```

### 1.3 Tabela `agent_configs` -- Mudancas Necessarias

**Status: NEEDS CHANGES**

| Problema | Severidade | Recomendacao |
|----------|-----------|--------------|
| Relacao 1:1 com agents desnecessaria como tabela separada | BAIXA | Aceitavel como separacao de concerns, mas considerar merge se performance for prioridade |
| Falta `organization_id` para RLS direto | CRITICA | Adicionar `organization_id UUID NOT NULL REFERENCES organizations(id)` -- necessario para RLS sem JOIN |
| `instructions TEXT[]` pode ser limitante | MEDIA | Manter TEXT[] mas adicionar `system_prompt TEXT` para o prompt de sistema completo (diferente de instrucoes individuais) |
| `guardrails JSONB` sem schema definido | MEDIA | Documentar schema esperado no PRD ou criar tabela separada `agent_guardrails` |
| `handoff_rules JSONB` sem schema definido | MEDIA | Documentar schema esperado |
| Falta `tools_config JSONB` | ALTA | Adicionar para definir quais tools o agente pode usar e suas configs |
| Falta `enabled_tools TEXT[]` | ALTA | Lista de tool IDs habilitados para este agente (mapeia para tools do Agno) |

**Campos adicionais recomendados:**

```sql
ALTER TABLE agent_configs ADD COLUMN organization_id UUID NOT NULL REFERENCES organizations(id);
ALTER TABLE agent_configs ADD COLUMN system_prompt TEXT;
ALTER TABLE agent_configs ADD COLUMN enabled_tools TEXT[] DEFAULT '{}';
ALTER TABLE agent_configs ADD COLUMN tools_config JSONB DEFAULT '{}';
```

### 1.4 Tabela `agent_knowledge_docs` -- Mudancas Necessarias

**Status: NEEDS CHANGES**

| Problema | Severidade | Recomendacao |
|----------|-----------|--------------|
| Falta `organization_id` para RLS | CRITICA | Adicionar para RLS sem JOIN |
| Falta `error_message TEXT` | MEDIA | Para quando status = 'error', armazenar o motivo |
| Falta `embedding_model VARCHAR(50)` | MEDIA | Registrar qual modelo de embedding foi usado (importante para re-indexacao) |
| Falta `updated_at` | BAIXA | Para tracking de reprocessamento |
| Falta `metadata JSONB` | BAIXA | Para armazenar metadata extraida do documento (titulo, autor, etc.) |

### 1.5 Tabela `agent_channels` -- Mudancas Necessarias

**Status: NEEDS CHANGES**

| Problema | Severidade | Recomendacao |
|----------|-----------|--------------|
| Falta `organization_id` para RLS | CRITICA | Adicionar |
| Falta `updated_at` | BAIXA | Adicionar |
| Falta UNIQUE constraint | MEDIA | `UNIQUE(agent_id, channel_type)` -- um agente nao deve ter 2 configs do mesmo canal |
| `config JSONB` sem schema definido por canal | MEDIA | Documentar schema esperado por channel_type |

### 1.6 Tabela `agent_conversations` -- Mudancas Necessarias

**Status: NEEDS CHANGES**

| Problema | Severidade | Recomendacao |
|----------|-----------|--------------|
| Falta `organization_id` para RLS | CRITICA | Adicionar -- esta tabela sera a mais consultada |
| Falta `session_id VARCHAR(100)` | ALTA | Para mapear com session do Agno Framework |
| Falta `total_tokens INT` | MEDIA | Cache do total de tokens da conversa |
| Falta `total_messages INT` | BAIXA | Cache do count de mensagens |
| `external_user_id` insuficiente | MEDIA | Adicionar `external_user_name VARCHAR(255)` e `external_user_metadata JSONB` |

### 1.7 Tabela `agent_messages` -- Mudancas Necessarias

**Status: NEEDS MINOR CHANGES**

| Problema | Severidade | Recomendacao |
|----------|-----------|--------------|
| Falta `metadata JSONB` | MEDIA | Para armazenar sources da KB, guardrails ativados, tool calls |
| Falta `model_used VARCHAR(50)` | BAIXA | Qual modelo gerou a resposta |
| Falta `response_time_ms INT` | MEDIA | Para metricas de latencia por mensagem |
| Falta index em `conversation_id` | ALTA | Index critico para performance de leitura |

### 1.8 Tabela `agent_metrics_daily` -- Mudancas Necessarias

**Status: NEEDS CHANGES**

| Problema | Severidade | Recomendacao |
|----------|-----------|--------------|
| Falta `organization_id` para RLS | CRITICA | Adicionar |
| Deveria ser MATERIALIZED VIEW ou tabela populada por cron | MEDIA | Usar pg_cron + funcao de agregacao, nao triggers (performance) |
| Falta `channel_type` para metricas por canal | MEDIA | Adicionar para analytics por canal |

### 1.9 Tabelas Faltantes

| Tabela | Justificativa | Severidade |
|--------|--------------|-----------|
| `agent_templates` | Templates pre-configurados devem ser persistidos no banco, nao hardcoded | ALTA |
| `agent_embeddings` (ou uso direto do PgVector) | Falta definir a tabela de embeddings com vector column | CRITICA |
| `agent_audit_log` | Auditoria de mudancas em configs de agentes (quem mudou o que, quando) | ALTA |
| `agent_usage_limits` | Limites por tenant/plano (conversas/mes, agentes, KB size) vinculados ao pricing model | MEDIA |

**Schema da tabela de embeddings (PgVector):**

```sql
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE agent_kb_embeddings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    agent_id UUID NOT NULL REFERENCES agents(id) ON DELETE CASCADE,
    organization_id UUID NOT NULL,
    doc_id UUID NOT NULL REFERENCES agent_knowledge_docs(id) ON DELETE CASCADE,
    chunk_index INT NOT NULL,
    content TEXT NOT NULL,
    embedding vector(1536), -- dimensao do text-embedding-3-small
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_agent_kb_embeddings_agent ON agent_kb_embeddings(agent_id);
CREATE INDEX idx_agent_kb_embeddings_doc ON agent_kb_embeddings(doc_id);
CREATE INDEX idx_agent_kb_embeddings_vector ON agent_kb_embeddings
    USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);
```

### 1.10 Indexes Criticos Faltantes

O PRD nao define NENHUM index alem da UNIQUE constraint. Isso e um gap critico.

```sql
-- agents
CREATE INDEX idx_agents_org ON agents(organization_id);
CREATE INDEX idx_agents_org_status ON agents(organization_id, status) WHERE deleted_at IS NULL;
CREATE INDEX idx_agents_slug ON agents(organization_id, slug);

-- agent_configs
CREATE INDEX idx_agent_configs_agent ON agent_configs(agent_id);
CREATE INDEX idx_agent_configs_org ON agent_configs(organization_id);

-- agent_knowledge_docs
CREATE INDEX idx_agent_kb_docs_agent ON agent_knowledge_docs(agent_id);
CREATE INDEX idx_agent_kb_docs_org ON agent_knowledge_docs(organization_id);
CREATE INDEX idx_agent_kb_docs_status ON agent_knowledge_docs(agent_id, status);

-- agent_channels
CREATE INDEX idx_agent_channels_agent ON agent_channels(agent_id);
CREATE INDEX idx_agent_channels_org ON agent_channels(organization_id);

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
```

### 1.11 RLS Policies -- Validacao

O PRD menciona RLS por `organization_id` mas nao define as policies. Para que RLS funcione sem JOINs (best practice para performance), **cada tabela precisa ter `organization_id` diretamente** -- e por isso e critico adicionar essa coluna nas tabelas que nao a tem.

**Pattern recomendado para RLS:**

```sql
-- Funcao helper para extrair org_id do JWT
CREATE OR REPLACE FUNCTION auth.organization_id()
RETURNS UUID AS $$
  SELECT (current_setting('request.jwt.claims', true)::jsonb ->> 'organization_id')::UUID;
$$ LANGUAGE sql STABLE;

-- Policy pattern para todas as tabelas
ALTER TABLE agents ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Tenants can only see their own agents"
ON agents FOR ALL
USING (organization_id = auth.organization_id());

-- Repetir para TODAS as tabelas
```

**ALERTA DE SEGURANCA:** O `organization_id` no JWT deve vir de um claim seguro (setado pelo backend, nao pelo cliente). O PRD precisa especificar se o `organization_id` vem do `app_metadata` (seguro) ou `user_metadata` (inseguro, editavel pelo usuario). Recomendo: usar `app_metadata` ou custom claims via Supabase Edge Functions.

---

## 2. Integracao Agno Framework <-> Supabase <-> Next.js

### 2.1 Agent Factory Dinamico -- Viabilidade

**Veredicto: VIAVEL com adaptacoes**

O Agno Framework instancia agentes com ~2ms (529x mais rapido que LangGraph), o que torna viavel criar agentes on-demand a partir de configs do banco. Porem, o PRD nao detalha COMO essa ponte funciona.

**Recomendacao de implementacao:**

```python
# src/agents/tenant_agent_factory.py

from agno.agent import Agent
from agno.models.anthropic import Claude
from agno.models.openai import OpenAIResponses
from agno.db.postgres import AsyncPostgresDb
from agno.knowledge.pgvector import PgVectorKnowledge
from agno.embedder.openai import OpenAIEmbedder

class TenantAgentFactory:
    """Factory que cria agentes Agno a partir de configs do Supabase."""

    def __init__(self, db_url: str):
        self.db_url = db_url
        self._model_map = {
            'quality': Claude(id="claude-sonnet-4-5"),
            'speed': Claude(id="claude-haiku-3-5"),
            'cost': OpenAIResponses(id="gpt-4.1-mini"),
        }

    async def create_agent(self, agent_id: str, org_id: str) -> Agent:
        """Instancia um agente Agno a partir das configs no Supabase."""

        # 1. Carregar config do banco
        config = await self._load_config(agent_id, org_id)

        # 2. Montar knowledge base filtrada por agent_id
        knowledge = PgVectorKnowledge(
            table_name="agent_kb_embeddings",
            db_url=self.db_url,
            embedder=OpenAIEmbedder(id="text-embedding-3-small"),
            filters={"agent_id": agent_id},  # CRITICO: filtro por agente
        )

        # 3. Resolver tools habilitados
        tools = self._resolve_tools(config.enabled_tools)

        # 4. Resolver guardrails
        guardrails = self._build_guardrails(config.guardrails)

        # 5. Instanciar agente
        return Agent(
            name=f"agent-{agent_id}",
            model=self._model_map.get(config.model_strategy, self._model_map['quality']),
            db=AsyncPostgresDb(db_url=self.db_url),
            instructions=[
                config.system_prompt or "",
                *config.instructions,
            ],
            knowledge=knowledge,
            search_knowledge=True,  # Agentic RAG
            tools=tools,
            input_guardrails=guardrails.get('input', []),
            output_guardrails=guardrails.get('output', []),
            add_history_to_context=True,
            num_history_runs=config.max_turns or 20,
            markdown=True,
            # Session isolada por conversa
            session_id=None,  # setado no momento do chat
            user_id=None,     # setado no momento do chat
        )
```

**Gaps no PRD que precisam ser resolvidos:**

1. **Tool registry:** O PRD lista tools por template (ex: `search_kb`, `classify_intent`) mas nao define COMO essas tools sao registradas e disponibilizadas. Precisa de uma tabela ou registry de tools disponiveis.

2. **Agent caching:** Criar um agente do zero a cada mensagem e desperdicicio. Implementar cache de agentes instanciados com TTL (ex: 5 minutos) usando Redis. Invalidar cache quando config muda.

3. **Knowledge base isolation:** O PgVector do Agno precisa filtrar embeddings por `agent_id`. Verificar se o Agno suporta metadata filters nativamente no PgVectorKnowledge (confirmado: suporta via DSL de filtros com EQ, IN, etc.).

### 2.2 Pipeline RAG -- Validacao

O pipeline proposto `upload -> Supabase Storage -> chunking -> embedding -> PgVector` esta correto e alinhado com o Agno.

**Recomendacoes adicionais:**

| Aspecto | Recomendacao |
|---------|-------------|
| Chunking strategy | Usar semantic chunking (nao fixed-size) para documentos longos. Agno suporta ambos. |
| Embedding model | `text-embedding-3-small` e adequado para custo-beneficio. Para qualidade superior: `text-embedding-3-large` |
| Batch embedding | Agno v2.5+ suporta batch embedding nativo -- usar para processar multiplos chunks em paralelo |
| Re-indexacao | Quando config do agente muda, NAO precisa re-embedar. Quando documento e atualizado, SIM. |
| Chunk size | Comecar com 1000 tokens / 200 overlap (alinhado com a arquitetura Agno existente) |
| PRD diz "OpenAI" para embedding | Correto, porem considerar adicionar fallback para outro embedder |

### 2.3 Fluxo Next.js <-> FastAPI <-> Agno

O PRD nao detalha o fluxo de comunicacao entre o frontend Next.js e o backend FastAPI. Recomendacao:

```
Next.js (Client)
    |
    | REST API (CRUD de agentes, configs, docs)
    | WebSocket (chat em tempo real)
    |
    v
FastAPI (Backend)
    |
    | TenantAgentFactory.create_agent()
    | Redis (cache de agentes instanciados, sessoes)
    |
    v
Agno Agent (Runtime)
    |
    | AsyncPostgresDb (sessoes, historico)
    | PgVector (knowledge base)
    | LLM API (Claude/GPT)
    |
    v
Response -> WebSocket -> Client
```

**Ponto de atencao:** O Next.js NAO deve chamar o Agno diretamente. O FastAPI deve ser o unico ponto de entrada para o Agno. O Next.js consome a API REST/WS do FastAPI.

---

## 3. Decisoes Arquiteturais -- Validacao

### 3.1 WebSocket para Chat Real-Time

**Veredicto: ADEQUADO, com ressalvas**

WebSocket e a escolha correta para chat em tempo real com agentes IA, especialmente porque respostas LLM podem usar streaming (token-by-token). Porem:

| Risco | Mitigacao |
|-------|----------|
| FastAPI WebSocket nao tem suporte nativo a distribuicao cross-node | Usar Redis PubSub para coordenacao entre instancias. Cada instancia do FastAPI mantem suas conexoes WS, mas eventos sao distribuidos via Redis. |
| WebSocket connections sao stateful e consomem recursos | Implementar heartbeat (ping/pong a cada 30s), timeout de inatividade (5 min), e limite de conexoes por tenant |
| Reconexao do cliente | Implementar reconnection com exponential backoff no client-side. Armazenar mensagens pendentes em Redis para re-delivery. |
| Scaling horizontal | Com 3+ instancias, precisa de sticky sessions (via load balancer) OU Redis PubSub para broadcasting |

**Recomendacao adicional:** Para o Playground (Story 1.6), considerar Server-Sent Events (SSE) como alternativa mais simples ao WebSocket, ja que o playground e unidirecional (usuario envia, agente responde com streaming). SSE e mais simples de implementar e escalar.

### 3.2 Redis para Rate Limiting e Cache de Sessoes

**Veredicto: SUFICIENTE para v1**

Redis e adequado para:
- Rate limiting (sliding window counter por tenant)
- Cache de sessoes ativas
- Cache de agentes instanciados (TTL-based)
- PubSub para distribuicao de eventos WebSocket

**Riscos e mitigacoes:**

| Risco | Mitigacao |
|-------|----------|
| Redis como SPOF | Usar Redis com persistencia (AOF) ou Redis Cluster. Para v1, um Redis Sentinel e suficiente. |
| Dados de sessao perdidos em restart | Aceitar como trade-off para v1. Sessoes de chat podem ser re-criadas. Dados persistentes estao no PostgreSQL. |
| Redis memory crescendo | Configurar maxmemory com politica allkeys-lru. Monitorar evictions. |

### 3.3 Multi-Tenancy via RLS do Supabase

**Veredicto: ROBUSTO, mas requer cuidados**

RLS e a abordagem correta para multi-tenancy no Supabase. Porem, ha armadilhas de performance documentadas:

**Cuidados criticos:**

1. **SEMPRE indexar `organization_id`** em todas as tabelas com RLS. Sem index, o RLS faz full table scan em TODA query.

2. **NAO usar `user_metadata` no JWT para RLS** -- apenas `app_metadata` ou custom claims. `user_metadata` e editavel pelo usuario final.

3. **Manter policies simples** -- evitar JOINs dentro de policies. Por isso cada tabela precisa de `organization_id` diretamente (denormalizacao intencional).

4. **Testar performance com volume** -- RLS tem impacto em queries com `LIMIT/OFFSET/ORDER BY` em tabelas grandes. Para `agent_messages` (tabela com maior volume), considerar partitioning por `agent_id` ou `created_at`.

5. **Bypass de RLS no backend** -- O FastAPI backend deve usar service_role key (bypassa RLS) para operacoes internas (metricas, cron jobs). O Next.js client-side usa anon key (RLS aplicado).

---

## 4. Riscos e Gaps Identificados

### 4.1 Riscos Criticos (Nao Cobertos no PRD)

| # | Risco | Impacto | Recomendacao |
|---|-------|---------|-------------|
| R1 | **Agent memory leak** -- Agno armazena memorias em `agno_memories` automaticamente. Em multi-tenant, memorias de um tenant podem vazar para outro se `user_id` nao for corretamente isolado. | CRITICO | Definir estrategia de isolamento de memorias por `organization_id`. Desabilitar `learning=True` para agentes de tenant (aprendizado global nao faz sentido em multi-tenant). Usar apenas `update_memory_on_run=True` com `user_id` scoped por tenant. |
| R2 | **Embedding cost explosion** -- 50MB de docs por agente, com 100 agentes no plano Enterprise = 5GB de docs para embedar. A ~0.02 USD/1K tokens, isso pode custar centenas de dolares por tenant. | ALTO | Calcular custo estimado de embedding no pricing. Implementar cota de re-indexacao por mes. Cache de embeddings ja gerados. |
| R3 | **Concurrent agent instantiation** -- Se 100 usuarios mandam mensagem ao mesmo tempo para agentes diferentes, o backend instancia 100 agentes simultaneamente. | ALTO | Implementar pool de agentes com LRU cache no Redis. Pre-aquecer agentes com status 'active'. Limitar concorrencia por tenant. |
| R4 | **Prompt injection via knowledge base** -- Um tenant pode uploadar documentos contendo prompt injection que afeta o comportamento do agente. | ALTO | Sanitizar conteudo dos documentos antes do chunking. Implementar content safety check nos uploads. |
| R5 | **Ausencia de rate limiting por LLM provider** -- O Anthropic API tem rate limits globais. Se muitos tenants usam Claude ao mesmo tempo, um tenant pesado pode esgotar a cota de outro. | ALTO | Implementar queue de requests LLM com prioridade por plano. Rate limiting por tenant antes de chamar a API do LLM. Circuit breaker com fallback para GPT-4.1-mini quando Claude esta sobrecarregado. |

### 4.2 Gaps Funcionais

| # | Gap | Severidade | Recomendacao |
|---|-----|-----------|-------------|
| G1 | **Ausencia de versionamento de config** -- Quando tenant muda instrucoes do agente, a versao anterior e perdida | MEDIA | Implementar tabela `agent_config_versions` ou usar pattern de auditoria temporal |
| G2 | **Ausencia de API keys por canal** -- Chat widget precisa de API key para autenticar requests do site do cliente | ALTA | Adicionar tabela `agent_api_keys` com key, secret, scopes, rate limits |
| G3 | **Ausencia de webhook para eventos** -- Tenant pode querer ser notificado quando agente escala para humano | MEDIA | Adicionar sistema de webhooks configuravel por agente |
| G4 | **Ausencia de user consent tracking** -- LGPD exige consentimento para coletar dados em conversas | ALTA | Adicionar campo de consentimento no inicio da conversa, com registro |
| G5 | **Falta definir tabela de templates no banco** -- Templates hardcoded em YAML nao escalam | MEDIA | Criar tabela `agent_templates` com templates sistema e templates custom por tenant |
| G6 | **Playground nao conta para metricas mas nao ha flag clara** -- Como diferenciar conversa de teste de producao? | MEDIA | Adicionar campo `is_sandbox BOOLEAN DEFAULT false` em `agent_conversations` |
| G7 | **Falta definir estrategia de backup/restore de agentes** -- Tenant quer exportar/importar config do agente | BAIXA | Considerar para v2 |

### 4.3 Gaps Tecnicos

| # | Gap | Severidade | Recomendacao |
|---|-----|-----------|-------------|
| T1 | **Tabela de embeddings nao definida** | CRITICA | Definir schema com PgVector (ver secao 1.9 acima) |
| T2 | **Indexes nao definidos** | CRITICA | Definir indexes para todas as tabelas (ver secao 1.10 acima) |
| T3 | **RLS policies nao definidas** | ALTA | Definir policies concretas (ver secao 1.11 acima) |
| T4 | **Connection pooling nao mencionado** | ALTA | Usar PgBouncer ou Supabase connection pooling (pooler mode: transaction). Essencial para multi-tenant com muitas conexoes. |
| T5 | **Observabilidade do agente nao definida** | MEDIA | Implementar tracing (OpenTelemetry) por conversa, com spans para cada step do agente (KB search, LLM call, tool execution) |
| T6 | **Estrategia de migracao nao definida** | MEDIA | Usar Supabase migrations CLI para gerenciar schema changes |

---

## 5. Recomendacoes de Performance

### 5.1 Indexes e Query Optimization

Ver secao 1.10 para lista completa de indexes recomendados.

**Queries mais criticas para otimizar:**

1. **Listar agentes do tenant:** `SELECT * FROM agents WHERE organization_id = $1 AND deleted_at IS NULL ORDER BY updated_at DESC`
   - Index: `idx_agents_org_status`

2. **Buscar mensagens de uma conversa:** `SELECT * FROM agent_messages WHERE conversation_id = $1 ORDER BY created_at ASC`
   - Index: `idx_agent_msgs_created`

3. **Metricas diarias:** `SELECT * FROM agent_metrics_daily WHERE organization_id = $1 AND date BETWEEN $2 AND $3`
   - Index: `idx_agent_metrics_org` + partitioning por date range

4. **Busca de embeddings (RAG):** Handled pelo PgVector com IVFFlat index
   - Index: `idx_agent_kb_embeddings_vector` (IVFFlat com `lists = 100` para ate 100K chunks)

### 5.2 Partitioning Recomendado

Para tabelas com alto volume de escrita:

```sql
-- agent_messages: particionar por range de created_at (mensal)
CREATE TABLE agent_messages (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    conversation_id UUID NOT NULL,
    role VARCHAR(20) NOT NULL,
    content TEXT NOT NULL,
    tokens_used INT DEFAULT 0,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW()
) PARTITION BY RANGE (created_at);

-- Criar particoes mensais
CREATE TABLE agent_messages_2026_02 PARTITION OF agent_messages
    FOR VALUES FROM ('2026-02-01') TO ('2026-03-01');
CREATE TABLE agent_messages_2026_03 PARTITION OF agent_messages
    FOR VALUES FROM ('2026-03-01') TO ('2026-04-01');
```

### 5.3 Caching Strategy

| Dado | Cache Layer | TTL | Invalidacao |
|------|------------|-----|-------------|
| Agent config | Redis | 5 min | On config update (event-driven) |
| Agent instance (Agno) | In-memory (por FastAPI instance) | 5 min | On config update |
| KB embeddings search | PgVector (nativo) | N/A | On doc add/remove |
| Metricas diarias | Redis | 5 min | On cron recalculation |
| Conversation list | Redis | 1 min | On new message |
| User session | Redis | 30 min | On logout/expiry |

---

## 6. Alinhamento com Arquitetura Agno Existente

### 6.1 Compatibilidade

A arquitetura Agno definida em `docs/architecture/agno-agent-architecture.md` define agentes **internos** do CompletePay (Payment, Support, Fraud, Analytics). O PRD do Agent Management define agentes **de tenant** (self-service).

**Recomendacao:** Estes devem ser sistemas distintos com isolamento claro.

| Aspecto | Agentes Internos CompletePay | Agentes de Tenant (Management Platform) |
|---------|-----------------------------|-----------------------------------------|
| Definidos em | Codigo (Python files) | Banco de dados (Supabase) |
| Knowledge base | Docs internos CompletePay | Docs do tenant |
| Tools | Payment, Fraud, Compliance | search_kb, classify_intent, create_ticket (generico) |
| Memoria | Global + per-user | APENAS per-conversation (isolada) |
| Learning | Habilitado (melhora continua) | DESABILITADO (risco de cross-tenant contamination) |
| Team mode | Supervisor (multi-agent) | Single agent (simplificado para v1) |
| Security | Human-in-the-loop para pagamentos | Guardrails configurados pelo tenant |

### 6.2 Pontos de Integracao

Os agentes de tenant NAO devem ter acesso as tools internas do CompletePay (process_payment, refund, etc.). Criar um registry de tools separado para agentes de tenant:

```python
TENANT_TOOLS_REGISTRY = {
    'search_kb': TenantKBSearchTool,       # Busca na KB do agente
    'classify_intent': ClassifyIntentTool,  # Classificacao de intencao
    'route_to_department': RoutingTool,     # Roteamento para departamento
    'collect_form_data': FormCollectorTool, # Coleta de dados estruturados
    'create_ticket': TicketCreatorTool,     # Cria ticket (generico)
    'escalate_to_human': HandoffTool,       # Escalacao para humano
    'generate_content': ContentGenTool,     # Geracao de conteudo
}

# Tools NUNCA disponíveis para agentes de tenant:
RESTRICTED_TOOLS = [
    'process_payment', 'refund_payment', 'check_balance',
    'verify_identity', 'check_sanctions', 'audit_log',
]
```

---

## 7. Checklist de Mudancas Obrigatorias (antes de implementar)

### Prioridade CRITICA (bloqueantes)

- [ ] Adicionar `organization_id` em TODAS as tabelas (agent_configs, agent_knowledge_docs, agent_channels, agent_conversations, agent_metrics_daily)
- [ ] Definir tabela `agent_kb_embeddings` com PgVector
- [ ] Definir indexes para todas as tabelas (ver secao 1.10)
- [ ] Definir RLS policies concretas com `auth.organization_id()` helper
- [ ] Especificar que `organization_id` no JWT vem de `app_metadata` (nao `user_metadata`)

### Prioridade ALTA (necessarios para producao)

- [ ] Adicionar `created_by`, `deleted_at`, `template_id` em `agents`
- [ ] Adicionar `system_prompt`, `enabled_tools`, `tools_config` em `agent_configs`
- [ ] Adicionar `error_message` em `agent_knowledge_docs`
- [ ] Adicionar `session_id`, `is_sandbox` em `agent_conversations`
- [ ] Definir tabela `agent_api_keys` para autenticacao de canais
- [ ] Definir estrategia de isolamento do Agno Memory (desabilitar `learning=True`)
- [ ] Definir TENANT_TOOLS_REGISTRY separado dos tools internos
- [ ] Implementar connection pooling (PgBouncer ou Supabase pooler)

### Prioridade MEDIA (recomendados)

- [ ] Definir schema JSONB para guardrails e handoff_rules
- [ ] Adicionar tabela `agent_templates` no banco
- [ ] Definir partitioning para `agent_messages`
- [ ] Implementar caching strategy (Redis)
- [ ] Definir observabilidade (OpenTelemetry)

---

## 8. Delegacoes

| Proximo Passo | Agente | Descricao |
|---------------|--------|-----------|
| Schema SQL definitivo com indexes e RLS | @data-engineer (Dara) | Implementar todas as mudancas da secao 1, incluindo migrations |
| Pesquisa WhatsApp Business API | @analyst (Alex) | Custos, rate limits, requisitos de aprovacao Meta |
| Design de UI/UX das 9 telas | @ux-design-expert (Uma) | Wireframes alinhados com shadcn/ui |
| Breakdown em stories granulares | @sm (River) | Incorporar mudancas desta review |

---

## Fontes

- [Agno Framework - GitHub](https://github.com/agno-agi/agno)
- [Agno Knowledge Base Documentation](https://docs.agno.com/agents/knowledge)
- [Agno Agent Framework](https://www.agno.com/agent-framework)
- [Supabase Row Level Security Documentation](https://supabase.com/docs/guides/database/postgres/row-level-security)
- [Supabase RLS Complete Guide 2026](https://designrevision.com/blog/supabase-row-level-security)
- [Multi-Tenant Applications with RLS on Supabase](https://www.antstack.com/blog/multi-tenant-applications-with-rls-on-supabase-postgress/)
- [Supabase Best Practices - Security, Scaling & Maintainability](https://www.leanware.co/insights/supabase-best-practices)
- [FastAPI WebSockets Complete Guide 2025](https://dev-faizan.medium.com/building-real-time-applications-with-fastapi-websockets-a-complete-guide-2025-40f29d327733)
- [Scaling WebSocket Applications with FastAPI](https://hexshift.medium.com/top-ten-advanced-techniques-for-scaling-websocket-applications-with-fastapi-a5af1e5e901f)
- [WebSockets at Scale with FastAPI](https://medium.com/@bhagyarana80/websockets-at-scale-with-fastapi-and-uvicorn-workers-building-real-time-systems-that-dont-break-ac2dada6cae9)

---

*-- Aria, arquitetando o futuro*
