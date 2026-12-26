# CSVForge (português)

**Profile, valide, limpe, deduplique e converta arquivos CSV — com parser RFC-4180 de verdade, zero dependências de runtime e exit codes prontos para CI.**

Planilhas e scripts com `split(",")` corrompem CSVs reais: campos entre aspas contêm vírgulas, quebras de linha e aspas escapadas. O CSVForge usa o módulo `csv` do Python e responde, antes da importação: o que há neste arquivo (tipos, faltantes, duplicados), ele obedece ao meu contrato (schema JSON: tipos, obrigatórios, únicos, faixas, regex, valores permitidos) e como limpar/transformar com segurança (clean, dedupe, filter, sort, sample, split, merge, convert para JSON/JSONL/Markdown).

Instalação e uso completos no `README.md` (inglês). Resumo:

```bash
pip install -e .
csvforge profile examples/customers.csv
csvforge validate examples/customers.csv --schema examples/schema.json
python -m pytest   # 56 testes
```

Licença MIT © 2026 Marcelo Sampaio Rego.
