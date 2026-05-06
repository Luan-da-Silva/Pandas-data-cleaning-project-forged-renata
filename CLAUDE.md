# Padrões do Projeto — Integração do Tokenizador (Ablação ICML)

## Visão Geral

Após a transformação, o repositório deve conter o tokenizador extraído dos notebooks Google Colab como um módulo Python isolado (`src/tokenizer/`), com uma interface pública tipada e documentada que permita ao pesquisador executar a ablação sem compreender os internos do tokenizador. O modelo de qualidade que rege esta transformação é orientado pelos sub-atributos ISO/IEC 25010 de **Analisabilidade** (a interface deve ser autoexplicativa para o consumidor — nomes, tipos e docstrings substituem a necessidade de ler `core.py`) e **Modificabilidade** (o tokenizador deve estar suficientemente isolado para que mudanças futuras nele não se propaguem para o restante do codebase). Atributos de confiabilidade aprofundada, segurança em produção, testabilidade e observabilidade são explicitamente flexibilizados dado o contexto de protótipo de pesquisa com prazo urgente — todas as flexibilizações estão formalizadas na seção de Waivers abaixo.

---

## Regras

### Interface do tokenizador

1. Todos os símbolos listados em `__all__` de `src/tokenizer/__init__.py` carregam type hints completos (parâmetros e retorno).
   Verificado por: `mypy src/tokenizer/__init__.py --ignore-missing-imports` retorna 0 erros.

2. Todos os símbolos listados em `__all__` de `src/tokenizer/__init__.py` carregam docstring descrevendo: propósito, parâmetros (nome, tipo, semântica), tipo de retorno e um exemplo mínimo de chamada.
   Verificado por: `pydocstyle src/tokenizer/__init__.py` retorna 0 erros.

3. `src/tokenizer/__init__.py` declara `__all__` explicitamente. Re-exports com `*` são proibidos.
   Verificado por: `grep -n "import \*" src/tokenizer/__init__.py` retorna vazio.

### Segurança mínima

4. Nenhum path absoluto do ambiente Colab hardcoded no código extraído.
   Verificado por: `grep -rn "/content/\|/gdrive/\|/root/" src/tokenizer/` retorna vazio.

5. Nenhum secret, credencial, API key ou token hardcoded no código extraído.
   Verificado por: `detect-secrets scan src/tokenizer/` — o JSON de saída deve ter `results: {}`.

6. Todo path ou valor de configuração específico do ambiente Colab identificado nos notebooks deve ser substituído por parâmetro de função ou por `os.environ.get("NOME_VAR")`. Nenhum valor padrão pode ser um path Colab.
   Verificado por: ausência de paths Colab (Regra 4) combinada com presença de `os.environ.get` ou parâmetro de função no ponto de configuração.

### Dependências

7. O `requirements.txt` reescrito declara **apenas** pacotes efetivamente importados nos notebooks. Cada entrada contém um comentário de origem indicando o notebook que gerou a dependência.
   Verificado por: o agente lista os imports encontrados em `docs/tokenizer-reverse-engineering.md` e os confronta com o `requirements.txt` final linha a linha antes de concluir a Skill 6.

8. Todas as versões de dependências são pinadas com `==`. Sem `>=`, `~=` ou versões abertas.
   Verificado por: `grep -v "^#" requirements.txt | grep -v "^$" | grep -v "==" requirements.txt` retorna vazio.

9. O ambiente é reproduzível a partir do `requirements.txt` no Python 3.11.
   Verificado por: `pip install -r requirements.txt` conclui sem erros.

### Isolamento do módulo

10. O código em `src/tokenizer/` não importa de outros módulos do codebase existente — apenas de bibliotecas externas e da stdlib Python.
    Verificado por: `grep -rn "from src\." src/tokenizer/ && grep -rn "import src\." src/tokenizer/` retornam vazios (ajustar o prefixo do pacote ao nome real após inspecionar o codebase na Skill 1).

11. Nenhum notebook fora dos notebooks do tokenizador é modificado.
    Verificado por: `git diff --name-only` não lista nenhum `.ipynb` que não seja do tokenizador.

---

## Waivers

| Regra padrão omitida | Justificativa |
|---|---|
| Cobertura de testes unitários e de integração | PM brief explicitamente exclui testes do escopo desta transformação |
| `mypy --strict` em todo o codebase | Apenas a interface pública do tokenizador requer type hints; o codebase existente está fora de escopo de modificação |
| `pydocstyle` em todo o codebase | Apenas `src/tokenizer/__init__.py` exige docstrings; regra scoped à interface pública |
| `ruff` / linting no codebase existente e internos do tokenizador | Codebase existente fora de escopo; internos do tokenizador preservam lógica original sem refatoração |
| Complexidade ciclomática (`radon cc`) | Código extraído dos notebooks pode ser complexo por design de pesquisa; sem requisito de refatoração |
| `pip-audit --fail-on HIGH` bloqueante | Sem requisitos de segurança declarados; se CVE de severidade CRITICAL for encontrado, documentar em `docs/security-waivers.md` e reportar ao PM — **não bloqueia** a transformação, mas **não pode ser silenciado** |
| CI/CD pipeline | PM brief explicitamente exclui CI/CD do escopo |
| Substituição de `print()` por `logging` | Sem requisitos de observabilidade; `print()` nos internos do tokenizador é aceitável |
| `CHANGELOG.md`, `docs/adr/` | Contexto de protótipo de pesquisa; overhead documental fora do prazo |

---

## Barra de Qualidade

| Critério | Ferramenta / Comando | Limiar |
|---|---|---|
| Ablação executa do início ao fim | execução manual do script de ablação | 0 erros em runtime |
| Paths Colab hardcoded no código extraído | `grep -rn "/content/\|/gdrive/\|/root/" src/tokenizer/` | 0 ocorrências |
| Secrets no código extraído | `detect-secrets scan src/tokenizer/` | `results: {}` no JSON de saída |
| Type hints na interface pública | `mypy src/tokenizer/__init__.py --ignore-missing-imports` | 0 erros |
| Docstrings na interface pública | `pydocstyle src/tokenizer/__init__.py` | 0 erros |
| Versões pinadas no requirements.txt | `grep -v "^#" requirements.txt \| grep -v "^$" \| grep -v "=="` | 0 linhas não-pinadas |
| Ambiente reproduzível | `pip install -r requirements.txt` (Python 3.11) | 0 erros de instalação |
| Isolamento do módulo | `grep -rn "from src\.\|import src\." src/tokenizer/` | 0 ocorrências |