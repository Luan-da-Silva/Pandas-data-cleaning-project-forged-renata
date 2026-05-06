# Skills de Transformação

## Ciclo de Vida

As skills seguem o ciclo **Analisar → Projetar → Construir → Verificar**. Cada skill só pode iniciar após a anterior ter produzido seu artefato de saída e verificado sua condição de halt. Nenhuma skill pode ser pulada.

---

## Skill 1 — Inventário de Notebooks

**O que faz**: Lê todos os notebooks `.ipynb` acessíveis ao agente sem modificar nenhum arquivo. Classifica cada notebook como "tokenizador" ou "outro". Documenta o propósito de cada um.

**Entrada**: Todos os arquivos `.ipynb` acessíveis ao agente (locais ou via URL Colab).

**Saída**: `docs/notebook-inventory.md` contendo:
- Lista completa de notebooks encontrados com path ou URL
- Classificação de cada um: `tokenizador` | `outro`
- Uma linha descrevendo o propósito observado de cada notebook
- Lista dos notebooks do tokenizador que serão usados como fonte nas Skills 2–4

**Condição de halt**:
- Qualquer notebook classificado como `tokenizador` está inacessível, corrompido ou não pode ser lido → parar, registrar quais notebooks são inacessíveis, reportar ao PM antes de prosseguir.
- Não é possível distinguir quais notebooks pertencem ao tokenizador com base no conteúdo → parar e solicitar ao PM que identifique explicitamente os notebooks-fonte.

---

## Skill 2 — Engenharia Reversa do Tokenizador

**O que faz**: Analisa em detalhe os notebooks do tokenizador identificados na Skill 1. Mapeia o fluxo completo de execução, sem modificar nenhum arquivo de código.

**Entrada**: Notebooks do tokenizador (lidos na Skill 1).

**Saída**: `docs/tokenizer-reverse-engineering.md` contendo obrigatoriamente:
- **Contrato de I/O**: tipo e formato de cada argumento de entrada e de cada valor de retorno da operação principal de tokenização
- **Ordem de execução**: sequência obrigatória das células relevantes, marcando células com estado que devem ser executadas antes de outras
- **Dependências externas**: lista de todos os pacotes importados, com versão se especificada nos notebooks ou em comentários
- **Configurações de ambiente**: paths, credenciais, variáveis de configuração hardcoded encontrados
- **Decisão de layout**: quantos arquivos serão criados em `src/tokenizer/`, nomes e responsabilidade de cada um — justificada pela estrutura observada nos notebooks
- **Símbolos públicos planejados**: lista preliminar dos símbolos que serão expostos em `__all__`

**Condição de halt**:
- A ordem de execução das células não pode ser determinada por dependências circulares ou efeitos colaterais em ordem ambígua → parar, documentar a ambiguidade exata (células envolvidas) em `docs/tokenizer-reverse-engineering.md`, e reportar ao PM.
- O tokenizador depende de API exclusiva do Google Colab sem alternativa local identificável (ex: `google.colab.drive`, autenticação OAuth Colab) → parar, documentar a dependência, e reportar ao PM — a integração local pode ser inviável sem substituição de infraestrutura.
- O contrato de I/O não pode ser inferido (nenhum exemplo de chamada, outputs implícitos, sem anotações) → parar, documentar o que foi possível inferir e o que está faltando, e reportar ao PM.

---

## Skill 3 — Baseline Não-Regressivo

**O que faz**: Registra o estado do codebase **antes de qualquer modificação de arquivo**. Tenta executar o script de ablação existente. Separa falhas atribuíveis à ausência do tokenizador de falhas pré-existentes no restante do codebase.

**Entrada**: Codebase existente no estado atual; `docs/notebook-inventory.md` (Skill 1) para contexto sobre o fluxo esperado.

**Saída**: `docs/baseline-report.md` contendo:
- Resultado da tentativa de execução da ablação (sucesso parcial / erro / qual erro / traceback)
- Identificação de cada falha como: `ATRIBUÍVEL_AO_TOKENIZADOR` | `PRÉ-EXISTENTE` | `INDETERMINADO`
- Lista dos arquivos relevantes ao fluxo da ablação encontrados no codebase

**Condição de halt**:
- A ablação falha por razões classificadas como `PRÉ-EXISTENTE` (módulo quebrado, dependência ausente em parte não relacionada ao tokenizador) → parar, documentar em `docs/baseline-report.md`, e reportar ao PM. **Não iniciar a Skill 4 até que o PM confirme explicitamente** se essas falhas pré-existentes estão fora do escopo ou autorize correção pontual.

---

## Skill 4 — Extração para Módulo Python

**O que faz**: Extrai o código relevante dos notebooks do tokenizador para `src/tokenizer/`, seguindo o layout decidido na Skill 2. Preserva a lógica original sem refatorar. Parametriza todos os paths e configurações hardcoded do Colab identificados na Skill 2.

**Entrada**: `docs/tokenizer-reverse-engineering.md` (contrato de I/O, ordem de execução, layout); notebooks do tokenizador.

**Saída**:
- `src/tokenizer/core.py` e demais sub-módulos conforme layout da Skill 2, com código extraído na ordem correta de execução
- `grep -rn "/content/\|/gdrive/\|/root/" src/tokenizer/` retorna vazio
- `detect-secrets scan src/tokenizer/` retorna JSON com `results: {}`

**Condição de halt**:
- Uma célula contém lógica que só funciona no ambiente Colab sem alternativa local identificável → parar, documentar a célula problemática com seu conteúdo em `docs/tokenizer-reverse-engineering.md`, e reportar ao PM.
- O código extraído possui dependência implícita de estado global de outra célula que não pode ser parametrizada sem alterar a semântica do tokenizador → parar, documentar o estado compartilhado e a ambiguidade, e reportar ao PM.
- `detect-secrets scan src/tokenizer/` retorna findings após a parametrização → parar, listar os findings no relatório, e reportar ao PM antes de prosseguir.

---

## Skill 5 — Interface Abstrata

**O que faz**: Cria `src/tokenizer/__init__.py` com a interface pública do tokenizador. Define `__all__` explicitamente. Adiciona type hints e docstrings nos símbolos públicos. Garante que o consumidor pode usar o tokenizador importando apenas de `src.tokenizer` sem acessar `core.py` diretamente. Atualiza o `README.md` com instruções de uso.

**Entrada**: `src/tokenizer/core.py` e sub-módulos (Skill 4); contrato de I/O e lista de símbolos públicos planejados de `docs/tokenizer-reverse-engineering.md` (Skill 2).

**Saída**:
- `src/tokenizer/__init__.py` com `__all__`, type hints completos e docstrings na interface pública
- `mypy src/tokenizer/__init__.py --ignore-missing-imports` retorna 0 erros
- `pydocstyle src/tokenizer/__init__.py` retorna 0 erros
- `README.md` atualizado com seção "Usando o tokenizador" contendo: como importar, assinatura(s) da(s) função(ões) principal(is), e um exemplo mínimo de chamada funcional

**Condição de halt**:
- O tokenizador tem múltiplos padrões de chamada incompatíveis entre os diferentes notebooks (assinaturas distintas para o mesmo conceito, comportamentos mutuamente exclusivos) → parar, listar os padrões conflitantes com contexto de origem (qual notebook, qual célula) em `docs/tokenizer-reverse-engineering.md`, e reportar ao PM para definição da interface canônica antes de implementar.

---

## Skill 6 — Reescrita do requirements.txt

**O que faz**: Deriva as dependências reais a partir dos imports encontrados em todos os notebooks (tokenizador + demais, lidos na Skill 1). Pina todas as versões com `==`. Adiciona comentários de origem. Remove do arquivo original tudo que não tem evidência de uso real nos notebooks.

**Entrada**: `docs/notebook-inventory.md` (imports dos notebooks); `docs/tokenizer-reverse-engineering.md` (dependências do tokenizador); `requirements.txt` original (referência, não fonte da verdade).

**Saída**:
- `requirements.txt` reescrito com: pacotes com evidência de uso, versões `==`, comentário `# origem: <nome-do-notebook>` por dependência
- `grep -v "^#" requirements.txt | grep -v "^$" | grep -v "=="` retorna vazio
- `pip install -r requirements.txt` (Python 3.11) conclui sem erros

**Condição de halt**:
- Dois notebooks requerem versões incompatíveis do mesmo pacote → parar, documentar o conflito (pacote, versão A, origem A, versão B, origem B) em `docs/tokenizer-reverse-engineering.md`, e reportar ao PM. Não resolver conflito de versão sem autorização.
- A versão de um pacote crítico para o tokenizador não está especificada em nenhum notebook → usar a versão mais recente compatível com Python 3.11, documentar a decisão com `# [default — not in brief]` no `requirements.txt`, e listar os casos em `docs/tokenizer-reverse-engineering.md`.

---

## Skill 7 — Porta de Verificação *(terminal — nenhuma skill executa após falha aqui)*

**O que faz**: Executa todos os critérios da Barra de Qualidade do CLAUDE.md em sequência rigorosa. Na primeira falha, para completamente e emite relatório estruturado. Não tenta auto-corrigir.

**Entrada**: Codebase com todas as transformações das Skills 1–6 aplicadas.

**Saída**: `docs/verification-report.md` com resultado `PASS` ou `FAIL` para cada critério, saída literal do comando, e — em caso de `FAIL` — o arquivo envolvido e a linha relevante.

**Sequência de verificação** (executar nesta ordem; parar na primeira falha):

| # | Critério | Comando | Limiar |
|---|---|---|---|
| 1 | Paths Colab hardcoded | `grep -rn "/content/\|/gdrive/\|/root/" src/tokenizer/` | saída vazia |
| 2 | Secrets no código extraído | `detect-secrets scan src/tokenizer/` | `results: {}` |
| 3 | Type hints na interface | `mypy src/tokenizer/__init__.py --ignore-missing-imports` | 0 erros |
| 4 | Docstrings na interface | `pydocstyle src/tokenizer/__init__.py` | 0 erros |
| 5 | Versões pinadas | `grep -v "^#" requirements.txt \| grep -v "^$" \| grep -v "=="` | saída vazia |
| 6 | Ambiente reproduzível | `pip install -r requirements.txt` | 0 erros |
| 7 | Isolamento do módulo | `grep -rn "from src\.\|import src\." src/tokenizer/` | saída vazia |
| 8 | Ablação end-to-end | execução do script de ablação | 0 erros em runtime |

**Condição de halt**: Qualquer critério resulta em `FAIL` → parar imediatamente. Registrar em `docs/verification-report.md`: o número e nome do critério, o comando executado, a saída literal, e o(s) arquivo(s) com linha(s) envolvida(s). Reportar ao PM com o relatório. **O agente não deve tentar auto-corrigir e re-executar a porta de verificação** — corrija na skill correspondente e reinicie a porta do zero.
```

---

**Nota sobre desvios do template padrão:** Este contrato omite deliberadamente as Skills de *Code Hardening* (tipagem no codebase inteiro), *Security Pass* completo, *Test Coverage* e *Observability* — todas explicitamente excluídas pelo PM brief. A Skill 2 (*Engenharia Reversa*) substitui o *Impact Analysis* padrão, pois o risco central aqui não é dependências downstream mas lógica implícita em notebooks sem documentação. A ausência de cobertura de testes foi formalizada como waiver rastreável ao brief, não omitida silenciosamente.