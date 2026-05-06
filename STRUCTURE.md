# Estrutura do Repositório

## Árvore de Diretórios

```
project_root/
│
├── src/
│   ├── tokenizer/                          # NOVO — pacote isolado do tokenizador
│   │   ├── __init__.py                     # Interface pública; define __all__ explicitamente
│   │   ├── core.py                         # Lógica principal extraída dos notebooks
│   │   └── [sub-módulos adicionais]        # Layout exato determinado pela Skill 2
│   │                                       # ex: preprocessing.py, vocab.py, etc.
│   └── [arquivos existentes]               # NÃO MODIFICAR — fora de escopo
│
├── notebooks/
│   ├── tokenizer/                          # Notebooks-fonte do tokenizador
│   │   └── *.ipynb                         # Podem receber anotações; lógica não deve ser alterada
│   └── [demais notebooks]                  # NÃO MODIFICAR — intocáveis
│
├── docs/
│   ├── notebook-inventory.md               # NOVO (Skill 1) — inventário de todos os notebooks
│   ├── tokenizer-reverse-engineering.md    # NOVO (Skill 2) — contrato de I/O, ordem de execução
│   ├── baseline-report.md                  # NOVO (Skill 3) — estado do codebase pré-transformação
│   ├── verification-report.md              # NOVO (Skill 7) — resultado da porta de verificação
│   └── security-waivers.md                 # CONDICIONAL — apenas se CVE CRITICAL ou
│                                           # credencial hardcoded for encontrado
│
├── requirements.txt                        # REESCRITO do zero (Skill 6)
└── README.md                               # ATUALIZADO — seção "Usando o tokenizador"
```

---

## Regras

1. `src/tokenizer/` deve ser um pacote Python válido com `__init__.py`. Nenhum script solto com código do tokenizador é permitido fora deste pacote.
2. `src/tokenizer/__init__.py` declara `__all__` com lista explícita dos símbolos públicos. Re-exports com `from módulo import *` são proibidos.
3. O layout interno de `src/tokenizer/` (quantos sub-módulos, nomes) é determinado pela Skill 2 com base na complexidade do tokenizador encontrado nos notebooks. O agente deve documentar e justificar a decisão de layout em `docs/tokenizer-reverse-engineering.md`.
4. Nenhum arquivo é criado na raiz do projeto além de `requirements.txt` e `README.md`, que já existem.
5. A pasta `docs/` deve ser criada se não existir. Nenhum arquivo pré-existente em `docs/` deve ser deletado ou sobrescrito por esta transformação.
6. Nenhum notebook fora de `notebooks/tokenizer/` deve ser movido, renomeado, criado ou modificado.

---

## Artefatos Obrigatórios

Estes arquivos devem existir após a transformação. Stubs com conteúdo mínimo são aceitáveis onde indicado; arquivos vazios não são aceitáveis em nenhum caso.

| Artefato | Conteúdo mínimo obrigatório |
|---|---|
| `src/tokenizer/__init__.py` | `__all__`, interface pública com type hints e docstrings |
| `src/tokenizer/core.py` | Código extraído dos notebooks, executável sem erros |
| `docs/notebook-inventory.md` | Lista de todos os notebooks lidos; classificação (tokenizador / outro); uma linha de propósito por notebook |
| `docs/tokenizer-reverse-engineering.md` | Contrato de I/O (tipos de entrada e saída); ordem de execução das células relevantes; dependências externas identificadas; paths/credenciais encontrados; decisão de layout do módulo |
| `docs/baseline-report.md` | O que executa, o que falha e com qual erro no codebase antes de qualquer modificação |
| `docs/verification-report.md` | Resultado PASS/FAIL de cada critério da Barra de Qualidade, com saída literal da ferramenta |
| `requirements.txt` | Dependências reais com versões `==`; comentários de origem por dependência |
| `README.md` | Seção "Usando o tokenizador" com: como importar, assinatura da função principal, exemplo mínimo de chamada |

`[default — not in brief]` Os seguintes artefatos são **opcionais** e não devem ser criados a menos que o agente encontre necessidade técnica justificada: `pyproject.toml`, `CHANGELOG.md`, `docs/adr/`, `.env.example`. `docs/security-waivers.md` deve ser criado **apenas** se CVE CRITICAL ou credencial hardcoded for identificado.

---

## API do Pacote

O pacote `src/tokenizer` deve expor, no mínimo:

- **Uma função ou classe de entrada principal** que recebe o(s) input(s) do tokenizador e retorna o(s) output(s) — tipada, documentada, sem expor internos de `core.py`.
- **Quaisquer tipos de dados** de entrada/saída que o consumidor precise importar explicitamente (ex: `dataclass`, `TypedDict`, `NamedTuple`).

Os nomes exatos dos símbolos exportados são determinados na Skill 5 com base no contrato de I/O mapeado na Skill 2, e devem ser listados em `docs/tokenizer-reverse-engineering.md` antes de a interface ser implementada.