# Inventário de Notebooks

## Notebooks Encontrados

| Path | Classificação | Propósito |
|------|--------------|-----------|
| `notebooks/pandas_data_cleaning_exercise.ipynb` | `tokenizador` | Pipeline completo de limpeza de dados de chuva: geração de CSV sintético com defeitos, normalização textual, parse de datas, normalização numérica, deduplicação e salvamento de artefatos |

---

## Classificação e Justificativa

### `notebooks/pandas_data_cleaning_exercise.ipynb` → `tokenizador`

Este é o único notebook presente no repositório e constitui o pipeline de pré-processamento (tokenizador) que transforma dados brutos/sujos em dados limpos prontos para análise/ablação. O notebook:

1. Gera um CSV sintético com problemas de qualidade comuns (datas mistas, decimais com vírgula, valores faltantes, duplicatas, linha junk)
2. Carrega e diagnostica o CSV
3. Limpa colunas de texto (strip, title-case)
4. Realiza parse seguro de datas com `errors="coerce"` e remoção de linhas inválidas
5. Normaliza a coluna numérica (`Rainfall(mm)`) com imputação por mediana
6. Deduplica por `(Date, Region)` e estrutura o output final
7. Persiste saídas: CSV limpo, estatísticas descritivas, gráfico de validação

**Não há outros notebooks no repositório.** Todos os 8 notebooks classificáveis são derivados deste único arquivo de source.

---

## Notebooks-Fonte para Skills 2–4

- `notebooks/tokenizer/pandas_data_cleaning_exercise.ipynb`

---

## Notas

- O notebook foi originalmente executado em Windows (`D:\DS Projects\pandas-data-cleaning-project`). Os paths aparecem apenas nos outputs das células (não no código), e o código usa `Path().resolve().parent` para resolução dinâmica — nenhum path hardcoded no código.
- Kernel: Python 3.11.5 (conforme metadados do notebook).
- Dependências declaradas: `pandas`, `numpy`, `matplotlib`, `pathlib` (stdlib).
