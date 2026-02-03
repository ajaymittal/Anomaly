# LangChain Multi-Prompt Pipeline (CSV -> CSV)

## Your requirements covered
✅ Separate python file per step  
✅ Prompts stored in `prompts/*.txt`  
✅ Executable runner `run.py` with placeholders  
✅ API key file supported via `.env`  
✅ Execution report to validate LLM execution (`outputs/execution_report.json`)  

---

## Setup
```bash
pip install -r requirements.txt
```

Create `.env`:
```bash
cp .env.example .env
# put your OPENAI_API_KEY inside .env
```

---

## Run
```bash
python run.py --sample_csv path/to/sample.csv --metadata_file path/to/metadata.txt --out_dir outputs
```

---

## Outputs
- `outputs/01_synthetic.csv`
- `outputs/02_with_anomalies.csv`
- `outputs/03_detection_report.csv`
- `outputs/execution_report.json`

---

## Where to paste your prompts?
Replace the contents of these files with your real prompts:
- `prompts/01_synthetic_generation.txt`
- `prompts/02_anomaly_injection.txt`
- `prompts/03_anomaly_detection.txt`

---

## Important note
For reliability, these steps expect the LLM to return STRICT JSON.
If your prompt currently returns CSV, I can modify parser logic to accept CSV output too.
