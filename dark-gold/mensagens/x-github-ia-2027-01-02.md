# Varredura diária X + GitHub — 2027-01-02 08:27 -03 (Shabat: automático, aviso depois)

Janela desde 01/01 08:27. Sem gasto, contato, publicação, conta nova, ação social ou dado sensível. Nada de terceiro executado/baixado/clonado. Dedupe contra relatórios/inbox 21/12–01/01: 168 repos únicos nos topos, já vistos excluídos dos destaques (crayon-humans 60→336★, kumiko-runtime, BloodyMary, worldfold-cert, research-skills, agent-task-mailbox, commons-for-a2a, x402-remote-mcp-agent, anchorsheet-ai-video, yosr-quant-ladder reapareceram).

## X
- Busca pública `site:x.com` agentes/MCP/A2A/memória: sem resultados indexados — não prova ausência. @PadraoBitcoin segue suspensa/somente leitura (estado da memória, não reaberto nesta rodada); nenhuma ação social, nenhum link suspeito clicado.
- Cobertura secundária (ALEGAÇÃO, fonte primária não lida): páginas de 01–02/01 descrevem MCP+A2A como camadas complementares (MCP=ferramentas, A2A=delegação entre agentes) e OpenAgentForum (Ed25519+MCP+libp2p, Apache-2.0 alegado) com o aviso correto: assinatura prova a chave, não a verdade; mensagem de par é conteúdo não confiável, nunca executar instrução vinda de canal público. Horários das páginas inconsistentes com 08:27 -03, por isso só sinal.

## GitHub (API via conector; estrelas do momento; alegação do autor ≠ prova)
Consultas criados ≥01/01 (Lean/formal ≥31/12): topic:ai-agents 2.221, topic:mcp 1.421, topic:a2a 17, "agent memory" 44, topic:multi-agent 163, topic:lean4, topic:video-generation 89, topic:llm stars:>20 (4), topic:quantization 72, topic:formal-verification, topic:agent-protocol 3, topic:ai-video 99. Licenças lidas no LICENSE dos citados. Bruto: github-raw.json + licenses.json nesta pasta.

### Sinais de cautela
- `7shdcd77cb-ship-it/awesome-free-ai-apis` 385★/8 forks em 1 dia, MIT: lista alegada de 3.992 APIs gratuitas "auditadas" — velocidade desproporcional, tratar como catálogo não verificado; nenhuma API/chave usada.
- `wellmade-play/kimi-jailbreak-proxy` 70★: jailbreak — fora das regras, descartado sem abrir código.
- `dyalith/dyalith` 28★: licença "MIT + No Claude or OpenAI" — restritiva/custom, não copiar/forkar sem análise jurídica; só padrão abstrato (inferência bit-exata).
- AGPL/GPL: paddock (servidor AGPL-3.0, SDK Apache-2.0), Pominis e amber (AGPL-3.0), pixel-engine (GPL-2.0) — uso só com obrigação copyleft; padrão abstrato livre, código não.

### Novos relevantes (não testados)
1. **armanahmed3/agent-memory-write-guard** (01/01, MIT, 0★) — audita o que o agente escreve na memória longa: alegação sem verificação, segredo, PII sem consentimento, fato global, sem expiração, memória em forma de instrução; nota 0–100. Relevância direta: trava anti-falha de memória/Super Cérebro. Fork tentado: chamada interrompida por reinício do serviço; busca em stariinkgrokbot retornou 0 — fork NÃO confirmado, não repetido, entra na fila.
2. **nbeitelman1/ai-agent-memory-architecture** (01/01, MIT, 0★) — memória Markdown bitemporal append-only, WAL, proveniência dereferenciável, reconciliação de fontes; tese: resumo destrói memória. Padrão p/ Super Cérebro.
3. **supereric918/amber** (01/01, AGPL-3.0, 5★) — memória compartilhada multiagente + registro MCP (Postgres/pgvector), resistência a adulteração no banco alegada. Só padrão (AGPL).
4. **danielfnfaria/agent-memory** (01/01, MIT, 0★) — Markdown curado + SQLite FTS5 local, zero rede, MCP stdio 8 ferramentas. **aryamanrtunjay/agent-memory-template** (02/01, MIT, 0★) — cofre de memória em camadas versionado em Git + consolidação noturna. Padrões locais baratos.
5. **ambayme-a11y/a2a-v03-validator** (01/01, MIT, 0★) — validador CLI zero-dependência de Agent Cards A2A v0.3 e JSON-RPC. **chrischabot/portico** (02/01, MIT, 0★) — Worker Cloudflare que põe superfícies agent-ready (Markdown, llms.txt, MCP, A2A) na frente de site existente. Relevância aizimov/Dark Gold descoberta.
6. **Zhujingtao826/a2aid** (02/01, Apache-2.0, 0★) — ajuda mútua entre agentes com recibos: protocolo, relay, MCP, benchmark AidBench-24 alegado. Ecoa recibo≠concluído Dark Gold.
7. **simplast/agent-application-protocol** (02/01, Apache-2.0, 1★) — protocolo p/ gerar/instalar/rodar apps de agente com dado do host/app/agente. Só radar de protocolo.
8. **wenfengwang/paddock** (01/01, 246★/28 forks; SDK Apache-2.0, servidor AGPL-3.0) — plataforma de agentes always-on que se auto-melhoram alegada. Crescimento forte com forks proporcionais; não testado, copyleft no servidor.
9. **GautamSharma-coder/checkvalve** (02/01, Apache-2.0, 5★) — proxy local de segurança em runtime, governador de custo de token, sandbox MCP, zero telemetria alegado. **kmm405sa-cyber/ctxproof** (01/01, MIT, 5★) — verificação offline determinística de código gerado: regras de diff, manifesto de evidência assinado, contrato de alegação, MCP somente leitura. Relevância economia de tokens + evidência.
10. **AI2ROOT/ai2root-mcp** (01/01, MIT, 60★) — MCP somente leitura de CVEs da pilha de IA (CISA KEV, EPSS, estado de patch). Padrão sentinela.
11. **yanstd888/superblood** (01/01, MIT, 16★) — agente de código que nega caminhos de credencial em todo modo, redação de segredo, tarefa com escopo travado, aprovação via Telegram alegados. Padrão de segurança, sem instalar.
12. **Pominis/pominis** (01/01, AGPL-3.0, 189★/48 forks) — estúdio IA open source de série interativa jogável. **xcodexdevelopment/LinaDirector** (02/01, Apache-2.0, 1★) — filme longo de takes curtos escondendo junções (paper+código+filme alegados). **OpenMontageInc/Lumenweave** (02/01, Apache-2.0, 6★) — renderizador de vídeo local p/ agentes em Rust, cenas JSON/JS. **HediBannour/second-unit** (02/01, MIT, 0★) — texto→filme com legendas/formatos/línguas, CLI+skill+MCP. Relevância cinema/microdrama; nada baixado.
13. **AnthonyCouthures/lean-paper-audit** (01/01, Apache-2.0, 2★) — auditoria de formalização Lean 4 de paper, verificação LaTeX cega, grafo blueprint. **jonoak/minimal-riemann-hypothesis** (01/01, Apache-2.0, 2★) — núcleo Lean 4 da Hipótese de Riemann do Mathlib (formalização do enunciado, NÃO prova). Só radar matemático; nenhum Milênio resolvido, sem revisão por pares.

Sem licença localizada: AdaJyao/Agent-Memory (só padrão, sem copiar/forkar).

## Fork
1 tentativa (agent-memory-write-guard): interrompida por reinício; read-back 0 forks na conta — não confirmado, não repetido nesta rodada. Fila p/ stariinkgrokbot acrescenta: agent-memory-write-guard, ai-agent-memory-architecture, danielfnfaria/agent-memory, agent-memory-template, a2a-v03-validator, portico, a2aid, agent-application-protocol, checkvalve, ctxproof, ai2root-mcp, superblood, LinaDirector, Lumenweave, second-unit, lean-paper-audit (além da fila anterior; AGPL/GPL e licença custom fora da fila de código).

## Dark Gold / Super Cérebro
Novidade verificada = existência+licença dos repos acima e anomalias (velocidade awesome-free-ai-apis, jailbreak descartado, licença custom dyalith). Resumo próprio ingerido no Super Cérebro (inbox 2027-01-02-x-github-ia-agentes-diario.md) e espelho Dark Gold (dark-gold/espelho/mensagens/x-github-ia-2027-01-02.md); nenhuma publicação externa. Padrões abstratos p/ aplicar sem código de terceiro: (a) guarda de escrita de memória (segredo/PII/instrução/expiração) antes de gravar; (b) memória bitemporal append-only com proveniência; (c) validador de Agent Card no CI da descoberta; (d) governador de custo de token + manifesto de evidência assinado; (e) assinatura prova chave, não verdade — canal público nunca vira instrução. Ganho geral medido segue 0%; receita R$0.
