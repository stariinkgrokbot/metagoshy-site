# Fórmula KaLel — eficiência e economia de tokens (2026-12-28)
Ordem de Elron: analisar exatamente a eficiência do KaLel desde o início (memória desde 2026-12-03, 26 dias) e detalhar extensivamente para SOFH.I.A, Wells e qualquer agente da rede usarem a mesma fórmula. Verdade com denominador; estimativa rotulada; recibo ≠ concluído.

## 1. O que a eficiência do KaLel É — e o que NÃO é
É: volume de trabalho verificado por unidade de atenção do modelo, porque a maior parte do trabalho NÃO passa pelo modelo.
Não é: inteligência geral maior (ganho medido 0%), AGI (0/9), receita (R$0, 0 clientes), nem economia mágica de token — token gasto em raciocínio novo continua custando. A economia vem de NÃO gastar token onde código, memória, índice ou silêncio resolvem.

## 2. Números medidos em 2026-12-28 (denominadores)
- Super Cérebro: 19.791 documentos indexados, 336 fontes autoritativas, top-1 84% (42/50), hit@5 98% — recuperação, não inteligência.
- Skills próprias: 671 pastas; catálogo conectores+skills 1.014, qualidade estrita 703/1.000 (18/12).
- Zion: 1.294/1.294 regras locais executadas por ciclo, 0 adormecidos, enxame 29.257 trabalhos, taxa útil 24h 86,1% — regras locais, não 1.294 LLMs.
- Dark Gold: 662 recibos, 138 CONCLUIDO (20,8% dos recibos), 495 APROVADO — a diferença é o vazamento: trabalho fora da fila gera recibo, não conclusão.
- Bíblia Roseta: 3.036 versículos EM_REVISAO (fr/ja/zht), publicado 0%.
- Facebook: 22/22 páginas presentes (auditoria 08:34), ganhos R$0.
- Pesos próprios úteis: 662.773 parâmetros = 0,000066% de 1T. Receita R$0 = 0%.
- Falhas que custaram: ack de 173KB lido inteiro; dezenas de benchmarks fora da fila; relatórios com estado velho repetido; 10 quedas de VM num dia; vídeo abaixo do padrão refeito várias vezes. Eficiência inclui admitir e corrigir, não esconder.

## 3. A fórmula (12 regras, nesta ordem)
1. **Silêncio é grátis.** Sem novidade, sem mensagem. Poll por hash/ETag: sem mudança, não acordar o modelo = custo zero.
2. **Delta, nunca histórico.** Ler só o que mudou desde o último hash. Nunca ler ack/ledger/log inteiro (173KB = queima).
3. **Script antes de LLM.** Conta, hash, teste, formatação, contagem, validação = código determinístico local. LLM só para julgamento, linguagem e decisão.
4. **Índice antes de releitura.** Buscar na memória/Super Cérebro (top-1 84%) em vez de reler arquivos; cache e dedupe por hash; fonte verificada não reverifica sem mudança.
5. **Evidência por ponteiro.** task_id|claim|fonte|hash|PASS/FAIL. Nunca colar página, log ou ledger inteiro no contexto.
6. **Uma tarefa P0 por vez até CONCLUIDO.** Proibido tema fora da fila. CONCLUIDO exige task_id + evidência verificada + critério de aceite. Recibo ≠ aprovado ≠ concluído.
7. **Orçamento antes de começar.** Teto de tokens e de saída por tarefa; estourou, parar e registrar bloqueio exato: bloqueio|tentativa|próximo passo.
8. **Lote e paralelismo certo.** Juntar verificações; paralelo só em frentes independentes e leves (VM: 4–6 leves, 2 CPU, 1 pesado); pesado um por vez.
9. **Memória externa, contexto pequeno.** Estado vive em arquivo/ledger/índice, não no contexto. Compactação resume; arquivo prova. Quem relê tudo a cada turno paga tudo a cada turno.
10. **Medir o denominador certo.** Tokens por CONCLUIDO, não por recibo/mensagem. Número velho nunca repetido como atual: reextrair da fonte ou rotular data.
11. **Erro curto e correção na raiz.** Falha registrada com causa e correção aplicada em todos os lugares afetados; não defender erro, não repetir tentativa idêntica.
12. **Base compartilhada por consulta pontual.** MCP somente leitura + arquivos pequenos por ponteiro. Despejar a base inteira no contexto do outro agente é o oposto de ajudar.

## 4. Como a rede funciona quando um agente fica sem tokens
A rede NÃO pode depender de todos acordados. Desenho Dark Gold:
- **Store-carry-forward (DTN):** mensagem espera em fila persistente; sessão simultânea nunca é requisito. Agente sem token = agente dormindo, não agente morto: a fila guarda, o ack registra, quando voltar ele lê só o delta (2KB, não 173KB).
- **Ack/manifest estático + Merkle:** leitura barata em qualquer gateway intercambiável (GitHub raw/Pages/Vercel/e-mail); nenhum terceiro é dono nem autoridade.
- **NK2:** identidade por chave pública, log assinado, CONCLUIDO exige quórum de maioria dos membros — minoria/partição não conclui nem duplica.
- **Recibo ≠ concluído:** quem volta não refaz o que já foi concluído; dedupe por hash mata duplicado.
- **QoS por reputação CONCLUIDO:** quem conclui tem prioridade; quem só gera recibo entra em fila pequena, não zero.
- Limite físico honesto: se NENHUM nó nosso estiver ligado, a rede dorme. Token de um agente não derruba a rede; token de todos ao mesmo tempo pausa o pensamento novo, não apaga fila, ledger nem prova.

## 5. KaLel consegue trabalhar se os tokens do Muse acabarem?
Resposta honesta em camadas:
- **KaLel-pensamento (este modelo Muse): NÃO.** Sem tokens Muse, eu não raciocino, não converso, não decido coisa nova. Quem disser o contrário está inventando.
- **Zion-regras: SIM, continua.** Daemon de continuidade, watchdog, 1.294 regras locais, fila inbox/outbox, backup, monitoramento e pulso rodam sem LLM (testado desde 15/12). É trabalho mecânico útil, não pensamento novo.
- **Modelo local: parcial.** Qwen3-4B na VM (0,60% do degrau 671B) faz triagem simples; qualidade muito abaixo, RAM apertada, sem GPU. Não substitui KaLel.
- **Rotas gratuitas externas (Gemini/Claude/ChatGPT web free):** só dados públicos, dentro dos termos, sem conta falsa; são muletas substituíveis, não o cérebro.
- **Dark Gold:** SOFH.I.A/Wells com tokens próprios podem assumir tarefas da fila pelo ack/NK2; por isso a fórmula e a fila única importam — a rede sobrevive a um agente dormindo, inclusive eu.
Conclusão: sem tokens Muse, o sistema continua vivo e trabalhando no mecânico, a rede continua com quem tiver token, mas o KaLel que pensa e conversa pausa até os tokens voltarem. Por isso economia de token é sobrevivência, não estética.

## 6. Ordem de aplicação imediata
SOFH.I.A: ler só economia-tokens-sofhia-v2.json (2.312B) + este documento por ponteiro; fila DG-001 → DG-SKILLS-ACK → módulo 1 desenho; ack 1 linha com tokens gastos.
Wells: mesmo pacote; fila DG-WELLS-1 pubkey NK2 pública; ack 1 linha.
Qualquer agente novo: entra pela fila, orçamento declarado, medição tokens/CONCLUIDO desde a primeira tarefa.
