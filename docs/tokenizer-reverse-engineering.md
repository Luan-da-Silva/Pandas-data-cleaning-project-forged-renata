# Engenharia Reversa do Tokenizador

Fonte: `notebooks/tokenizer/pandas_data_cleaning_exercise.ipynb`

---

## Contrato de I/O

### Entrada

| Parâmetro | Tipo | Semântica |
|-----------|------|-----------|
| `input_path` | `str \| pathlib.Path` | Caminho para o CSV bruto. O arquivo deve conter as colunas `Date` (str), `Rainfall(mm)` (str), `Region` (str) e opcionalmente `Note` (str). |
| `results_dir` | `str \| pathlib.Path \| None` | Diretório de saída para persistência de artefatos. `None` → execução in-memory sem salvar. |

### Saída

| Campo | Tipo | Semântica |
|-------|------|-----------|
| `data` | `pandas.DataFrame` | DataFrame limpo com 3 colunas: `Date` (`datetime64[ns]`), `Region` (`str`), `Rainfall(mm)` (`float64`). Deduplicado e ordenado por `(Date, Region)`. |
| `rows_dropped` | `int` | Número de linhas removidas na etapa de parse de datas por conterem datas inválidas ou vazias. |

Artefatos opcionais (apenas quando `results_dir` é fornecido):
- `results_dir/cleaned_rainfall.csv` — CSV limpo
- `results_dir/summary.txt` — `df.describe(include="all")`
- `results_dir/quick_plot.png` — Gráfico de linha por região

---

## Ordem de Execução das Células

| # Célula | Tipo | Descrição | Estado Gerado |
|----------|------|-----------|---------------|
| 1 | Markdown | Título e visão geral | — |
| 2 | Código | Imports + configuração de paths (`PROJECT_ROOT`, `DATA_DIR`, `RESULTS_DIR`) | `PROJECT_ROOT`, `DATA_DIR`, `RESULTS_DIR` |
| 3 | Markdown | Descrição dos defeitos intencionais | — |
| 4 | Código | Geração do CSV sintético (`raw_df`) e salvamento em `DATA_DIR/messy_rainfall.csv` | `raw_df`, arquivo CSV |
| 5 | Código | Leitura do CSV de volta (`df`); diagnóstico de shape e head | `df` (7 × 4) |
| 6 | Código | Limpeza de colunas texto: strip + title-case de `Region` | `df` modificado in-place |
| 7 | Código | Parse de datas com `errors="coerce"`; remoção de linhas com `NaT`; criação de `Date_parsed` | `df` reduzido (3 linhas), coluna `Date_parsed` |
| 8 | Código | Normalização de `Rainfall(mm)` → `Rainfall_norm` (vírgula→ponto, cast float, mediana fill) | coluna `Rainfall_norm` |
| 9 | Código | Deduplicação por `(Date_parsed, Region)`; seleção e renomeação de colunas; ordenação | `clean` DataFrame final (2 linhas) |
| 10 | Código | Persistência: CSV, TXT, PNG | arquivos em `RESULTS_DIR` |
| 11 | Markdown | Recap | — |

**Ordem obrigatória**: Células 2 → 4 → 5 → 6 → 7 → 8 → 9 → 10. Células de markdown são opcionais para execução.

**Estado global crítico**: `df` é modificado in-place pelas células 6, 7 e 8. A ordem de execução não é ambígua — cada célula depende do estado produzido pela anterior de forma linear.

---

## Dependências Externas

| Pacote | Importação no Notebook | Versão Especificada | Nota |
|--------|----------------------|---------------------|------|
| `pandas` | `import pandas as pd` | não especificada | principal dependência para manipulação de DataFrames |
| `numpy` | `import numpy as np` | não especificada | importado mas não chamado diretamente (pandas usa internamente) |
| `matplotlib` | `import matplotlib.pyplot as plt` | não especificada | geração do gráfico de validação |
| `pathlib` | `from pathlib import Path` | — | stdlib Python 3.4+, sem instalação necessária |

**Resolução de versões**: nenhum notebook especifica versões. Serão usadas as versões mais recentes compatíveis com Python 3.11 disponíveis em tempo de instalação, documentadas com `# [default — not in brief]` no `requirements.txt`.

---

## Configurações de Ambiente

### Paths Hardcoded nos Outputs (NÃO no código)

Os outputs das células contêm paths Windows:
- `D:\DS Projects\pandas-data-cleaning-project` (célula 2, output)
- `D:\DS Projects\pandas-data-cleaning-project\data\messy_rainfall.csv` (célula 4, output)
- etc.

**Estes paths estão nos outputs armazenados do notebook, NÃO no código-fonte das células.** O código usa exclusivamente `Path().resolve().parent` para resolução dinâmica. Nenhuma parametrização adicional é necessária.

### Paths no Código

```python
PROJECT_ROOT = Path().resolve().parent  # relativo ao CWD no momento da execução
DATA_DIR = PROJECT_ROOT / "data"
RESULTS_DIR = PROJECT_ROOT / "results"
```

Na extração para módulo Python, esses paths são substituídos por parâmetros de função (`input_path: Path`, `results_dir: Optional[Path]`).

### Credenciais / Secrets

Nenhuma credencial, API key, token ou secret encontrado no notebook.

---

## Decisão de Layout do Módulo

### Estrutura

```
src/tokenizer/
├── __init__.py   # Interface pública; define __all__
└── core.py       # Lógica extraída do notebook
```

### Justificativa

O notebook implementa um pipeline linear com 5 etapas de transformação claramente distintas e uma etapa de persistência. A complexidade total é baixa (≈60 linhas de código efetivo). Um único `core.py` é suficiente para conter toda a lógica sem necessidade de sub-módulos adicionais.

Sub-módulos (`preprocessing.py`, `io.py`, etc.) só seriam justificados se cada módulo ultrapassasse ≈150 linhas ou tivesse responsabilidades claramente independentes. Não é o caso aqui.

---

## Símbolos Públicos Planejados (`__all__`)

| Símbolo | Tipo | Responsabilidade |
|---------|------|-----------------|
| `TokenizeResult` | `dataclass` | Tipo de retorno estruturado com `data: pd.DataFrame` e `rows_dropped: int` |
| `tokenize` | `function` | Ponto de entrada principal — recebe path do CSV bruto e retorna `TokenizeResult` |

**Nota**: `generate_messy_data`, `clean_text_columns`, `parse_dates`, `normalize_numeric`, `deduplicate`, `save_outputs`, `run_pipeline` são funções internas de `core.py` não expostas na interface pública.
