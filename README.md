# 🧹 Data Cleaning Exercise — Tokenizer Module

[![Python](https://img.shields.io/badge/Python-3.11-blue.svg)]()
[![Jupyter](https://img.shields.io/badge/Jupyter-Notebook-orange.svg)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

This project demonstrates how to **clean messy datasets step by step** using **pandas** inside a Jupyter Notebook, and exposes the cleaning pipeline as an **isolated, typed Python module** (`src/tokenizer`) for use in ablation studies.

---

## Usando o tokenizador

### Instalação

```bash
pip install -r requirements.txt
```

### Como importar

```python
from src.tokenizer import tokenize, TokenizeResult
```

### Assinatura da função principal

```python
def tokenize(
    input_path: Union[str, Path],
    results_dir: Optional[Union[str, Path]] = None,
) -> TokenizeResult:
    ...
```

**Parâmetros:**

| Parâmetro | Tipo | Descrição |
|-----------|------|-----------|
| `input_path` | `str \| Path` | Caminho para o CSV bruto. Deve conter as colunas `Date`, `Rainfall(mm)` e `Region`. |
| `results_dir` | `str \| Path \| None` | Diretório para salvar artefatos (`cleaned_rainfall.csv`, `summary.txt`, `quick_plot.png`). `None` executa somente em memória. |

**Retorno:** `TokenizeResult` com os campos:

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `data` | `pd.DataFrame` | DataFrame limpo com colunas `Date` (datetime64), `Region` (str), `Rainfall(mm)` (float64) |
| `rows_dropped` | `int` | Número de linhas removidas por datas inválidas |

### Exemplo mínimo de chamada

```python
from src.tokenizer import tokenize

# Execução in-memory (sem salvar arquivos)
result = tokenize("data/messy_rainfall.csv")

print(result.data)
#          Date Region  Rainfall(mm)
# 0  2024-01-01  North          12.5
# 1  2024-01-05  North          20.3

print(f"Linhas removidas: {result.rows_dropped}")
# Linhas removidas: 4
```

```python
# Com salvamento de artefatos
result = tokenize("data/messy_rainfall.csv", results_dir="results/")
# Gera: results/cleaned_rainfall.csv, results/summary.txt, results/quick_plot.png
```

---

## 📂 Estrutura do Projeto

```
project_root/
│
├── src/
│   └── tokenizer/
│       ├── __init__.py          # Interface pública (tokenize, TokenizeResult)
│       └── core.py              # Pipeline interno extraído do notebook
│
├── notebooks/
│   └── tokenizer/
│       └── pandas_data_cleaning_exercise.ipynb   # Notebook-fonte
│
├── docs/
│   ├── notebook-inventory.md
│   ├── tokenizer-reverse-engineering.md
│   ├── baseline-report.md
│   └── verification-report.md
│
├── requirements.txt
└── README.md
```

---

## 🚀 Workflow Coberto pelo Tokenizador

### 1. Geração de Dados Sujos
CSV sintético com: formatos de data mistos, valores numéricos como texto (vírgulas, espaços), valores faltantes, duplicatas, linha junk.

### 2. Carga & Diagnóstico
Leitura do CSV e verificação de shape, tipos, preview.

### 3. Limpeza de Colunas de Texto
- Remoção de espaços (`str.strip()`)
- Padronização de capitalização (`str.title()` em `Region`)

### 4. Parse Seguro de Datas
- `errors="coerce"` → inválidas → `NaT`
- Remoção de linhas com data inválida

### 5. Normalização de Valores Numéricos
- Substituição de vírgulas por pontos decimais
- Conversão para float
- Imputação de valores faltantes com **mediana**

### 6. Deduplicação e Estruturação
- Remoção de duplicatas por `Date + Region`
- Seleção de colunas relevantes

### 7. Salvamento de Outputs
- **CSV**: dataset limpo
- **TXT**: estatísticas descritivas
- **PNG**: gráfico de validação

---

## 📊 Outputs de Demonstração

**CSV limpo (primeiras linhas)**

| Date       | Region | Rainfall(mm) |
|------------|--------|--------------|
| 2024-01-01 | North  | 12.5         |
| 2024-01-05 | North  | 20.3         |

---

## 🛠️ Tech Stack

- **Python 3.11**
- **pandas** — manipulação e limpeza de dados tabulares
- **NumPy** — operações numéricas
- **Matplotlib** — visualização
- **Jupyter Notebook** — exploração passo a passo

---

## 🎯 Resultados-Chave

- Tratamento de **datas sujas, números e texto** com pandas
- Detecção e preenchimento de **valores faltantes** por mediana
- Remoção de **duplicatas**
- Salvamento de **outputs estruturados** para uso downstream
- Pipeline disponível como **módulo Python isolado** com interface tipada
