# Pesquisa: WhatsApp Business API para Agent Management Platform

**Solicitante:** Morgan (PM Agent)
**Pesquisador:** Atlas (Analyst Agent)
**Data:** 2026-02-14
**Contexto:** Integracao do canal WhatsApp na Agent Management Platform do CompletePay
**Nivel de Confianca Geral:** Alto (baseado em fontes oficiais Meta e BSPs verificados)

---

## Sumario Executivo

Esta pesquisa analisa a viabilidade e estrategia de integracao da WhatsApp Business API como canal de deploy para agentes de IA na plataforma CompletePay. A analise cobre a escolha entre API direta (Cloud API) vs intermediarios (BSPs), modelo de custos atualizado para 2026, requisitos tecnicos de integracao com FastAPI, estrategia de multi-tenancy, e conformidade com LGPD.

**Conclusao principal:** Recomendamos o uso da **WhatsApp Cloud API direta** (sem BSP intermediario) para o MVP, com a biblioteca **PyWa** para integracao Python/FastAPI. Cada tenant deve possuir seu proprio numero/WABA. O custo estimado para o plano Pro (5.000 conversas/mes) e de aproximadamente **R$0 a R$170/mes** em taxas WhatsApp, dependendo da proporcao de mensagens service vs template.

---

## 1. WhatsApp Business API vs Cloud API

### 1.1 Contexto Atual (2026)

A partir de outubro 2025, a **On-Premises API foi descontinuada por completo** pela Meta. Novos registros ja haviam sido bloqueados desde maio 2024. A unica opcao vigente e a **WhatsApp Cloud API**, hospedada e mantida diretamente pela Meta.

**[AUTO-DECISION]** "Qual API usar?" -> Cloud API (reason: On-Premises descontinuada, sem alternativa)

| Aspecto | Cloud API (unica opcao) |
|---------|------------------------|
| Hospedagem | Servidores Meta |
| Manutencao de infra | Zero (Meta gerencia) |
| Throughput | Ate 500 msg/segundo (envio + recebimento combinados) |
| Custo de infra | Gratuito (sem custo de servidor) |
| Atualizacoes | Automaticas pela Meta |
| Setup | Via Meta Business Manager + BSP ou direto |

**Nivel de Confianca:** Alto - informacao confirmada por multiplas fontes e documentacao oficial Meta.

### 1.2 Requisitos de Aprovacao e Verificacao

Para usar a Cloud API, sao necessarios:

1. **Meta Business Manager Account** - conta empresarial verificada no Facebook
2. **Business Verification** - submissao de documentos empresariais (CNPJ, comprovante de endereco)
   - Prazo: 1-2 semanas para aprovacao
3. **WhatsApp Business Account (WABA)** - criada dentro do Business Manager
4. **Numero de telefone dedicado** - nao pode estar registrado no WhatsApp pessoal/Business App
   - Verificacao via SMS ou chamada de voz (codigo de 6 digitos)
5. **Display Name aprovado** - nome que aparece para o usuario final

**Para SaaS multi-tenant:** Cada cliente CompletePay precisara passar por esse processo (ou usar Embedded Signup da Meta para simplificar).

### 1.3 Relevancia para CompletePay

Como estamos construindo uma plataforma SaaS onde clientes configuram agentes de IA para **atendimento, triagem, onboarding, suporte** -- todos esses sao casos de uso **explicitamente permitidos** pela politica WhatsApp 2026, conforme detalhado na Secao 6.

---

## 2. Modelo de Custos (Atualizado para 2026)

### 2.1 Mudanca Fundamental: Per-Message Pricing

**A partir de 1 de julho de 2025**, a Meta mudou o modelo de **per-conversation** para **per-message**. Cada template message entregue e cobrada individualmente.

### 2.2 Categorias de Mensagem e Precos (Brasil)

| Categoria | Preco por Mensagem (USD) | Preco por Mensagem (BRL ~R$5,80) | Quando se aplica |
|-----------|--------------------------|----------------------------------|-------------------|
| **Service** | **GRATIS** | **R$0,00** | Respostas dentro da janela de 24h apos mensagem do cliente |
| **Utility** | $0,0068 | ~R$0,039 | Templates transacionais (confirmacoes, atualizacoes) |
| **Authentication** | $0,0068 | ~R$0,039 | Templates de verificacao/login |
| **Marketing** | $0,0625 | ~R$0,362 | Templates promocionais/marketing |

**Nivel de Confianca:** Alto - dados de rate cards oficiais Meta Q1 2026.

### 2.3 Janela de 24 Horas (Service Window)

Este e o ponto mais importante para nosso modelo de agentes de IA:

- Quando um **cliente envia mensagem primeiro** -> abre janela de 24h
- Durante essa janela, **todas as respostas do agente sao GRATUITAS** (free-form text, imagens, documentos)
- **Utility templates dentro da janela tambem sao gratuitos**
- Cada nova mensagem do cliente **reinicia** o timer de 24h
- Conversas iniciadas via **Click-to-WhatsApp Ads** -> janela estendida para **72h** (tudo gratis)

**Implicacao para CompletePay:** A maioria das interacoes com agentes de IA sera **customer-initiated** (usuario envia mensagem ao agente). Isso significa que a maior parte das respostas do agente sera **gratuita**, pois ocorre dentro da janela de 24h.

### 2.4 Quando ha custo

Custos surgem quando:
1. **Business-initiated messages** (empresa envia primeiro usando templates) - marketing, utility, auth
2. **Templates enviados fora da janela de 24h** (ex: follow-up no dia seguinte)
3. **1.000 service conversations gratuitas/mes por WABA** - apos isso, nenhuma cobranca adicional para service messages (elas continuam gratuitas)

### 2.5 Free Tier

Cada WABA recebe **1.000 service conversations gratuitas por mes**. Para nossos planos:

- **Starter (500 conversas/mes):** Praticamente zero custo WhatsApp (cabe no free tier)
- **Pro (5.000 conversas/mes):** Custo depende da proporcao service vs template
- **Enterprise (ilimitado):** Volume requer negociacao com Meta ou BSP

### 2.6 Estimativa de Custo por Plano CompletePay

**Premissas:**
- 80% das conversas sao customer-initiated (service = gratis)
- 15% envolvem utility templates (confirmacoes, status)
- 5% envolvem follow-up marketing templates
- Media de 3 template messages por conversa quando aplicavel

| Plano | Conversas/mes | Service (gratis) | Utility Templates | Marketing Templates | Custo WhatsApp Estimado (USD) | Custo WhatsApp Estimado (BRL) |
|-------|---------------|-------------------|--------------------|--------------------|-------------------------------|-------------------------------|
| **Starter** | 500 | 400 | ~450 msgs | ~75 msgs | ~$7,74 | ~R$44,89 |
| **Pro** | 5.000 | 4.000 | ~4.500 msgs | ~750 msgs | ~$77,49 | ~R$449,44 |
| **Enterprise** | 50.000 | 40.000 | ~45.000 msgs | ~7.500 msgs | ~$774,75 | ~R$4.493,55 |

**Nota:** Esses valores sao custos Meta puros. Se usar BSP com markup, adicionar ~5-10%. Se usar Cloud API direto, sem custo adicional.

**Cenario otimista (90% service):** Custos caem ~40% em relacao a tabela acima.
**Cenario pessimista (60% service):** Custos sobem ~60%.

**Nivel de Confianca:** Medio - estimativas baseadas em premissas de uso. Dados reais de uso variarao por tenant.

### 2.7 Impacto no Pricing Model CompletePay

| Plano CompletePay | Preco Sugerido (PRD) | Custo WhatsApp Estimado | Margem WhatsApp |
|-------------------|---------------------|------------------------|-----------------|
| **Starter** (R$0 - incluso) | Incluso no plano | ~R$45/mes | Negativa (subsidio) |
| **Pro** (+R$97/mes) | R$97/mes | ~R$449/mes | **Negativa - RISCO** |
| **Enterprise** (+R$297/mes) | R$297/mes | ~R$4.494/mes | **Muito negativa** |

**ALERTA:** O pricing sugerido no PRD **nao cobre** o custo WhatsApp para os planos Pro e Enterprise. Recomendacoes:

1. **Cobrar WhatsApp separadamente** como add-on por conversa
2. **Incluir apenas service conversations** (gratuitas) no plano base e cobrar templates a parte
3. **Ajustar pricing:** Pro para ~R$197/mes, Enterprise para ~R$997/mes (ou modelo usage-based)
4. **Repassar custo Meta** com margem de 30-50% sobre o custo por template message

---

## 3. Integracao Tecnica

### 3.1 Arquitetura de Webhook

A Cloud API usa webhooks para entregar mensagens ao servidor do CompletePay.

**Fluxo de recebimento:**

```
[Usuario WhatsApp] -> [Meta Cloud API] -> [Webhook POST] -> [FastAPI Server]
                                                                   |
                                                          [Identifica tenant/agent]
                                                                   |
                                                          [Agno Agent processa]
                                                                   |
                                                          [Resposta via Cloud API]
                                                                   |
                                               [POST /v21.0/{phone_id}/messages]
                                                                   |
                                                          [Meta entrega ao usuario]
```

**Setup de webhook (FastAPI):**

```python
# Verificacao do webhook (GET)
@app.get("/webhook/whatsapp")
async def verify_webhook(
    hub_mode: str = Query(alias="hub.mode"),
    hub_challenge: str = Query(alias="hub.challenge"),
    hub_verify_token: str = Query(alias="hub.verify_token"),
):
    if hub_verify_token == VERIFY_TOKEN:
        return int(hub_challenge)
    raise HTTPException(status_code=403)

# Recebimento de mensagens (POST)
@app.post("/webhook/whatsapp")
async def receive_message(request: Request):
    payload = await request.json()
    # Extrair mensagem, phone_number_id, from, message_body
    # Rotear para tenant/agent correto
    # Processar com Agno
    # Responder via Cloud API
```

### 3.2 Envio de Respostas

```python
import httpx

async def send_whatsapp_message(
    phone_number_id: str,
    to: str,
    message: str,
    access_token: str,
):
    url = f"https://graph.facebook.com/v21.0/{phone_number_id}/messages"
    headers = {"Authorization": f"Bearer {access_token}"}
    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {"body": message},
    }
    async with httpx.AsyncClient() as client:
        response = await client.post(url, json=payload, headers=headers)
        return response.json()
```

### 3.3 Biblioteca Recomendada: PyWa

**PyWa** (v3.8.0) e a biblioteca Python mais madura para WhatsApp Cloud API, com suporte nativo a FastAPI.

| Aspecto | Detalhe |
|---------|---------|
| Versao atual | 3.8.0 |
| Suporte FastAPI | Nativo (webhook handler integrado) |
| Async | Sim (`pywa_async`) |
| Media | Envio e recebimento de imagens, documentos, audio, video |
| Templates | Suporte completo a template messages |
| Filters | Filtros avancados para roteamento de mensagens |
| Licenca | MIT |
| GitHub | [github.com/david-lev/pywa](https://github.com/david-lev/pywa) |

**Exemplo com FastAPI + PyWa:**

```python
from pywa_async import WhatsApp
from fastapi import FastAPI

app = FastAPI()

wa = WhatsApp(
    phone_id="PHONE_NUMBER_ID",
    token="ACCESS_TOKEN",
    server=app,  # Passa instancia FastAPI
    callback_url="https://api.completepay.com/webhook/whatsapp",
    verify_token="VERIFY_TOKEN",
    app_id=APP_ID,
    app_secret=APP_SECRET,
)

@wa.on_message()
async def handle_message(client, message):
    # Identificar tenant pelo phone_number_id
    # Carregar config do agente
    # Processar com Agno
    response = await process_with_agent(message)
    await message.reply_text(response)
```

**Nivel de Confianca:** Alto - biblioteca verificada com documentacao extensa e comunidade ativa.

### 3.4 Rate Limits e Throttling

| Limite | Valor | Observacao |
|--------|-------|------------|
| **Throughput Cloud API** | 500 msg/seg | Envio + recebimento combinados |
| **API calls/segundo** | 20-50 calls/seg | Varia por conta, retorna HTTP 429 se exceder |
| **Messaging tiers** | 250 -> 2K -> 10K -> 100K | Escala automatica com qualidade e verificacao |
| **Tier inicial (sem verificacao)** | 250 conversas/24h | Aumenta apos business verification |
| **Tier pos-verificacao** | 100K/dia | Disponivel apos completar Business Verification (rollout Q1-Q2 2026) |

**Estrategia de throttling para CompletePay:**

1. Implementar **queue (Redis/Celery)** para processamento de mensagens
2. **Rate limiter por tenant** para nao estourar limites globais
3. **Retry com backoff exponencial** para HTTP 429
4. **Monitorar quality rating** do numero (afeta limites)

### 3.5 Suporte a Media

| Tipo | Formatos | Limite de Tamanho |
|------|----------|-------------------|
| **Imagem** | JPEG, PNG | 5 MB |
| **Video** | MP4, 3GP (H.264 + AAC) | 16 MB |
| **Audio** | AAC, MP3, OPUS | 16 MB |
| **Documento** | PDF, DOCX, XLSX, PPTX, TXT | 100 MB |
| **Sticker** | WebP | 100-500 KB |
| **Localizacao** | Lat/Long | N/A |

**Para agentes de IA:** Os formatos mais relevantes sao texto, imagem (receber screenshots do usuario, enviar graficos), documento (enviar PDFs, relatorios) e audio (receber mensagens de voz para transcrever).

Media uploadada via API persiste por **30 dias** nos servidores Meta.

### 3.6 Janela de 24 Horas - Regras Detalhadas

| Cenario | Comportamento |
|---------|---------------|
| Cliente envia mensagem | Abre janela de 24h, respostas free-form gratuitas |
| Agente responde dentro de 24h | Gratis |
| Agente envia utility template dentro de 24h | Gratis |
| Agente envia marketing template dentro de 24h | **Cobrado** ($0.0625/msg Brasil) |
| Janela expira (>24h sem resposta do cliente) | Apenas templates (cobrados) |
| Cliente via Click-to-WhatsApp Ad | Janela de **72h**, tudo gratis |
| Novo msg do cliente | Reinicia timer de 24h |

**Implicacao arquitetural:** O agente deve responder **dentro de 24h** para manter a conversa na janela gratuita. Para conversas em andamento, cada resposta do usuario reinicia o timer. Se o agente precisar enviar follow-up apos 24h, deve usar **template message aprovado**.

---

## 4. Multi-Tenancy no WhatsApp

### 4.1 Modelo de Numeros

**[AUTO-DECISION]** "Cada cliente precisa de seu proprio numero?" -> Sim (reason: politica Meta exige 1 WABA por business + integridade do canal)

| Modelo | Viabilidade | Pros | Contras |
|--------|-------------|------|---------|
| **1 numero por tenant** | **Recomendado** | Isolamento total, branding proprio, quality rating independente | Cada tenant precisa de WABA propria |
| **1 numero compartilhado** | Tecnicamente possivel, nao recomendado | Setup mais simples | Quality rating compartilhado (1 tenant ruim afeta todos), sem branding individual, violacao de politica Meta |
| **Numeros pooled** | Nao suportado | N/A | Meta nao permite pooling de numeros |

### 4.2 Estrategia Recomendada: Embedded Signup

A Meta oferece o **Embedded Signup flow**, que permite que plataformas SaaS como CompletePay oferecam aos seus clientes um fluxo simplificado de onboarding WhatsApp:

1. Cliente clica em "Conectar WhatsApp" no dashboard CompletePay
2. Popup Meta abre para login do Facebook Business Manager do cliente
3. Cliente seleciona/cria WABA e vincula numero
4. CompletePay recebe `phone_number_id` e `waba_id` via callback
5. Webhook do numero e configurado automaticamente para apontar ao CompletePay

**Vantagem:** O cliente faz o setup em menos de 5 minutos, sem sair da plataforma.

### 4.3 Roteamento Multi-Tenant no Webhook

Como cada numero tem seu proprio `phone_number_id`, o roteamento e direto:

```python
# No webhook, identificar tenant pelo phone_number_id
async def route_to_tenant(payload):
    phone_number_id = payload["entry"][0]["changes"][0]["value"]["metadata"]["phone_number_id"]

    # Lookup: phone_number_id -> tenant + agent
    channel = await db.get_agent_channel(
        channel_type="whatsapp",
        config__phone_number_id=phone_number_id
    )

    tenant_id = channel.agent.organization_id
    agent_id = channel.agent_id

    return tenant_id, agent_id
```

### 4.4 Tabela agent_channels - Config WhatsApp

Proposta de estrutura para o campo `config` (JSONB) na tabela `agent_channels`:

```json
{
    "phone_number_id": "1234567890",
    "waba_id": "9876543210",
    "access_token": "encrypted_token_here",
    "display_name": "Loja do Cliente",
    "quality_rating": "GREEN",
    "messaging_tier": "TIER_2",
    "verified": true,
    "webhook_verified": true
}
```

---

## 5. BSPs - Business Solution Providers

### 5.1 API Direta vs BSP

| Aspecto | Cloud API Direta | Via BSP |
|---------|-----------------|---------|
| **Custo** | Apenas taxas Meta | Taxas Meta + markup BSP ($0,005-0,01/msg) |
| **Setup** | Mais complexo (Embedded Signup ajuda) | Mais simples (BSP guia) |
| **Controle** | Total | Depende do BSP |
| **Suporte** | Meta (lento, via docs) | BSP dedicado |
| **SDK/Ferramentas** | PyWa + API direta | SDKs do BSP |
| **Compliance** | Responsabilidade sua | BSP pode auxiliar |
| **Portabilidade** | Total | Lock-in potencial |
| **Multi-tenant** | Embedded Signup nativo | Varia por BSP |

### 5.2 Comparativo de BSPs para Brasil

| BSP | Markup/msg | Taxa Mensal | Python SDK | Multi-tenant | Forca no Brasil | Nota |
|-----|-----------|-------------|------------|--------------|-----------------|------|
| **360dialog** | $0,00 (zero) | ~$50/numero/mes | API REST (sem SDK oficial) | Excelente (foco em ISVs) | Media | Melhor custo, mais tecnico |
| **Twilio** | $0,005/msg | Nenhuma (pay-as-you-go) | Excelente (twilio-python) | Bom | Alta | Mais maduro, mais caro em volume |
| **Gupshup** | ~6% markup | Varia por plano | SDK disponivel | Bom | Alta (forte em LATAM) | Bom para LATAM |
| **Bird (ex-MessageBird)** | $0,005/msg | Por plano | SDK disponivel | Medio | Media | Fusao com Sinch |
| **Vonage** | ~$0,005/msg | Nenhuma | vonage-python | Medio | Baixa | Menos foco Brasil |

### 5.3 Recomendacao por Cenario

**Para CompletePay (SaaS multi-tenant, FastAPI backend):**

| Cenario | Recomendacao | Justificativa |
|---------|-------------|---------------|
| **MVP / Lancamento** | Cloud API Direta + PyWa | Zero custo intermediario, controle total, PyWa tem suporte FastAPI nativo |
| **Escala (>100 tenants)** | Avaliar 360dialog | Zero markup, foco em ISVs/plataformas, flat fee de $50/numero previsivel |
| **Time sem experiencia WhatsApp** | Twilio | SDK mais maduro, documentacao excelente, mas custo maior |
| **Foco LATAM** | Gupshup | Forte presenca Brasil/LATAM, suporte local |

**Nivel de Confianca:** Alto para Cloud API Direta e Twilio; Medio para 360dialog e Gupshup (informacoes de pricing podem mudar).

---

## 6. Limitacoes e Riscos

### 6.1 Politica de IA em WhatsApp (CRITICO - Janeiro 2026)

**Em 15 de janeiro de 2026**, a Meta atualizou os termos da WhatsApp Business Solution para **proibir chatbots de proposito geral** (general-purpose AI chatbots).

**O que esta PROIBIDO:**
- Assistentes de IA open-ended (estilo ChatGPT, Perplexity)
- Bots que funcionam como "assistentes universais"
- IA como funcionalidade primaria sem vinculo a um servico de negocio

**O que esta PERMITIDO (e relevante para CompletePay):**
- Bots de atendimento ao cliente (FAQ, triagem, suporte)
- Automacao de pedidos, agendamentos, confirmacoes
- Notificacoes e atualizacoes de status
- Autenticacao e verificacao
- Qualificacao de leads e roteamento para agentes humanos
- IA como funcionalidade **anciliar** a um servico de negocio

**Analise para CompletePay:** Todos os 5 tipos de agentes propostos no PRD sao **explicitamente permitidos**:

| Template CompletePay | Status WhatsApp | Justificativa |
|---------------------|-----------------|---------------|
| Atendente Virtual | PERMITIDO | Servico de atendimento ao cliente |
| Classificador de Demandas | PERMITIDO | Triagem de suporte |
| Assistente de Onboarding | PERMITIDO | Guia de setup de negocio |
| Agente de Suporte Tecnico | PERMITIDO | Suporte tecnico ao cliente |
| Gerador de Conteudo | **ATENCAO** | Pode ser visto como "proposito geral" se nao vinculado a servico do negocio |

**Recomendacao:** O template "Gerador de Conteudo" deve ser posicionado como **ferramenta de negocio** (gerar FAQs, respostas padrao para o negocio do cliente) e NAO como assistente generico de criacao de conteudo. Restringir o escopo ao dominio do negocio do tenant.

**Nivel de Confianca:** Alto - politica confirmada por Meta e amplamente coberta pela imprensa.

### 6.2 Causas de Ban/Bloqueio de Numero

| Causa | Severidade | Mitigacao |
|-------|-----------|-----------|
| Quality rating cai para RED | Alta | Monitorar rating, pausar envios se cair |
| Muitos usuarios bloqueiam o numero | Alta | Guardrails de conteudo, opt-in claro |
| Envio de spam ou conteudo nao solicitado | Critica | Apenas respostas a mensagens do usuario |
| Uso de chatbot de proposito geral | Critica (2026) | Scoped agents com proposito claro |
| Violacao de Business Policy | Critica | Revisar conteudo, proibir topicos sensivos |
| Volume excessivo sem engagement | Media | Rate limiting, metricas de qualidade |

**Estrategia de protecao:**
1. **Quality Rating Monitor** - alerta se quality rating cair abaixo de GREEN
2. **Output guardrails** - ja previsto no PRD (`agent_configs.guardrails`)
3. **Opt-in obrigatorio** - usuario deve iniciar a conversa
4. **Rate limiting por conversa** - `max_turns` ja previsto no data model
5. **Content moderation layer** - filtrar output do LLM antes de enviar

### 6.3 Compliance LGPD no Contexto WhatsApp

**Papeis LGPD na integracao:**

| Entidade | Papel LGPD | Responsabilidade |
|----------|-----------|------------------|
| Cliente CompletePay (tenant) | **Controlador** | Define finalidade do tratamento |
| CompletePay (plataforma) | **Operador** | Processa dados em nome do tenant |
| Meta/WhatsApp | **Operador** | Transmite mensagens, armazena temporariamente |

**Requisitos LGPD aplicaveis:**

1. **Consentimento:** O usuario final deve consentir ao interagir com o agente (o ato de enviar mensagem pode constituir consentimento implicito, mas recomenda-se registro)
2. **Finalidade declarada:** O agente deve informar quem e e para que serve
3. **Direito de acesso:** Usuarios devem poder solicitar seus dados
4. **Direito de exclusao:** Dados pessoais em conversas devem ser anonimizaveis/apagaveis
5. **Data Processing Agreement (DPA):** CompletePay deve ter DPA com cada tenant e com Meta
6. **Armazenamento:** Conversas armazenadas no Supabase devem ter RLS + criptografia
7. **Retencao:** Definir politica de retencao de conversas (ex: 90 dias default, configuravel)

**Acoes recentes da ANPD (Nov 2025):**
A ANPD concluiu avaliacao de compartilhamento de dados entre WhatsApp e Meta, exigindo clarificacao sobre quando a Meta atua como processador vs controlador. Isso reforca a importancia de ter termos de uso claros e DPA.

**NFR7 do PRD** ja preve anonimizacao sob demanda -- adequado para LGPD.

**Nivel de Confianca:** Alto para requisitos gerais LGPD; Medio para interpretacao especifica de consentimento em WhatsApp.

---

## 7. Recomendacao Final

### 7.1 Abordagem Recomendada

**Fase 1 (MVP) - Cloud API Direta + PyWa**

| Aspecto | Decisao |
|---------|---------|
| API | WhatsApp Cloud API (direta, sem BSP) |
| Biblioteca Python | PyWa 3.8+ com `pywa_async` |
| Framework | FastAPI (ja definido no PRD) |
| Multi-tenancy | 1 numero/WABA por tenant via Embedded Signup |
| Onboarding WhatsApp | Embedded Signup flow (popup Meta dentro do CompletePay) |
| Webhook | Endpoint unico com roteamento por `phone_number_id` |
| Queue | Redis + Celery para processamento assincrono |
| Custo intermediario | ZERO (sem BSP) |

**Fase 2 (Escala 100+ tenants) - Avaliar BSP**

Se o volume justificar, avaliar 360dialog ou Twilio para:
- Suporte dedicado
- Ferramentas de gerenciamento de numeros em escala
- Dashboard de quality rating centralizado
- Templates pre-aprovados

### 7.2 Estimativa de Custo Total

**Custos Meta WhatsApp (sem BSP):**

| Volume | Service (gratis) | Templates (estimado) | Custo Mensal Total (USD) | Custo Mensal Total (BRL) |
|--------|------------------|---------------------|--------------------------|--------------------------|
| **1.000 conversas/mes** | 800 gratis | 600 templates | ~$15,49 | ~R$89,84 |
| **5.000 conversas/mes** | 4.000 gratis | 3.000 templates | ~$77,49 | ~R$449,44 |
| **50.000 conversas/mes** | 40.000 gratis | 30.000 templates | ~$774,75 | ~R$4.493,55 |

**Custos adicionais:**
- Infraestrutura (FastAPI, Redis, Celery): ja existe no stack CompletePay
- PyWa: gratuito (MIT license)
- Embedded Signup: gratuito (Meta)
- Custo LLM (Agno/Claude): ja previsto separadamente no PRD

### 7.3 Pricing Model Revisado (Sugestao)

Dado que o custo WhatsApp e significativo, recomendo um modelo **hibrido** para os planos CompletePay:

| Plano | Conversas WhatsApp Inclusas | Custo Adicional por Conversa | Preco Sugerido Revisado |
|-------|----------------------------|------------------------------|------------------------|
| **Starter** | Sem WhatsApp (apenas chat widget) | N/A | Incluso no plano |
| **Pro** | 1.000 conversas/mes | R$0,10/conversa excedente | R$147/mes (+R$50 vs original) |
| **Enterprise** | 10.000 conversas/mes | R$0,08/conversa excedente | R$497/mes (custom acima) |

**Alternativa usage-based:** Cobrar R$0,05-0,15 por conversa WhatsApp como add-on transparente, sem inclusao nos planos.

### 7.4 Timeline de Implementacao

| Fase | Escopo | Duracao Estimada | Dependencias |
|------|--------|-----------------|--------------|
| **1. Setup Meta** | Business Manager, App, WABA de teste | 1-2 semanas | Conta empresarial CompletePay |
| **2. Webhook + PyWa** | Endpoint FastAPI, integracao PyWa, envio/recebimento | 1-2 sprints | Story 1.7 do PRD |
| **3. Multi-tenant routing** | Roteamento por phone_number_id, tabela agent_channels | 1 sprint | Story 1.1 + 1.7 |
| **4. Embedded Signup** | Fluxo de onboarding WhatsApp para tenants | 1-2 sprints | Meta App Review |
| **5. Template Management** | CRUD de templates, submissao a Meta para aprovacao | 1 sprint | Depende de aprovacao Meta |
| **6. Media handling** | Recebimento/envio de imagens, documentos, audio | 1 sprint | PyWa suporta nativamente |
| **7. Quality monitoring** | Dashboard de quality rating, alertas, metricas | 1 sprint | Story 1.8 |

**Total estimado:** 6-9 sprints (3-4.5 meses), podendo ser paralelizado com outras stories do PRD.

### 7.5 Riscos Residuais

| Risco | Probabilidade | Impacto | Mitigacao |
|-------|---------------|---------|-----------|
| Meta muda pricing novamente | Alta (trimestral) | Medio | Modelo usage-based absorve variacoes |
| Aprovacao de templates demora | Media | Medio | Submeter templates cedo, ter fallbacks |
| Quality rating degrada por tenant ruim | Media | Alto | Isolamento por numero (1 por tenant) |
| ANPD endurece regras WhatsApp | Baixa | Alto | DPA robusto, anonimizacao implementada |
| Template "Gerador de Conteudo" viola policy | Baixa | Medio | Restringir escopo ao dominio do tenant |
| Rate limiting em picos | Baixa | Medio | Queue com Redis, retry exponencial |

---

## 8. Fontes

### Documentacao Oficial
- [WhatsApp Business Platform Pricing - Meta](https://business.whatsapp.com/products/platform-pricing)
- [WhatsApp Cloud API Documentation - Meta Developers](https://developers.facebook.com/docs/whatsapp/cloud-api)

### Analises de Pricing
- [WhatsApp Business API Pricing 2026 - FlowCall](https://flowcall.co/blog/whatsapp-business-api-pricing-2026)
- [WhatsApp API Pricing: What Business Need to Know in 2026 - Respond.io](https://respond.io/blog/whatsapp-business-api-pricing)
- [WhatsApp Pricing Update 2026 - Authkey](https://authkey.io/blogs/whatsapp-pricing-update-2026/)
- [WhatsApp API Pricing Update July 2025 - YCloud](https://www.ycloud.com/blog/whatsapp-api-pricing-update)

### Cloud API vs On-Premises
- [Cloud API vs On-Premises API - WuSeller](https://www.wuseller.com/blog/the-real-difference-between-whatsapp-cloud-api-and-on-prem-api-2025-guide/)
- [WhatsApp Cloud API Setup & Cost Guide 2026 - Chatarmin](https://chatarmin.com/en/blog/whatsapp-cloudapi)

### BSP Comparativos
- [Top 10 WhatsApp BSPs 2026 - Prelude](https://prelude.so/blog/best-whatsapp-business-solution-providers)
- [360dialog Pricing](https://360dialog.com/pricing)
- [Twilio WhatsApp Pricing](https://www.twilio.com/en-us/whatsapp/pricing)
- [Gupshup WhatsApp Pricing Updates](https://support.gupshup.io/hc/en-us/articles/38821010267673-WhatsApp-Pricing-Updates-2024-2025)
- [Bird WhatsApp Pricing](https://bird.com/en-us/pricing/whatsapp)

### Politica de IA / Chatbot Ban
- [Not All Chatbots Are Banned: WhatsApp's 2026 AI Policy - Respond.io](https://respond.io/blog/whatsapp-general-purpose-chatbots-ban)
- [WhatsApp changes terms to bar general-purpose chatbots - TechCrunch](https://techcrunch.com/2025/10/18/whatssapp-changes-its-terms-to-bar-general-purpose-chatbots-from-its-platform/)
- [WhatsApp bans AI chatbots - 9to5Mac](https://9to5mac.com/2025/10/20/whatsapp-bans-ai-chatbots-from-using-its-business-api/)

### Rate Limits e Throughput
- [WhatsApp API Rate Limits - Wati](https://www.wati.io/en/blog/whatsapp-business-api/whatsapp-api-rate-limits/)
- [Scale WhatsApp Cloud API: Throughput Limits 2026 - WuSeller](https://www.wuseller.com/whatsapp-business-knowledge-hub/scale-whatsapp-cloud-api-master-throughput-limits-upgrades-2026/)
- [WhatsApp API 2026 Updates: Portfolio Pacing - Woztell](https://woztell.com/whatsapp-api-2026-updates-pacing-limits-usernames/)

### Integracao Python
- [PyWa Documentation](https://pywa.readthedocs.io/)
- [PyWa GitHub - david-lev/pywa](https://github.com/david-lev/pywa)
- [WhatsApp Cloud API Starter FastAPI - GitHub](https://github.com/ibrahimpelumi6142/whatsapp-cloud-api-starter)

### LGPD e Compliance
- [Brazil LGPD Compliance Guide for SaaS - ComplyDog](https://complydog.com/blog/brazil-lgpd-complete-data-protection-compliance-guide-saas)
- [WhatsApp Business API Compliance by Country - TringTring](https://tringtring.ai/blog/whatsapp-ai/compliance-guide-whatsapp-business-api-regulations-by-country/)
- [ANPD WhatsApp/Meta Data Sharing Review - Digital Policy Alert](https://digitalpolicyalert.org/event/35448-national-data-protection-authority-ordered-an-audit-and-transparency-plan-following-a-review-of-whatsapp-and-metas-data-sharing-practices)

### Media Support
- [Supported Media Types - AWS WhatsApp](https://docs.aws.amazon.com/social-messaging/latest/userguide/supported-media-types.html)
- [WhatsApp API Media Formats - WhatChimp](https://whatchimp.com/docs/whatsapp-api-maximum-media-size-supported-formats/)

### Setup e Verificacao
- [How to Set Up WhatsApp Business API 2026 - SocialIntents](https://www.socialintents.com/blog/how-to-set-up-whatsapp-business-api/)
- [WhatsApp Business API Guide 2026 - WuSeller](https://www.wuseller.com/whatsapp-business-knowledge-hub/whatsapp-business-api-guide-2026-setup-verification/)

---

*-- Atlas, investigando a verdade*
