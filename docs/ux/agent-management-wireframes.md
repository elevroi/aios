# Agent Management Platform - Wireframes & UX Specification

**Produto:** CompletePay - Agent Management
**Autor:** Uma (UX Design Expert)
**Data:** 2026-02-14
**Fidelidade:** Mid-Fi (ASCII wireframes + component mapping + interaction specs)
**PRD Referencia:** `docs/prd-agent-management.md`
**Status:** v1.0

---

## Table of Contents

1. [Information Architecture](#1-information-architecture)
2. [Navigation & Layout System](#2-navigation--layout-system)
3. [Screen 1: Agent List (Dashboard)](#3-screen-1-agent-list-dashboard)
4. [Screen 2: Agent Creator Wizard](#4-screen-2-agent-creator-wizard)
5. [Screen 3: Agent Editor](#5-screen-3-agent-editor)
6. [Screen 4: Agent Playground](#6-screen-4-agent-playground)
7. [Screen 5: Conversations](#7-screen-5-conversations)
8. [Screen 6: Analytics](#8-screen-6-analytics)
9. [Screen 7: Knowledge Base Manager](#9-screen-7-knowledge-base-manager)
10. [Screen 8: Channel Config](#10-screen-8-channel-config)
11. [Screen 9: Handoff Rules](#11-screen-9-handoff-rules)
12. [Global Patterns](#12-global-patterns)
13. [Component Inventory (Atomic Design)](#13-component-inventory-atomic-design)
14. [Responsive Considerations](#14-responsive-considerations)
15. [Accessibility Checklist](#15-accessibility-checklist)

---

## 1. Information Architecture

### 1.1 Site Map

```
/dashboard/agents                         <- Agent List (Screen 1)
/dashboard/agents/new                     <- Agent Creator Wizard (Screen 2)
/dashboard/agents/:id                     <- Agent Editor (Screen 3)
/dashboard/agents/:id/playground          <- Agent Playground (Screen 4)
/dashboard/agents/:id/conversations       <- Conversations (Screen 5)
/dashboard/agents/:id/analytics           <- Analytics (Screen 6)
/dashboard/agents/:id/knowledge-base      <- Knowledge Base Manager (Screen 7)
/dashboard/agents/:id/channels            <- Channel Config (Screen 8)
/dashboard/agents/:id/handoff             <- Handoff Rules (Screen 9)
```

### 1.2 Navigation Hierarchy

```
Sidebar Principal (CompletePay)
|
+-- Dashboard
+-- Pagamentos
+-- Clientes
+-- Agentes  <--  Entry point
|   |
|   +-- Lista de Agentes (default view)
|   +-- Novo Agente (wizard)
|   +-- [Agent Selecionado]
|       |
|       +-- Editor (tabs internas)
|       +-- Playground
|       +-- Conversas
|       +-- Analytics
|       +-- Knowledge Base
|       +-- Canais
|       +-- Regras de Handoff
|
+-- Configuracoes
```

### 1.3 Primary User Flow

```
[Agent List]
     |
     +-- [+ Novo Agente] --------> [Wizard: Step 1 - Categoria]
                                        |
                                   [Wizard: Step 2 - Template]
                                        |
                                   [Wizard: Step 3 - Personalizacao]
                                        |
                                   [Wizard: Step 4 - Review]
                                        |
                                   [Criar Agente]
                                        |
                                   [Agent Editor] -------> [Upload KB]
                                        |                       |
                                   [Playground] <-----------+
                                        |
                                   [Satisfeito?]
                                     /      \
                                   Sim       Nao
                                    |         |
                              [Config Canal] [Volta ao Editor]
                                    |
                              [Publicar]
                                    |
                              [Agent Ativo na Lista]
```

### 1.4 Secondary Flows

```
[Agent List] --> [Card Menu] --> Pausar/Ativar (inline toggle)
                            --> Editar (vai pro Editor)
                            --> Duplicar (cria copia com sufixo "-copia")
                            --> Excluir (dialog confirmacao)

[Agent Editor] --> [Tab Canais] --> [Configurar Widget] --> [Copiar Embed Code]
                                --> [Conectar WhatsApp] --> [QR Code Flow]
                                --> [Configurar Email] --> [Setup Inbox]

[Conversations] --> [Selecionar Conversa] --> [Ver Detalhe] --> [Exportar CSV]

[Analytics] --> [Mudar Periodo] --> [Comparar Agentes] --> [Ver Top Perguntas]
```

---

## 2. Navigation & Layout System

### 2.1 Shell Layout (Todas as telas de Agentes)

```
+--+------------------------------------------------------------------+
|  |  Breadcrumb: Agentes > [Agent Name] > [Section]     [User Menu]  |
|S |------------------------------------------------------------------+
|I |                                                                   |
|D |                                                                   |
|E |                                                                   |
|B |                         CONTENT AREA                              |
|A |                                                                   |
|R |                      (cada tela abaixo)                           |
|  |                                                                   |
|  |                                                                   |
|  |                                                                   |
+--+------------------------------------------------------------------+
```

### 2.2 Agent Sub-Navigation (dentro de um agente)

Ao entrar em um agente especifico, o conteudo usa uma **horizontal tab bar** no topo da content area:

```
+------------------------------------------------------------------+
| <- Voltar para lista                                              |
|                                                                   |
| [Avatar] Agent Name                              [Status Badge]   |
|          Categoria: Atendimento                  [Testar] [...]   |
|                                                                   |
| [Editor] [Playground] [Conversas] [Analytics] [KB] [Canais] [HR] |
| ================================================================ |
|                                                                   |
|                     TAB CONTENT AREA                              |
|                                                                   |
+------------------------------------------------------------------+
```

**shadcn/ui components:** `Tabs`, `TabsList`, `TabsTrigger`, `TabsContent`

#### 2.2.1 Estilo visual (padrão Dashboard)

O menu secundário do agente **deve seguir o mesmo padrão** do menu secundário do Dashboard (ex.: ProjectTabs), para consistência visual em toda a aplicação. Não usar estilo alternativo (pill/rounded no item ativo, badges de contagem nas abas).

| Aspecto | Especificação |
|--------|----------------|
| **Fundo da barra** | Preto sólido `#000000` (token `--bg-base` do Design System) |
| **Separador superior** | Linha horizontal fina cinza escura acima da barra |
| **Cada item** | Ícone (Lucide) à esquerda + texto à direita, espaçamento uniforme |
| **Item ativo** | Ícone e texto brancos (`#FFFFFF` / `--text-primary`); **indicador:** linha horizontal branca fina abaixo do ícone+texto, cobrindo a largura do item |
| **Itens inativos** | Ícone e texto cinza claro (`--text-secondary`); sem linha inferior |
| **Badges/contadores** | Não usar nas abas do menu; reservar para conteúdo da página quando necessário |

Referência de tokens: `docs/pt/architecture/dashboard-architecture.md` (Design System).

---

## 3. Screen 1: Agent List (Dashboard)

### 3.1 Wireframe

```
+--+------------------------------------------------------------------+
|  |  Agentes                                                          |
|S |                                                                   |
|I |  +--[Search: Buscar agentes...]----+  [Categoria v] [Status v]   |
|D |                                                                   |
|E |  [+ Novo Agente]                             Mostrando 6 agentes |
|B |                                                                   |
|A |  +---------------------+  +---------------------+  +------------+|
|R |  | [icon] Atendimento  |  | [icon] Triagem      |  | [icon] On..|
|  |  |                     |  |                     |  |            ||
|  |  | Atendente Virtual   |  | Classificador       |  | Assistente||
|  |  | ................... |  | ................... |  | ..........||
|  |  |                     |  |                     |  |            ||
|  |  | [*] Ativo           |  | [*] Ativo           |  | [o] Draft ||
|  |  |                     |  |                     |  |            ||
|  |  | Conversas: 142      |  | Conversas: 89       |  | Conversas:||
|  |  | Resolucao: 78%      |  | Resolucao: 92%      |  |    0      ||
|  |  | CSAT: 4.2/5         |  | CSAT: 4.5/5         |  |           ||
|  |  |                     |  |                     |  |            ||
|  |  | [Editar] [Testar] ..|  | [Editar] [Testar] ..|  | [Editar] .||
|  |  +---------------------+  +---------------------+  +------------+|
|  |                                                                   |
|  |  +---------------------+  +---------------------+  +------------+|
|  |  | [icon] Suporte      |  | [icon] Conteudo     |  | [icon] Cus.||
|  |  |                     |  |                     |  |            ||
|  |  | Suporte Tecnico     |  | Gerador FAQ         |  | Vendas Bot||
|  |  | ................... |  | ................... |  | ..........||
|  |  |                     |  |                     |  |            ||
|  |  | [!] Pausado         |  | [*] Ativo           |  | [*] Ativo ||
|  |  |                     |  |                     |  |            ||
|  |  | Conversas: 234      |  | Conversas: 45       |  | Conversas:||
|  |  | Resolucao: 65%      |  | Resolucao: --       |  |   312     ||
|  |  | CSAT: 3.8/5         |  | CSAT: --            |  | CSAT: 4.0 ||
|  |  |                     |  |                     |  |            ||
|  |  | [Editar] [Testar] ..|  | [Editar] [Testar] ..|  | [Editar] .||
|  |  +---------------------+  +---------------------+  +------------+|
|  |                                                                   |
+--+------------------------------------------------------------------+
```

### 3.2 Agent Card Detail

```
+---------------------------------------+
| [Category Icon]  Category Label       |
|                                 [...] | <-- DropdownMenu (Duplicar, Excluir)
| Agent Name                            |
| Short description or greeting msg...  |
|                                       |
| [Status Badge: Ativo/Draft/Pausado]   |
|                                       |
| +-----------+ +---------+ +---------+|
| | 142       | | 78%     | | 4.2     ||
| | Conversas | | Resoluc.| | CSAT    ||
| +-----------+ +---------+ +---------+|
|                                       |
| [Editar]  [Testar]             [...] |
+---------------------------------------+
```

### 3.3 Empty State

```
+------------------------------------------------------------------+
|                                                                    |
|                    [Illustration: Robot waving]                     |
|                                                                    |
|                  Nenhum agente criado ainda                         |
|                                                                    |
|        Crie seu primeiro agente de IA para automatizar              |
|         o atendimento dos seus clientes.                           |
|                                                                    |
|                  [+ Criar Primeiro Agente]                          |
|                                                                    |
|   Categorias disponiveis:                                          |
|   [Atendimento] [Triagem] [Onboarding] [Suporte] [Conteudo]       |
|                                                                    |
+------------------------------------------------------------------+
```

### 3.4 Loading State

```
+---------------------+  +---------------------+  +---------------------+
| [Skeleton Block]    |  | [Skeleton Block]    |  | [Skeleton Block]    |
| [Skeleton Line]     |  | [Skeleton Line]     |  | [Skeleton Line]     |
| [Skeleton Line sm]  |  | [Skeleton Line sm]  |  | [Skeleton Line sm]  |
|                     |  |                     |  |                     |
| [Skeleton Badge]    |  | [Skeleton Badge]    |  | [Skeleton Badge]    |
|                     |  |                     |  |                     |
| [Skel] [Skel] [Sk]  |  | [Skel] [Skel] [Sk]  |  | [Skel] [Skel] [Sk]  |
|                     |  |                     |  |                     |
| [Skel Btn] [Skel B] |  | [Skel Btn] [Skel B] |  | [Skel Btn] [Skel B] |
+---------------------+  +---------------------+  +---------------------+
```

### 3.5 Component Mapping

| Element | shadcn/ui Component | Variant/Props |
|---------|-------------------|---------------|
| Page Container | `<PageLayout>` | -- |
| Search | `<Input>` | `type="search"`, with `Search` icon |
| Category Filter | `<Select>` | Options: Todas, Atendimento, Triagem, Onboarding, Suporte, Conteudo, Custom |
| Status Filter | `<Select>` | Options: Todos, Ativo, Draft, Pausado, Arquivado |
| New Agent Button | `<Button>` | `variant="default"`, with `Plus` icon |
| Agent Card | `<Card>` | Custom layout with `CardHeader`, `CardContent`, `CardFooter` |
| Status Badge | `<Badge>` | `variant="default"` (ativo=green), `variant="secondary"` (draft), `variant="outline"` (pausado) |
| Metrics | Custom stat molecule | Label + Value |
| Card Actions | `<Button>` | `variant="ghost"` for Editar, `variant="outline"` for Testar |
| More Menu | `<DropdownMenu>` | Items: Duplicar, Excluir |
| Delete Confirm | `<AlertDialog>` | Destructive confirmation |
| Empty State | Custom molecule | Illustration + text + CTA |
| Skeleton | `<Skeleton>` | Card-shaped skeleton |
| Grid Layout | CSS Grid | `grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6` |

### 3.6 Interaction Patterns

| Action | Behavior | Feedback |
|--------|----------|----------|
| Click "Novo Agente" | Navigate to `/dashboard/agents/new` | -- |
| Click card "Editar" | Navigate to `/dashboard/agents/:id` | -- |
| Click card "Testar" | Navigate to `/dashboard/agents/:id/playground` | -- |
| Click "Duplicar" | API call, add new card with toast | `<Toast>` "Agente duplicado com sucesso" |
| Click "Excluir" | `<AlertDialog>` confirmation | If confirmed: remove card + `<Toast>` "Agente excluido" |
| Toggle status (pausar/ativar) | API call, update badge | Optimistic UI update + `<Toast>` |
| Search input | Client-side filter on agent name | Debounced 300ms |
| Filter by category/status | Client-side filter | Instant, URL params updated |

---

## 4. Screen 2: Agent Creator Wizard

### 4.1 Wizard Shell

```
+------------------------------------------------------------------+
|                                                                    |
|  <- Cancelar                                    Criar Novo Agente  |
|                                                                    |
|  +----+     +----+     +----+     +----+                          |
|  | 1  |-----|  2 |-----|  3 |-----|  4 |                          |
|  |Cat.|     |Tmpl|     |Pers|     |Rev.|                          |
|  +----+     +----+     +----+     +----+                          |
|  Categoria  Template   Personaliz. Revisao                        |
|                                                                    |
|  ============================================================     |
|                                                                    |
|                    STEP CONTENT AREA                               |
|                                                                    |
|  ============================================================     |
|                                                                    |
|                              [Voltar]  [Proximo ->]               |
|                                                                    |
+------------------------------------------------------------------+
```

### 4.2 Step 1: Selecao de Categoria

```
|  ============================================================     |
|                                                                    |
|  Escolha a categoria do seu agente                                 |
|  Cada categoria vem com templates otimizados para o caso de uso    |
|                                                                    |
|  +------------------+  +------------------+  +------------------+ |
|  |                  |  |                  |  |                  | |
|  |   [Headset]      |  |   [Filter]       |  |   [UserPlus]     | |
|  |                  |  |                  |  |                  | |
|  |  Atendimento     |  |  Triagem         |  |  Onboarding      | |
|  |                  |  |                  |  |                  | |
|  |  Responde        |  |  Classifica e    |  |  Guia novos      | |
|  |  perguntas       |  |  prioriza        |  |  clientes pelo   | |
|  |  frequentes      |  |  solicitacoes    |  |  setup inicial    | |
|  |                  |  |                  |  |                  | |
|  +------------------+  +------------------+  +------------------+ |
|                                                                    |
|  +------------------+  +------------------+  +------------------+ |
|  |                  |  |                  |  |                  | |
|  |   [LifeBuoy]     |  |   [FileText]     |  |   [Settings]     | |
|  |                  |  |                  |  |                  | |
|  |  Suporte         |  |  Conteudo        |  |  Custom          | |
|  |                  |  |                  |  |                  | |
|  |  Resolve         |  |  Cria textos,    |  |  Comece do zero  | |
|  |  problemas       |  |  FAQs e          |  |  com config      | |
|  |  tecnicos        |  |  respostas       |  |  personalizada   | |
|  |                  |  |                  |  |                  | |
|  +------------------+  +------------------+  +------------------+ |
|                                                                    |
|  ============================================================     |
```

### 4.3 Step 2: Selecao de Template

```
|  ============================================================     |
|                                                                    |
|  Escolha um template para Atendimento                              |
|  Templates vem com instrucoes, tom e configuracoes pre-definidas   |
|                                                                    |
|  +--------------------------------------------------------------+ |
|  |  [*] Atendente Virtual                          Recomendado   | |
|  |                                                               | |
|  |  Responde perguntas frequentes e direciona clientes para o    | |
|  |  setor correto. Ideal para empresas com FAQ extenso.          | |
|  |                                                               | |
|  |  Tom: Profissional  |  Idioma: PT-BR  |  Model: Speed        | |
|  |                                                               | |
|  |  Preview do comportamento:                                    | |
|  |  +--------------------------------------------------------+  | |
|  |  | Usuario: Qual o horario de funcionamento?               |  | |
|  |  | Agente: Nosso horario e de segunda a sexta, das 9h as   |  | |
|  |  |         18h. Aos sabados, das 9h as 13h. Posso ajudar   |  | |
|  |  |         com mais alguma coisa?                          |  | |
|  |  +--------------------------------------------------------+  | |
|  +--------------------------------------------------------------+ |
|                                                                    |
|  +--------------------------------------------------------------+ |
|  |  [ ] Atendente Multilingue                                    | |
|  |                                                               | |
|  |  Atende em multiplos idiomas, detecta automaticamente a       | |
|  |  lingua do cliente. Ideal para empresas internacionais.       | |
|  |                                                               | |
|  |  Tom: Formal  |  Idioma: Multi  |  Model: Quality            | |
|  +--------------------------------------------------------------+ |
|                                                                    |
|  +--------------------------------------------------------------+ |
|  |  [ ] Comecar do Zero                                          | |
|  |                                                               | |
|  |  Sem template. Configure tudo manualmente.                    | |
|  +--------------------------------------------------------------+ |
|                                                                    |
|  ============================================================     |
```

### 4.4 Step 3: Personalizacao

```
|  ============================================================     |
|                                                                    |
|  Personalize seu agente                                            |
|                                                                    |
|  Nome do Agente *                                                  |
|  +--------------------------------------------------------------+ |
|  | Atendente Virtual                                             | |
|  +--------------------------------------------------------------+ |
|  O nome que identifica o agente no seu dashboard                   |
|                                                                    |
|  Avatar                                                            |
|  +----------+  [Fazer upload]  ou  [Usar padrao]                  |
|  | [Avatar] |                                                      |
|  | [Image]  |  Formatos: PNG, JPG. Max 2MB.                       |
|  +----------+                                                      |
|                                                                    |
|  Tom de Voz *                                                      |
|  ( ) Formal     - Linguagem corporativa, tratamento por "senhor"   |
|  (*) Profissional - Equilibrado, cordial sem ser informal          |
|  ( ) Casual     - Descontraido, amigavel, usa giros e emoticons    |
|  ( ) Tecnico    - Preciso, usa terminologia tecnica                |
|                                                                    |
|  Mensagem de Boas-Vindas                                           |
|  +--------------------------------------------------------------+ |
|  | Ola! Sou o assistente virtual da {{company_name}}.            | |
|  | Como posso ajudar?                                            | |
|  +--------------------------------------------------------------+ |
|  Use {{company_name}} para inserir o nome da empresa               |
|                                                                    |
|  Instrucoes Iniciais                                               |
|  +--------------------------------------------------------------+ |
|  | - Voce e o atendente virtual da {{company_name}}.             | |
|  | - Responda de forma clara e objetiva.                         | |
|  | - Se nao souber a resposta, consulte a knowledge base.        | |
|  | - Nunca invente informacoes.                                  | |
|  | - Sempre ofereca a opcao de falar com um humano.              | |
|  +--------------------------------------------------------------+ |
|  Pre-preenchido pelo template. Edite conforme necessario.          |
|                                                                    |
|  ============================================================     |
```

### 4.5 Step 4: Revisao

```
|  ============================================================     |
|                                                                    |
|  Revise as configuracoes do seu agente                             |
|                                                                    |
|  +--------------------------------------------------------------+ |
|  |  RESUMO                                                       | |
|  |                                                               | |
|  |  +--------+                                                   | |
|  |  |[Avatar]|  Atendente Virtual                                | |
|  |  +--------+                                                   | |
|  |                                                               | |
|  |  Categoria     Atendimento                          [Editar]  | |
|  |  Template      Atendente Virtual                    [Editar]  | |
|  |  Tom           Profissional                         [Editar]  | |
|  |  Idioma        PT-BR                                          | |
|  |  Modelo        Speed (respostas mais rapidas)                 | |
|  |                                                               | |
|  |  Boas-vindas:                                                 | |
|  |  "Ola! Sou o assistente virtual da {{company_name}}..."       | |
|  |                                                               | |
|  |  Instrucoes:   5 instrucoes configuradas               [Ver]  | |
|  |  Guardrails:   2 topicos proibidos (do template)        [Ver]  | |
|  |                                                               | |
|  +--------------------------------------------------------------+ |
|                                                                    |
|  [i] Apos criar, voce podera adicionar Knowledge Base,             |
|      configurar canais e testar no Playground.                     |
|                                                                    |
|                         [Voltar]  [Criar Agente ->]               |
|                                                                    |
|  ============================================================     |
```

### 4.6 Component Mapping

| Element | shadcn/ui Component | Notes |
|---------|-------------------|-------|
| Step Indicator | Custom molecule | 4 circles with connecting lines, active/completed/pending states |
| Category Cards | `<Card>` | Selectable (radio behavior), `ring-2 ring-primary` when selected |
| Template Radio List | `<RadioGroup>` + `<Card>` | Each option is a card with RadioGroupItem |
| Template Preview Chat | Custom molecule | Mini chat bubbles (read-only) |
| Name Input | `<Input>` + `<Label>` | Required, max 100 chars |
| Avatar Upload | `<Avatar>` + `<Button>` | File input hidden, button triggers |
| Tone Radio | `<RadioGroup>` + `<RadioGroupItem>` | With descriptions |
| Greeting Textarea | `<Textarea>` + `<Label>` | Max 500 chars, helper text |
| Instructions Textarea | `<Textarea>` + `<Label>` | Multi-line, pre-filled from template |
| Review Summary | `<Card>` | Read-only display with edit links |
| Cancel Link | `<Button>` | `variant="ghost"` |
| Back Button | `<Button>` | `variant="outline"` |
| Next Button | `<Button>` | `variant="default"` |
| Create Button | `<Button>` | `variant="default"`, loading state on submit |

### 4.7 Interaction Patterns

| Action | Behavior | Feedback |
|--------|----------|----------|
| Select category | Highlight card with ring, enable "Proximo" | Visual ring + check icon |
| Select template | Show preview, enable "Proximo" | Expand preview area |
| Click "Editar" on review | Jump back to relevant step | Step indicator updates |
| Click "Criar Agente" | API POST, navigate to Agent Editor | Button loading state, then redirect + `<Toast>` "Agente criado" |
| Click "Cancelar" | `<AlertDialog>` "Descartar alteracoes?" | If confirmed: navigate to Agent List |
| Navigate back | Preserve all entered data | Form state kept in memory |

---

## 5. Screen 3: Agent Editor

### 5.1 Wireframe

```
+------------------------------------------------------------------+
| <- Agentes                                                        |
|                                                                   |
| [Avatar] Atendente Virtual                   [Ativo v]            |
|          Atendimento                   [Testar] [Publicar] [...]  |
|                                                                   |
| [Geral] [Instrucoes] [Knowledge Base] [Canais] [Guardrails] [Av] |
| ================================================================ |
```

### 5.2 Tab: Geral

```
| ================================================================ |
|                                                                    |
|  Informacoes Basicas                                               |
|  -----------------------------------------------------------      |
|                                                                    |
|  +-- Col 1 (60%) --------+  +-- Col 2 (40%) ----------------+    |
|  |                        |  |                                |    |
|  |  Nome *                |  |  Avatar                        |    |
|  |  [Atendente Virtual ]  |  |  +----------+                 |    |
|  |                        |  |  | [Avatar] |  [Alterar]      |    |
|  |  Slug                  |  |  +----------+                 |    |
|  |  [atendente-virtual ]  |  |                                |    |
|  |  (auto-gerado)         |  |  Categoria                    |    |
|  |                        |  |  [Atendimento    v]           |    |
|  |  Tom de Voz            |  |                                |    |
|  |  [Profissional   v]    |  |  Idioma                       |    |
|  |                        |  |  [Portugues (BR) v]           |    |
|  +------------------------+  +--------------------------------+    |
|                                                                    |
|  Mensagens                                                         |
|  -----------------------------------------------------------      |
|                                                                    |
|  Mensagem de Boas-Vindas                                           |
|  +--------------------------------------------------------------+ |
|  | Ola! Sou o assistente virtual da CompletePay.                 | |
|  | Como posso ajudar?                                            | |
|  +--------------------------------------------------------------+ |
|                                                                    |
|  Mensagem de Fallback (quando nao sabe responder)                  |
|  +--------------------------------------------------------------+ |
|  | Nao encontrei uma resposta para isso. Vou transferir voce     | |
|  | para um atendente humano.                                     | |
|  +--------------------------------------------------------------+ |
|                                                                    |
|                                                  [Salvar Alteracoes]|
|                                                                    |
| ================================================================ |
```

### 5.3 Tab: Instrucoes

```
| ================================================================ |
|                                                                    |
|  Instrucoes de Comportamento                                       |
|  -----------------------------------------------------------      |
|                                                                    |
|  Defina como o agente deve se comportar. Cada instrucao e uma      |
|  regra que o agente seguira nas conversas.                         |
|                                                                    |
|  +--------------------------------------------------------------+ |
|  | 1. Voce e o atendente virtual da CompletePay.           [x]  | |
|  +--------------------------------------------------------------+ |
|  | 2. Responda de forma clara e objetiva.                   [x]  | |
|  +--------------------------------------------------------------+ |
|  | 3. Se nao souber a resposta, consulte a knowledge base.  [x]  | |
|  +--------------------------------------------------------------+ |
|  | 4. Nunca invente informacoes sobre produtos ou precos.   [x]  | |
|  +--------------------------------------------------------------+ |
|  | 5. Sempre ofereca a opcao de falar com um humano.        [x]  | |
|  +--------------------------------------------------------------+ |
|                                                                    |
|  [+ Adicionar Instrucao]                                           |
|                                                                    |
|  Sugestoes para Atendimento:                                       |
|  +--------------------------------------------------------------+ |
|  | [+] Cumprimente o cliente pelo nome quando disponivel         | |
|  | [+] Limite respostas a 3 paragrafos                           | |
|  | [+] Use bullet points para listas                              | |
|  +--------------------------------------------------------------+ |
|                                                                    |
|                                                  [Salvar Alteracoes]|
| ================================================================ |
```

### 5.4 Tab: Knowledge Base (resumo -- tela completa na Screen 7)

```
| ================================================================ |
|                                                                    |
|  Knowledge Base                                    [Gerenciar ->]  |
|  -----------------------------------------------------------      |
|                                                                    |
|  +--------------------------------------------------------------+ |
|  |  [Drop files here or click to upload]                         | |
|  |                                                               | |
|  |  Formatos: PDF, TXT, MD, CSV  |  Max: 10MB por arquivo       | |
|  +--------------------------------------------------------------+ |
|                                                                    |
|  Documentos (3)                              Usado: 12MB / 50MB   |
|  +--------------------------------------------------------------+ |
|  | [PDF] faq-produtos.pdf     2.3MB  [*] Pronto     14/02  [x]  | |
|  | [TXT] politica-trocas.txt  450KB  [*] Pronto     14/02  [x]  | |
|  | [CSV] tabela-precos.csv    1.1MB  [~] Processando 14/02  [x]  | |
|  +--------------------------------------------------------------+ |
|                                                                    |
|  KB Health: 847 chunks indexados  |  Cobertura: Boa               |
|                                                                    |
|                                                  [Salvar Alteracoes]|
| ================================================================ |
```

### 5.5 Tab: Canais (resumo -- tela completa na Screen 8)

```
| ================================================================ |
|                                                                    |
|  Canais Conectados                                 [Configurar ->] |
|  -----------------------------------------------------------      |
|                                                                    |
|  +---------------------+  +---------------------+  +-------------+|
|  |  [MessageSquare]    |  |  [Smartphone]       |  |  [Mail]     ||
|  |                     |  |                     |  |             ||
|  |  Chat Widget        |  |  WhatsApp           |  |  Email      ||
|  |                     |  |                     |  |             ||
|  |  [Toggle: ON]       |  |  [Toggle: OFF]      |  |  [Toggle:OFF||
|  |  Conectado          |  |  Nao configurado    |  |  Nao config.||
|  |                     |  |                     |  |             ||
|  |  [Configurar]       |  |  [Conectar]         |  |  [Configurar||
|  +---------------------+  +---------------------+  +-------------+|
|                                                                    |
| ================================================================ |
```

### 5.6 Tab: Guardrails

```
| ================================================================ |
|                                                                    |
|  Guardrails de Seguranca                                           |
|  -----------------------------------------------------------      |
|                                                                    |
|  Topicos Proibidos                                                 |
|  O agente evitara esses assuntos e redirecionara a conversa.       |
|                                                                    |
|  [concorrentes] [x]  [informacoes financeiras internas] [x]       |
|  [Add topico... _______________]                                   |
|                                                                    |
|  -----------------------------------------------------------      |
|                                                                    |
|  Respostas Obrigatorias (Triggers)                                 |
|  Quando o agente detectar esses gatilhos, seguira a orientacao.    |
|                                                                    |
|  +--------------------------------------------------------------+ |
|  | Trigger: reclamacao                                           | |
|  | Orientacao: Demonstre empatia e ofereca solucao ou escalacao  | |
|  |                                           [Editar] [Remover]  | |
|  +--------------------------------------------------------------+ |
|  | Trigger: cancelamento                                         | |
|  | Orientacao: Tente reter com beneficios, mas respeite a decisao| |
|  |                                           [Editar] [Remover]  | |
|  +--------------------------------------------------------------+ |
|                                                                    |
|  [+ Adicionar Trigger]                                             |
|                                                                    |
|  -----------------------------------------------------------      |
|                                                                    |
|  Limite de Turnos por Conversa                                     |
|  [15 ___]  turnos (apos o limite, escala para humano)              |
|                                                                    |
|                                                  [Salvar Alteracoes]|
| ================================================================ |
```

### 5.7 Tab: Avancado

```
| ================================================================ |
|                                                                    |
|  Configuracoes Avancadas                                           |
|  -----------------------------------------------------------      |
|                                                                    |
|  Estrategia de Modelo                                              |
|  (*) Quality  - Melhor qualidade de resposta (Claude Sonnet 4.5)   |
|  ( ) Speed    - Respostas mais rapidas (GPT-4.1-mini)              |
|  ( ) Cost     - Menor custo por conversa (GPT-4.1-mini, temp baixo)|
|                                                                    |
|  Temperature                                                       |
|  [---|----o---------]  0.7                                         |
|  0.0  Preciso          1.0  Criativo                               |
|                                                                    |
|  Token Budget Diario                                               |
|  [100,000 ___________] tokens/dia                                  |
|  Estimativa: ~200 conversas/dia com respostas medias               |
|                                                                    |
|  -----------------------------------------------------------      |
|                                                                    |
|  [!] Zona de Perigo                                                |
|                                                                    |
|  [Arquivar Agente]  - Remove de producao, mantem dados             |
|  [Excluir Agente]   - Remove permanentemente (irreversivel)        |
|                                                                    |
|                                                  [Salvar Alteracoes]|
| ================================================================ |
```

### 5.8 Component Mapping

| Element | shadcn/ui Component | Notes |
|---------|-------------------|-------|
| Tab Navigation | `<Tabs>` + `<TabsList>` + `<TabsTrigger>` | Horizontal, scrollable on small screens |
| Form Fields | `<Input>` + `<Label>` + `<FormDescription>` | Using react-hook-form |
| Select Dropdowns | `<Select>` | For tone, language, category |
| Textarea | `<Textarea>` | For messages, instructions |
| Toggle Switches | `<Switch>` | For channel on/off |
| Tag Input (guardrails) | `<Badge>` + `<Input>` | Custom molecule: type + enter adds badge |
| Trigger Cards | `<Card>` | Editable inline |
| Slider (temperature) | `<Slider>` | Range 0.0-1.0, step 0.1 |
| Number Input | `<Input>` | `type="number"` for token budget, turnos |
| Danger Zone | Custom section | Red border, destructive buttons |
| Save Button | `<Button>` | `variant="default"`, sticky bottom or section bottom |
| Status Dropdown | `<Select>` | Draft/Ativo/Pausado, in header |
| Publish Button | `<Button>` | `variant="default"`, changes Draft to Active |

### 5.9 Interaction Patterns

| Action | Behavior | Feedback |
|--------|----------|----------|
| Edit any field | Mark form as dirty, show save button | Save button becomes enabled |
| Click "Salvar" | API PUT, optimistic update | `<Toast>` "Alteracoes salvas" |
| Switch tabs with unsaved changes | `<AlertDialog>` "Salvar alteracoes?" | Save/Discard/Cancel |
| Click "Testar" | Navigate to Playground tab | -- |
| Click "Publicar" | `<AlertDialog>` confirmation | Status changes to Active + `<Toast>` |
| Add instruction | Append new empty row | Focus on new input |
| Remove instruction | `<AlertDialog>` confirmation | Remove row with animation |
| Add prohibited topic | Enter on tag input | Adds `<Badge>` inline |
| Remove topic | Click X on badge | Remove badge |
| Arquivar agente | `<AlertDialog>` confirmation | Navigate to Agent List + `<Toast>` |
| Excluir agente | `<AlertDialog>` destructive | Navigate to Agent List + `<Toast>` |
| Auto-save (optional) | Debounced save on field blur | Subtle "Salvando..." indicator |

---

## 6. Screen 4: Agent Playground

### 6.1 Wireframe

```
+------------------------------------------------------------------+
| <- Agentes > Atendente Virtual > Playground                       |
|                                                                   |
| [Avatar] Atendente Virtual           [Ativo]  [Editar] [Publicar] |
|                                                                   |
| [Editor] [Playground] [Conversas] [Analytics] [KB] [Canais] [HR] |
| ================================================================ |
|                                                                    |
|  +-- Chat Area (65%) ---------------+  +-- Metadata (35%) ------+ |
|  |                                  |  |                         | |
|  |  [!] Modo Sandbox - conversas    |  |  Modelo: Claude Sonnet  | |
|  |  nao contam para metricas        |  |  4.5                    | |
|  |                                  |  |  Temperatura: 0.7       | |
|  |  +----------------------------+  |  |  Strategy: Speed        | |
|  |  | [Bot] Ola! Sou o           |  |  |                         | |
|  |  | assistente virtual da      |  |  |  --- Ultima Mensagem -- | |
|  |  | CompletePay. Como posso    |  |  |                         | |
|  |  | ajudar?                    |  |  |  Tokens: 127            | |
|  |  +----------------------------+  |  |  Tempo: 1.2s            | |
|  |                                  |  |  KB Consultada: Sim      | |
|  |            +------------------+  |  |  Sources:                | |
|  |            | [User] Qual o    |  |  |    - faq-produtos.pdf   | |
|  |            | horario de       |  |  |      chunk #42          | |
|  |            | funcionamento?   |  |  |    - politica-trocas    | |
|  |            +------------------+  |  |      chunk #7           | |
|  |                                  |  |                         | |
|  |  +----------------------------+  |  |  Guardrail: Nenhum      | |
|  |  | [Bot] Nosso horario e de   |  |  |  ativado               | |
|  |  | segunda a sexta, das 9h    |  |  |                         | |
|  |  | as 18h. Aos sabados, das   |  |  |  --- Sessao ---------- | |
|  |  | 9h as 13h.                 |  |  |                         | |
|  |  |                            |  |  |  Mensagens: 3           | |
|  |  | [KB] faq-produtos.pdf      |  |  |  Total tokens: 412     | |
|  |  +----------------------------+  |  |  Duracao: 00:02:15      | |
|  |                                  |  |  Custo est: $0.003      | |
|  |                                  |  |                         | |
|  |  +----------------------------+  |  +-------------------------+ |
|  |  | Digite sua mensagem...     |  |                              |
|  |  |                     [Send] |  |                              |
|  |  +----------------------------+  |                              |
|  |                                  |                              |
|  |  [Reset Conversa]                |                              |
|  +----------------------------------+                              |
|                                                                    |
| ================================================================ |
```

### 6.2 Message with KB Source Indicator

```
+----------------------------+
| [Bot Avatar]               |
|                            |
| Resposta do agente aqui... |
|                            |
| [KB] faq-produtos.pdf      |  <-- Badge indicando source
| [!] Guardrail: topico      |  <-- Se guardrail ativou (vermelho)
|       redirecionado        |
+----------------------------+
```

### 6.3 Component Mapping

| Element | shadcn/ui Component | Notes |
|---------|-------------------|-------|
| Chat Container | Custom organism | Split layout: chat + metadata |
| Sandbox Banner | `<Alert>` | `variant="default"`, with info icon |
| Chat Messages | Custom molecule | Bot messages left, user messages right |
| Message Bubble (bot) | `<Card>` | With avatar, lighter background |
| Message Bubble (user) | `<Card>` | Darker/primary background, right-aligned |
| KB Source Badge | `<Badge>` | `variant="outline"`, with book icon |
| Guardrail Alert | `<Badge>` | `variant="destructive"`, with shield icon |
| Message Input | `<Input>` or `<Textarea>` | Auto-grow, with send button |
| Send Button | `<Button>` | Icon-only, `variant="default"` |
| Reset Button | `<Button>` | `variant="outline"`, with refresh icon |
| Metadata Panel | `<Card>` | Right sidebar, scrollable |
| Metadata Items | Custom atoms | Label + Value pairs |
| Source Links | `<Button>` | `variant="link"`, click to expand chunk |
| Publish Button | `<Button>` | `variant="default"`, prominent |
| Model Indicator | `<Badge>` | `variant="secondary"` |

### 6.4 Interaction Patterns

| Action | Behavior | Feedback |
|--------|----------|----------|
| Type message + Enter/Send | Send to API via WebSocket | Message appears immediately, bot typing indicator |
| Bot responding | Streaming response (token by token) | Typing dots, then stream text |
| Click "Reset" | Clear chat history, restart | `<Toast>` "Conversa reiniciada" |
| Click KB source badge | Expand to show the chunk text in a Sheet/Drawer | `<Sheet>` with source content |
| Click "Publicar" | `<AlertDialog>` confirmation | Status changes, redirect to Agent List |
| Guardrail triggered | Red badge on message | Metadata shows which guardrail |

---

## 7. Screen 5: Conversations

### 7.1 Wireframe - List View

```
+------------------------------------------------------------------+
| <- Agentes > Atendente Virtual > Conversas                        |
|                                                                   |
| [Avatar] Atendente Virtual           [Ativo]  [Testar] [Editar]  |
|                                                                   |
| [Editor] [Playground] [Conversas] [Analytics] [KB] [Canais] [HR] |
| ================================================================ |
|                                                                    |
|  Conversas                                         [Exportar CSV]  |
|                                                                    |
|  +-- Filtros --------------------------------------------------------+ |
|  | Data: [Ultimos 7 dias v]  Canal: [Todos v]  Status: [Todos v]  | |
|  | CSAT: [Todos v]                    [Buscar conversa...]        | |
|  +----------------------------------------------------------------+ |
|                                                                    |
|  +----------------------------------------------------------------+ |
|  | # | Data       | Canal    | Status     | Msgs | CSAT | Duracao| |
|  |---|------------|----------|------------|------|------|--------| |
|  | 1 | 14/02 14:32| Chat     | Resolvida  |  12  | 5/5  | 3m45s | |
|  | 2 | 14/02 13:11| WhatsApp | Resolvida  |   8  | 4/5  | 2m12s | |
|  | 3 | 14/02 12:05| Chat     | Escalada   |  15  | 2/5  | 5m30s | |
|  | 4 | 14/02 11:20| Email    | Resolvida  |   4  | --   | 1h20m | |
|  | 5 | 14/02 09:55| Chat     | Ativa      |   3  | --   | --    | |
|  | 6 | 13/02 16:44| WhatsApp | Resolvida  |  10  | 4/5  | 4m15s | |
|  | 7 | 13/02 15:30| Chat     | Expirada   |   2  | --   | 30m   | |
|  +----------------------------------------------------------------+ |
|                                                                    |
|  Mostrando 1-7 de 142            [< Anterior] [1] [2] ... [Prox >]|
|                                                                    |
| ================================================================ |
```

### 7.2 Wireframe - Conversation Detail (Sheet/Drawer)

```
+-------------------------------------------+
| Conversa #1                         [X]   |
| 14/02/2026 14:32 - 14:36                  |
|                                           |
| Canal: Chat Widget                        |
| Status: Resolvida                         |
| CSAT: 5/5                                 |
| Tokens: 1,247                             |
| Custo est: $0.012                         |
|                                           |
| ----------------------------------------- |
|                                           |
| [Bot] Ola! Sou o assistente virtual       |
|       da CompletePay. Como posso ajudar?  |
|                                   14:32   |
|                                           |
|            [User] Quero saber sobre       |
|            os planos de pagamento         |
|                                   14:32   |
|                                           |
| [Bot] Temos 3 planos disponiveis:         |
|       - Starter: Gratis, ate 100 tx/mes   |
|       - Pro: R$97/mes, ate 5000 tx/mes    |
|       - Enterprise: R$297/mes, ilimitado  |
|       [KB] tabela-precos.csv              |
|                                   14:33   |
|                                           |
|            [User] Obrigado!               |
|                                   14:35   |
|                                           |
| [Bot] De nada! Se precisar de algo mais,  |
|       estou aqui. Tenha um otimo dia!     |
|                                   14:36   |
|                                           |
+-------------------------------------------+
```

### 7.3 Empty State

```
+------------------------------------------------------------------+
|                                                                    |
|              [Illustration: Empty chat bubbles]                    |
|                                                                    |
|            Nenhuma conversa registrada ainda                       |
|                                                                    |
|       As conversas aparecerao aqui quando seus clientes            |
|       comecarem a interagir com o agente.                          |
|                                                                    |
|       Certifique-se de que o agente esta publicado                 |
|       e com pelo menos um canal ativo.                             |
|                                                                    |
|       [Configurar Canais]   [Testar no Playground]                 |
|                                                                    |
+------------------------------------------------------------------+
```

### 7.4 Component Mapping

| Element | shadcn/ui Component | Notes |
|---------|-------------------|-------|
| Filter Bar | `<Select>` x4 + `<Input>` | Inline row of filters |
| Data Table | `<Table>` | With `TableHeader`, `TableBody`, `TableRow`, `TableCell` |
| Status Badge | `<Badge>` | Color-coded: green=resolvida, yellow=ativa, red=escalada, gray=expirada |
| Channel Badge | `<Badge>` | `variant="outline"`, with channel icon |
| CSAT Display | Custom atom | Star rating or numeric |
| Pagination | `<Pagination>` (custom or shadcn) | Page numbers + prev/next |
| Conversation Detail | `<Sheet>` | Opens from right side |
| Chat Messages | Custom molecule | Same as Playground but read-only |
| Export Button | `<Button>` | `variant="outline"`, with download icon |

### 7.5 Interaction Patterns

| Action | Behavior | Feedback |
|--------|----------|----------|
| Click table row | Open `<Sheet>` with conversation detail | Slide-in from right |
| Change filter | Re-filter table (server-side with debounce) | Table loading state |
| Click "Exportar CSV" | Generate and download CSV | `<Toast>` "Exportacao iniciada" then browser download |
| Combine filters | Filters are additive (AND logic) | URL params updated for shareability |

---

## 8. Screen 6: Analytics

### 8.1 Wireframe

```
+------------------------------------------------------------------+
| <- Agentes > Atendente Virtual > Analytics                        |
|                                                                   |
| [Avatar] Atendente Virtual           [Ativo]  [Testar] [Editar]  |
|                                                                   |
| [Editor] [Playground] [Conversas] [Analytics] [KB] [Canais] [HR] |
| ================================================================ |
|                                                                    |
|  Analytics                    Periodo: [Ultimos 7 dias v]          |
|                               Comparar com: [Nenhum v]            |
|                                                                    |
|  +-- KPI Cards ---------------------------------------------------+|
|  |                                                                 ||
|  | +-------------+ +-------------+ +-------------+ +-------------+||
|  | | 142         | | 78%         | | 1.8s        | | 4.2/5       |||
|  | | Conversas   | | Taxa        | | Tempo medio | | CSAT        |||
|  | | [^ +12%]    | | Resolucao   | | Resposta    | |             |||
|  | |             | | [^ +5%]     | | [v -0.3s]   | | [= 0%]     |||
|  | +-------------+ +-------------+ +-------------+ +-------------+||
|  |                                                                 ||
|  | +-------------+ +-------------+                                 ||
|  | | 45,230      | | $4.52       |                                 ||
|  | | Tokens       | | Custo      |                                 ||
|  | | Consumidos   | | Estimado   |                                 ||
|  | | [^ +18%]    | | [^ +15%]   |                                 ||
|  | +-------------+ +-------------+                                 ||
|  +-----------------------------------------------------------------+|
|                                                                    |
|  +-- Grafico: Conversas por Dia -----------------------------------+|
|  |                                                                 ||
|  |  30 |          *                                                ||
|  |     |    *    * *        *                                      ||
|  |  20 |   * *  *   *    *   *                                     ||
|  |     |  *   **     *  *     *                                    ||
|  |  10 | *            **       *                                   ||
|  |     |                                                           ||
|  |   0 +---+---+---+---+---+---+---                               ||
|  |     Seg Ter Qua Qui Sex Sab Dom                                 ||
|  |                                                                 ||
|  |  [--- Conversas ---]  [--- Resolucao (%) ---]                   ||
|  +-----------------------------------------------------------------+|
|                                                                    |
|  +-- Grafico: Canais --------+  +-- Top 5 Perguntas --------------+|
|  |                           |  |                                  ||
|  |    Chat Widget  63%       |  |  1. Horario de funcionamento (28)||
|  |    [=========== ]        |  |  2. Planos e precos (22)          ||
|  |                           |  |  3. Status do pedido (18)        ||
|  |    WhatsApp     28%       |  |  4. Politica de trocas (15)      ||
|  |    [======   ]           |  |  5. Suporte tecnico (12)          ||
|  |                           |  |                                  ||
|  |    Email        9%        |  |                                  ||
|  |    [==   ]               |  |                                  ||
|  |                           |  |                                  ||
|  +---------------------------+  +----------------------------------+|
|                                                                    |
| ================================================================ |
```

### 8.2 Agent Comparison Mode (when "Comparar com" is selected)

```
|  +-- Comparacao: Atendente Virtual vs Classificador ---------------+|
|  |                                                                  ||
|  |  Metrica            Atendente Virtual    Classificador           ||
|  |  ----------------------------------------------------------------||
|  |  Conversas          142                  89                      ||
|  |  Resolucao          78%                  92%                     ||
|  |  Tempo Medio        1.8s                 1.2s                    ||
|  |  CSAT               4.2                  4.5                     ||
|  |  Tokens/dia         45,230               28,100                  ||
|  |  Custo/dia          $4.52                $2.81                   ||
|  |                                                                  ||
|  +------------------------------------------------------------------+|
```

### 8.3 Component Mapping

| Element | shadcn/ui Component | Notes |
|---------|-------------------|-------|
| KPI Cards | `<Card>` | With trend indicator (arrow + percentage) |
| Period Selector | `<Select>` | Options: 7d, 30d, 90d |
| Agent Comparator | `<Select>` | List of other agents for comparison |
| Line Chart | Recharts `<LineChart>` | Conversations over time |
| Bar Chart | Recharts `<BarChart>` | Channel distribution |
| Top Questions | `<Card>` + ordered list | Ranked list with count |
| Comparison Table | `<Table>` | Side-by-side metrics |
| Trend Badge | `<Badge>` | Green for positive, red for negative, gray for neutral |
| Skeleton (loading) | `<Skeleton>` | Card-shaped + chart placeholder |

### 8.4 Interaction Patterns

| Action | Behavior | Feedback |
|--------|----------|----------|
| Change period | Reload all metrics from API | Skeleton loading state for cards + charts |
| Select comparison agent | Show comparison table below charts | Animate in |
| Hover chart point | Tooltip with exact value | Recharts tooltip |
| Click top question | Filter conversations by that topic | Navigate to Conversations with filter |

---

## 9. Screen 7: Knowledge Base Manager

### 9.1 Wireframe

```
+------------------------------------------------------------------+
| <- Agentes > Atendente Virtual > Knowledge Base                   |
|                                                                   |
| [Avatar] Atendente Virtual           [Ativo]  [Testar] [Editar]  |
|                                                                   |
| [Editor] [Playground] [Conversas] [Analytics] [KB] [Canais] [HR] |
| ================================================================ |
|                                                                    |
|  Knowledge Base                              Usado: 12MB / 50MB   |
|                                              [=========----] 24%  |
|                                                                    |
|  +--------------------------------------------------------------+ |
|  |                                                               | |
|  |          +----------+                                         | |
|  |          | [Upload]  |                                        | |
|  |          | [Icon]    |                                        | |
|  |          +----------+                                         | |
|  |                                                               | |
|  |    Arraste arquivos aqui ou clique para selecionar            | |
|  |                                                               | |
|  |    Formatos aceitos: PDF, TXT, MD, CSV                        | |
|  |    Tamanho maximo: 10MB por arquivo                           | |
|  |                                                               | |
|  +--------------------------------------------------------------+ |
|                                                                    |
|  Documentos (3)                                                    |
|  +--------------------------------------------------------------+ |
|  |                                                               | |
|  |  [PDF]  faq-produtos.pdf                                     | |
|  |         2.3 MB  |  324 chunks  |  Enviado em 14/02/2026       | |
|  |         Status: [*] Pronto                                    | |
|  |                                           [Preview] [Remover] | |
|  |  ----------------------------------------------------------- | |
|  |                                                               | |
|  |  [TXT]  politica-trocas.txt                                   | |
|  |         450 KB  |  87 chunks  |  Enviado em 14/02/2026        | |
|  |         Status: [*] Pronto                                    | |
|  |                                           [Preview] [Remover] | |
|  |  ----------------------------------------------------------- | |
|  |                                                               | |
|  |  [CSV]  tabela-precos.csv                                     | |
|  |         1.1 MB  |  -- chunks  |  Enviado em 14/02/2026        | |
|  |         Status: [~] Processando...  [======----] 60%          | |
|  |                                           [Preview] [Cancelar]| |
|  |  ----------------------------------------------------------- | |
|  |                                                               | |
|  +--------------------------------------------------------------+ |
|                                                                    |
|  +-- KB Health ---------------------------------------------------+|
|  |                                                                ||
|  |  Total de Chunks: 411      |  Status: Saudavel                ||
|  |  Cobertura estimada: Boa   |  Ultima atualizacao: 14/02 14:30 ||
|  |                                                                ||
|  +----------------------------------------------------------------+|
|                                                                    |
| ================================================================ |
```

### 9.2 Upload Progress State

```
+--------------------------------------------------------------+
|                                                               |
|  Enviando 2 arquivo(s)...                                     |
|                                                               |
|  [PDF]  manual-usuario.pdf     4.5MB                          |
|         [===================-----] 78%  Enviando...           |
|                                                               |
|  [MD]   changelog.md           120KB                          |
|         [========================] 100%  Processando chunks...|
|                                                               |
+--------------------------------------------------------------+
```

### 9.3 Empty State

```
+--------------------------------------------------------------+
|                                                               |
|              [Illustration: Empty folder]                     |
|                                                               |
|         Nenhum documento na Knowledge Base                    |
|                                                               |
|    Adicione documentos para que o agente possa                |
|    responder perguntas com base no seu conteudo.              |
|                                                               |
|    Sugestoes para Atendimento:                                |
|    - FAQ do produto/servico                                   |
|    - Politica de trocas e devolucoes                          |
|    - Tabela de precos                                         |
|    - Horario de funcionamento                                 |
|                                                               |
|              [Upload Primeiro Documento]                       |
|                                                               |
+--------------------------------------------------------------+
```

### 9.4 Component Mapping

| Element | shadcn/ui Component | Notes |
|---------|-------------------|-------|
| Drop Zone | Custom molecule | `<div>` with drag events, dashed border, hover state |
| File Type Icon | Lucide icons | `FileText` (PDF/TXT), `FileSpreadsheet` (CSV), `FileCode` (MD) |
| Document Row | Custom molecule | Icon + metadata + status + actions |
| Status Badge | `<Badge>` | Green "Pronto", Yellow "Processando", Red "Erro" |
| Progress Bar | `<Progress>` | For upload progress and processing progress |
| Storage Meter | `<Progress>` | Shows used/total storage |
| Preview Button | `<Button>` | `variant="ghost"`, opens `<Dialog>` with doc preview |
| Remove Button | `<Button>` | `variant="ghost"` destructive, with `<AlertDialog>` |
| KB Health Card | `<Card>` | Summary stats |
| Empty State | Custom molecule | Illustration + text + suggestions + CTA |

### 9.5 Interaction Patterns

| Action | Behavior | Feedback |
|--------|----------|----------|
| Drag file onto zone | Visual highlight (border color change, background) | Drop zone becomes active (blue border) |
| Drop file | Validate type/size, start upload | Progress bar appears in document list |
| Click drop zone | Open native file picker | Same as drop |
| Upload completes | Start processing (chunking + embedding) | Status: "Processando" with spinner |
| Processing completes | Status: "Pronto" with green badge | `<Toast>` "Documento processado: X chunks" |
| Processing fails | Status: "Erro" with red badge | `<Toast>` error message, retry option |
| Click "Remover" | `<AlertDialog>` "Isso removera o documento e todos os embeddings" | If confirmed: remove + `<Toast>` |
| Click "Preview" | `<Dialog>` with document content preview | Read-only text viewer |
| Exceed file size | Reject with error | `<Toast>` "Arquivo excede o limite de 10MB" |
| Exceed total storage | Reject with error | `<Toast>` "Limite de armazenamento atingido (50MB)" |

---

## 10. Screen 8: Channel Config

### 10.1 Wireframe

```
+------------------------------------------------------------------+
| <- Agentes > Atendente Virtual > Canais                           |
|                                                                   |
| [Avatar] Atendente Virtual           [Ativo]  [Testar] [Editar]  |
|                                                                   |
| [Editor] [Playground] [Conversas] [Analytics] [KB] [Canais] [HR] |
| ================================================================ |
|                                                                    |
|  Canais de Comunicacao                                             |
|                                                                    |
|  +--------------------------------------------------------------+ |
|  |  [MessageSquare] Chat Widget                  [Toggle: ON]    | |
|  |                                                               | |
|  |  Status: Conectado                                            | |
|  |                                                               | |
|  |  Aparencia                                                    | |
|  |  +----------+                                                 | |
|  |  | Preview  |  Cor do Widget: [#3B82F6] [Color Picker]       | |
|  |  | do       |  Posicao: [Inferior Direito v]                  | |
|  |  | Widget   |  Titulo: [Precisa de ajuda? ___]               | |
|  |  | [chat    |  Avatar: [Usar avatar do agente v]              | |
|  |  |  icon]   |                                                 | |
|  |  +----------+                                                 | |
|  |                                                               | |
|  |  Codigo de Incorporacao                                       | |
|  |  +----------------------------------------------------------+ | |
|  |  | <script src="https://cdn.completepay.com/widget/v1.js"   | | |
|  |  |  data-agent-id="abc123"                                  | | |
|  |  |  data-color="#3B82F6"                                    | | |
|  |  |  data-position="bottom-right">                           | | |
|  |  | </script>                                                | | |
|  |  +----------------------------------------------------------+ | |
|  |                                           [Copiar Codigo]     | |
|  |                                                               | |
|  +--------------------------------------------------------------+ |
|                                                                    |
|  +--------------------------------------------------------------+ |
|  |  [Smartphone] WhatsApp Business           [Toggle: OFF]      | |
|  |                                                               | |
|  |  Status: Nao Conectado                                       | |
|  |                                                               | |
|  |  Para conectar o WhatsApp Business:                           | |
|  |  1. Tenha uma conta WhatsApp Business API ativa               | |
|  |  2. Escaneie o QR code ou insira o token de acesso            | |
|  |                                                               | |
|  |  +--------------------+                                       | |
|  |  |                    |    ou                                 | |
|  |  |    [QR Code]       |                                       | |
|  |  |                    |    Token de Acesso:                   | |
|  |  |                    |    [________________________]         | |
|  |  +--------------------+    [Conectar]                         | |
|  |                                                               | |
|  |  Numero vinculado: --                                         | |
|  |                                                               | |
|  +--------------------------------------------------------------+ |
|                                                                    |
|  +--------------------------------------------------------------+ |
|  |  [Mail] Email                             [Toggle: OFF]      | |
|  |                                                               | |
|  |  Status: Nao Configurado                                     | |
|  |                                                               | |
|  |  Email de Entrada (inbox dedicado):                           | |
|  |  [suporte@completepay.com _______________]                    | |
|  |                                                               | |
|  |  Configuracao IMAP/SMTP:                                      | |
|  |  Servidor IMAP: [imap.gmail.com ___]  Porta: [993 ___]       | |
|  |  Servidor SMTP: [smtp.gmail.com ___]  Porta: [587 ___]       | |
|  |  Usuario: [___________________________]                       | |
|  |  Senha:   [___________________________]                       | |
|  |                                                               | |
|  |  [Testar Conexao]   [Salvar]                                  | |
|  |                                                               | |
|  +--------------------------------------------------------------+ |
|                                                                    |
| ================================================================ |
```

### 10.2 Component Mapping

| Element | shadcn/ui Component | Notes |
|---------|-------------------|-------|
| Channel Card | `<Card>` | Collapsible with `<Collapsible>` or always open |
| Toggle | `<Switch>` | Enable/disable channel |
| Status Indicator | `<Badge>` | Green "Conectado", Gray "Nao configurado", Red "Erro" |
| Color Picker | `<Input>` | `type="color"` or custom color picker |
| Position Select | `<Select>` | bottom-right, bottom-left |
| Code Block | `<pre>` + `<code>` | Monospaced, with copy button |
| Copy Button | `<Button>` | `variant="outline"`, with `Copy` icon, changes to `Check` on success |
| QR Code | Custom / library | Generated server-side |
| Form Fields | `<Input>` + `<Label>` | For email config fields |
| Test Connection Button | `<Button>` | `variant="outline"`, loading state during test |
| Widget Preview | Custom molecule | Mini preview of how widget looks |

### 10.3 Interaction Patterns

| Action | Behavior | Feedback |
|--------|----------|----------|
| Toggle channel ON | Enable channel if configured, else show config | `<Toast>` "Canal ativado" or "Configure o canal primeiro" |
| Toggle channel OFF | Disable channel | `<AlertDialog>` "Desativar canal?" + `<Toast>` |
| Click "Copiar Codigo" | Copy to clipboard | Button text changes to "Copiado!" for 2s |
| Click "Conectar" (WhatsApp) | Validate token, attempt connection | Loading state, then success/error `<Toast>` |
| Click "Testar Conexao" (Email) | Send test email | `<Toast>` "Email de teste enviado" or error |
| Change widget color | Update preview in real-time | Live preview update |

---

## 11. Screen 9: Handoff Rules

### 11.1 Wireframe

```
+------------------------------------------------------------------+
| <- Agentes > Atendente Virtual > Regras de Handoff                |
|                                                                   |
| [Avatar] Atendente Virtual           [Ativo]  [Testar] [Editar]  |
|                                                                   |
| [Editor] [Playground] [Conversas] [Analytics] [KB] [Canais] [HR] |
| ================================================================ |
|                                                                    |
|  Regras de Escalacao para Humano                                   |
|  Configure quando o agente deve transferir a conversa              |
|  para um atendente humano.                                        |
|                                                                    |
|  [+ Nova Regra]                                                    |
|                                                                    |
|  +--------------------------------------------------------------+ |
|  |  Regra 1: Limite de Turnos                      [Toggle: ON] | |
|  |                                                               | |
|  |  Quando a conversa exceder [15] turnos sem resolucao,         | |
|  |  escalar para humano.                                         | |
|  |                                                               | |
|  |  Mensagem de transferencia:                                   | |
|  |  [Vou transferir voce para um atendente humano ___]           | |
|  |                                                               | |
|  |                                           [Editar] [Remover]  | |
|  +--------------------------------------------------------------+ |
|                                                                    |
|  +--------------------------------------------------------------+ |
|  |  Regra 2: Sentimento Negativo                   [Toggle: ON] | |
|  |                                                               | |
|  |  Quando detectar sentimento negativo persistente              | |
|  |  (2+ mensagens consecutivas), escalar para humano.           | |
|  |                                                               | |
|  |  Mensagem de transferencia:                                   | |
|  |  [Entendo sua frustracao. Vou conectar voce com ___]          | |
|  |                                                               | |
|  |                                           [Editar] [Remover]  | |
|  +--------------------------------------------------------------+ |
|                                                                    |
|  +--------------------------------------------------------------+ |
|  |  Regra 3: Palavra-Chave                         [Toggle: OFF]| |
|  |                                                               | |
|  |  Quando o usuario mencionar qualquer uma dessas               | |
|  |  palavras: [falar com humano] [atendente] [gerente]           | |
|  |  escalar imediatamente.                                       | |
|  |                                                               | |
|  |  Mensagem de transferencia:                                   | |
|  |  [Claro, vou transferir voce agora. Aguarde ___]              | |
|  |                                                               | |
|  |                                           [Editar] [Remover]  | |
|  +--------------------------------------------------------------+ |
|                                                                    |
|  +--------------------------------------------------------------+ |
|  |  Regra 4: Horario Comercial                     [Toggle: ON] | |
|  |                                                               | |
|  |  Fora do horario comercial ([09:00]-[18:00], Seg-Sex),        | |
|  |  informar que nao ha atendentes disponiveis e                 | |
|  |  coletar dados para retorno.                                  | |
|  |                                                               | |
|  |                                           [Editar] [Remover]  | |
|  +--------------------------------------------------------------+ |
|                                                                    |
|  -----------------------------------------------------------      |
|                                                                    |
|  Destino da Escalacao                                              |
|                                                                    |
|  Quando escalar, para onde enviar?                                 |
|  (*) Email para equipe:  [suporte@completepay.com ___]            |
|  ( ) Webhook (integracao com CRM/helpdesk):                       |
|      [https://api.example.com/handoff ___]                        |
|  ( ) Nenhum (apenas informar usuario que nao ha humano disponivel) |
|                                                                    |
|                                                  [Salvar Alteracoes]|
| ================================================================ |
```

### 11.2 New Rule Dialog

```
+----------------------------------------------+
|  Criar Nova Regra de Escalacao          [X]   |
|                                               |
|  Tipo de Regra:                               |
|  [Selecionar tipo de regra   v]               |
|    - Limite de Turnos                         |
|    - Sentimento Negativo                      |
|    - Palavra-Chave                            |
|    - Horario Comercial                        |
|    - Topico Especifico                        |
|    - CSAT Baixo                               |
|    - Custom (condicao livre)                  |
|                                               |
|  Configuracao:                                |
|  (campos dinamicos baseados no tipo)          |
|                                               |
|  Mensagem de Transferencia:                   |
|  [_____________________________________]     |
|                                               |
|  [Cancelar]                  [Criar Regra]    |
+----------------------------------------------+
```

### 11.3 Component Mapping

| Element | shadcn/ui Component | Notes |
|---------|-------------------|-------|
| Rule Cards | `<Card>` | Expandable/collapsible |
| Rule Toggle | `<Switch>` | Enable/disable individual rules |
| Rule Type Select | `<Select>` | Inside dialog |
| Tag Input | `<Badge>` + `<Input>` | For keywords |
| Time Inputs | `<Input>` | `type="time"` |
| Number Input | `<Input>` | `type="number"` for turn limits |
| Transfer Message | `<Textarea>` | Short message |
| Destination Radio | `<RadioGroup>` | Email / Webhook / None |
| New Rule Button | `<Button>` | `variant="outline"`, with `Plus` icon |
| New Rule Dialog | `<Dialog>` | With dynamic form based on rule type |
| Edit/Remove | `<Button>` | `variant="ghost"` |

### 11.4 Interaction Patterns

| Action | Behavior | Feedback |
|--------|----------|----------|
| Click "+ Nova Regra" | Open `<Dialog>` | Modal with form |
| Select rule type | Show type-specific config fields | Dynamic form render |
| Toggle rule on/off | API update | Optimistic UI |
| Click "Remover" | `<AlertDialog>` confirmation | Remove card |
| Click "Editar" | Expand card to edit mode or open `<Dialog>` | Inline edit |
| Save changes | API PUT | `<Toast>` "Regras atualizadas" |
| Test escalation | Available in Playground (trigger the rule) | -- |

---

## 12. Global Patterns

### 12.1 Toast Notifications

All mutations (create, update, delete) provide feedback via `<Toast>`:

| Type | Style | Duration | Example |
|------|-------|----------|---------|
| Success | Green check icon | 4s auto-dismiss | "Agente criado com sucesso" |
| Error | Red X icon | 8s, manual dismiss | "Erro ao salvar: verifique os campos" |
| Info | Blue info icon | 4s auto-dismiss | "Documento em processamento" |
| Warning | Yellow warning icon | 6s auto-dismiss | "Limite de armazenamento proximo" |

### 12.2 Loading States

| Context | Pattern | Component |
|---------|---------|-----------|
| Page initial load | Full-page skeleton matching layout | `<Skeleton>` cards/rows |
| Data table loading | Row skeletons (5 rows) | `<Skeleton>` in table |
| Button action | Button spinner + disabled state | `<Button>` with `loading` prop |
| File upload | Progress bar + percentage | `<Progress>` |
| Chat response | Typing indicator (3 dots animation) | Custom CSS animation |
| Processing (KB) | Spinner + status text | `<Skeleton>` with text |

### 12.3 Error States

| Context | Pattern |
|---------|---------|
| API failure | `<Alert>` banner at top of content with retry button |
| Form validation | Inline error messages below fields (red text) |
| Empty search results | "Nenhum resultado para 'X'" with clear filter link |
| Permission denied | Full-page error with "Contate o administrador" |
| Network offline | Persistent banner "Sem conexao com a internet" |

### 12.4 Confirmation Dialogs

Used for destructive or irreversible actions:

```
+----------------------------------------------+
|  Excluir Agente                         [X]   |
|                                               |
|  Tem certeza que deseja excluir o agente      |
|  "Atendente Virtual"?                         |
|                                               |
|  Esta acao e irreversivel. Todos os dados,    |
|  conversas e configuracoes serao removidos.   |
|                                               |
|  [Cancelar]            [Excluir Agente]       |
|                         (vermelho)            |
+----------------------------------------------+
```

**Component:** `<AlertDialog>` with `AlertDialogAction` using `variant="destructive"`

### 12.5 Breadcrumb Pattern

Always present at the top of the content area:

```
Agentes > Atendente Virtual > Playground
^link     ^link               ^current (plain text)
```

**Component:** `<Breadcrumb>` with `BreadcrumbItem`, `BreadcrumbLink`, `BreadcrumbSeparator`

### 12.6 Status Badge Colors

| Status | Color (Tailwind) | Badge Variant |
|--------|-----------------|---------------|
| Ativo | `bg-green-100 text-green-800` | `default` with custom color |
| Draft | `bg-gray-100 text-gray-800` | `secondary` |
| Pausado | `bg-yellow-100 text-yellow-800` | `outline` with custom color |
| Arquivado | `bg-gray-50 text-gray-500` | `outline` |
| Erro | `bg-red-100 text-red-800` | `destructive` |
| Processando | `bg-blue-100 text-blue-800` | `outline` with spinner |

---

## 13. Component Inventory (Atomic Design)

### 13.1 Atoms

| Component | shadcn/ui Base | Custom? | Used In |
|-----------|---------------|---------|---------|
| Button | `<Button>` | No | All screens |
| Input | `<Input>` | No | Editor, Creator, Channels, Handoff |
| Textarea | `<Textarea>` | No | Editor, Creator |
| Label | `<Label>` | No | All forms |
| Badge | `<Badge>` | No | Status, channels, categories, guardrails |
| Avatar | `<Avatar>` | No | Agent cards, chat messages |
| Switch | `<Switch>` | No | Channels, Handoff rules |
| Slider | `<Slider>` | No | Temperature (Editor Advanced) |
| Separator | `<Separator>` | No | Section dividers |
| Skeleton | `<Skeleton>` | No | Loading states |
| Progress | `<Progress>` | No | Upload, processing, storage meter |
| Icon | Lucide React | No | All screens |

### 13.2 Molecules

| Component | Composition | Used In |
|-----------|------------|---------|
| FormField | Label + Input + FormDescription + FormMessage | Editor, Creator, Channels |
| StatCard | Card + Large Number + Label + Trend Badge | Agent List, Analytics |
| StatusBadge | Badge + custom color logic | Agent List, Editor header |
| TagInput | Input + Badge[] + remove handler | Guardrails (topics), Handoff (keywords) |
| ChatMessage | Avatar + Card + timestamp + metadata badges | Playground, Conversations |
| DropZone | div + drag handlers + Icon + text | Knowledge Base |
| DocumentRow | FileIcon + metadata + StatusBadge + actions | Knowledge Base |
| StepIndicator | 4 circles + connecting lines + labels | Creator Wizard |
| EmptyState | Illustration + heading + description + CTA button | All list screens |
| SearchFilter | Input(search) + Select(category) + Select(status) | Agent List, Conversations |

### 13.3 Organisms

| Component | Composition | Used In |
|-----------|------------|---------|
| AgentCard | Card(CategoryIcon + Name + Description + StatusBadge + Stats + Actions + DropdownMenu) | Agent List |
| AgentHeader | Avatar + Name + Category + StatusBadge + Action Buttons | Editor, Playground, Conversations, Analytics, KB, Channels, Handoff |
| AgentSubNav | Tabs + TabsList + TabsTrigger[] | All agent detail screens |
| ChatPanel | ChatMessage[] + Input + Send Button + Reset Button | Playground |
| MetadataPanel | Card + key-value pairs + source links | Playground |
| ChannelCard | Card + Icon + Name + Switch + Status + Config Form | Channel Config |
| HandoffRuleCard | Card + Rule description + Switch + Edit/Remove | Handoff Rules |
| KPIRow | StatCard[] in responsive grid | Analytics |
| ConversationTable | Table + Filters + Pagination | Conversations |
| WizardShell | StepIndicator + Content Area + Navigation Buttons | Creator |

### 13.4 Templates (Page Layouts)

| Template | Layout Description |
|----------|-------------------|
| AgentListPage | PageLayout + Search/Filters + Grid of AgentCards |
| AgentCreatorPage | PageLayout + WizardShell |
| AgentDetailPage | PageLayout + AgentHeader + AgentSubNav + TabsContent |
| SplitPanelPage | PageLayout + AgentHeader + AgentSubNav + 2-column layout (Playground) |

### 13.5 Lucide Icons Needed

| Context | Icon Name | Usage |
|---------|-----------|-------|
| Atendimento category | `Headset` | Category card, agent card |
| Triagem category | `Filter` | Category card, agent card |
| Onboarding category | `UserPlus` | Category card, agent card |
| Suporte category | `LifeBuoy` | Category card, agent card |
| Conteudo category | `FileText` | Category card, agent card |
| Custom category | `Settings` | Category card, agent card |
| Chat Widget channel | `MessageSquare` | Channel config, channel badges |
| WhatsApp channel | `Smartphone` | Channel config, channel badges |
| Email channel | `Mail` | Channel config, channel badges |
| Add/Create | `Plus` | "Novo Agente" button, add instruction |
| Search | `Search` | Search input |
| Edit | `Pencil` | Edit buttons |
| Delete/Remove | `Trash2` | Delete/remove actions |
| Copy | `Copy` | Copy embed code |
| Check (success) | `Check` | Copy confirmation, status |
| Upload | `Upload` | Drop zone |
| Download/Export | `Download` | Export CSV |
| Play/Test | `Play` | "Testar" button |
| Send message | `Send` | Chat send button |
| Reset | `RotateCcw` | Reset conversation |
| Back/Return | `ArrowLeft` | Back navigation |
| More options | `MoreHorizontal` | Dropdown menu trigger |
| Info | `Info` | Info alerts |
| Warning | `AlertTriangle` | Warning states |
| Shield (guardrail) | `Shield` | Guardrail indicators |
| Book (KB source) | `BookOpen` | KB source badges |
| Chart/Analytics | `BarChart3` | Analytics tab icon |
| Globe (publish) | `Globe` | Publish button |
| Pause | `Pause` | Pause agent |
| Trend Up | `TrendingUp` | Positive metric trend |
| Trend Down | `TrendingDown` | Negative metric trend |
| Clock | `Clock` | Response time, duration |
| Star | `Star` | CSAT rating |
| File PDF | `FileText` | PDF documents |
| File CSV | `FileSpreadsheet` | CSV documents |
| File MD | `FileCode` | Markdown documents |

---

## 14. Responsive Considerations

### 14.1 Breakpoints

| Breakpoint | Width | Layout Changes |
|------------|-------|----------------|
| Desktop (default) | >= 1280px | Full layout, sidebar + content |
| Small Desktop | 1024-1279px | Narrower cards, 2-col grid |
| Tablet | 768-1023px | Sidebar collapses, 1-2 col grid |
| Mobile | < 768px | Not primary target, but functional |

### 14.2 Screen-Specific Responsive Behavior

| Screen | Desktop | Tablet |
|--------|---------|--------|
| Agent List | 3-column card grid | 2-column card grid, filters stack |
| Creator Wizard | Centered content, 3-col categories | 2-col categories, step indicator horizontal |
| Agent Editor | 2-column form layout | Single column form |
| Playground | Side-by-side (chat + metadata) | Metadata below chat (stacked) or in `<Sheet>` |
| Conversations | Full table with all columns | Reduced columns (hide CSAT, duration), detail in `<Sheet>` |
| Analytics | KPI cards row + charts side-by-side | KPI cards 2-col, charts stacked |
| Knowledge Base | Full document rows | Compact document cards |
| Channel Config | Full expanded cards | Collapsible cards (accordion) |
| Handoff Rules | Full expanded cards | Collapsible cards (accordion) |

### 14.3 Tab Navigation on Small Screens

When the agent sub-navigation tabs overflow on smaller screens, use a horizontal scrollable `TabsList` with `overflow-x-auto` and hide scrollbar for aesthetics. Alternatively, for tablet, show a `<Select>` dropdown instead of tabs.

---

## 15. Accessibility Checklist

### 15.1 WCAG AA Compliance

| Requirement | Implementation |
|-------------|---------------|
| Color contrast 4.5:1 (text) | Use design tokens; all text meets AA ratio |
| Color contrast 3:1 (large text, UI) | Badge colors tested against backgrounds |
| Focus visible indicators | `ring-2 ring-primary ring-offset-2` on all interactive elements |
| Keyboard navigation | All actions reachable via Tab + Enter/Space |
| Skip navigation link | "Skip to main content" hidden link |
| ARIA labels | All icon-only buttons have `aria-label` |
| Form labels | Every input has associated `<Label>` via `htmlFor` |
| Error identification | Form errors announced via `aria-describedby` + `aria-invalid` |
| Status announcements | Toasts use `role="status"` or `role="alert"` |
| Modal focus trap | `<Dialog>` and `<AlertDialog>` trap focus automatically |
| Live regions | Chat messages use `aria-live="polite"` for new messages |
| Drag and drop alternative | Drop zone also accepts click-to-upload |
| Reduced motion | Respect `prefers-reduced-motion` for animations |
| Screen reader for charts | Provide data table alternative for charts |

### 15.2 Keyboard Shortcuts (Optional Enhancement)

| Shortcut | Action |
|----------|--------|
| `n` | New agent (from agent list) |
| `e` | Edit current agent |
| `t` | Test in playground |
| `/` | Focus search |
| `Esc` | Close dialog/sheet |

---

## Appendix A: Design Decisions Log

| Decision | Rationale |
|----------|-----------|
| Cards over table for Agent List | Cards allow richer visual representation (status, metrics, category icon). Better scan-ability for up to ~20 agents. Table can be offered as alternative view in v2. |
| Horizontal tabs for agent sub-navigation | Agent has many sections (7 tabs). Horizontal tabs are more discoverable than sidebar navigation within the content area. Scrollable on small screens. |
| Wizard over single form for Agent Creator | Reduces cognitive load for non-technical users. Step-by-step guidance with template selection makes the process approachable. |
| Sheet (drawer) for conversation detail | Preserves context of the conversation list. User can quickly scan multiple conversations without full page navigations. |
| Split panel for Playground | Chat area + metadata side-by-side is standard for developer-facing chat interfaces (OpenAI Playground reference). Metadata provides debugging insight. |
| Collapsible cards for Handoff Rules | Each rule is independent and has its own toggle. Card-based layout provides clear visual separation. |
| Drop zone + click for Knowledge Base | Drag-and-drop is efficient for desktop users. Click fallback ensures accessibility and tablet compatibility. |
| Status badges with color coding | Fintech standard for at-a-glance status recognition. Green/yellow/red mapping is universally understood. |
| Embed code with copy button for Widget | Industry standard pattern (Intercom, Drift, Crisp). Minimizes friction for non-technical users. |

---

## Appendix B: Data Flow Summary

```
                    +------------------+
                    |   Agent List     |
                    |  GET /agents     |
                    +--------+---------+
                             |
              +--------------+--------------+
              |                             |
     +--------v--------+          +--------v--------+
     | Agent Creator    |          | Agent Editor     |
     | POST /agents     |          | PUT /agents/:id  |
     +--------+---------+          +--------+---------+
              |                             |
              +----+------------------------+
                   |
          +--------v--------+
          | Knowledge Base   |
          | POST /agents/:id |
          |   /knowledge     |
          +--------+---------+
                   |
          +--------v--------+
          | Agent Playground |
          | WS /ws/agent/:id |
          |    /chat         |
          +--------+---------+
                   |
     +-------------+-------------+
     |             |             |
+----v----+  +----v----+  +----v----+
| Channels |  | Handoff |  |Analytics|
| PUT      |  | PUT     |  | GET     |
| /channels|  | /config |  | /metrics|
+----------+  +---------+  +---------+
```

---

*Uma, UX Design Expert Agent*
*Documento criado para handoff ao @dev (Dex)*
*Referencia PRD: docs/prd-agent-management.md*
