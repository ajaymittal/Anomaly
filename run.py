import os
import argparse
import yaml
from dotenv import load_dotenv

from src.utils.io_utils import read_csv, write_csv
from src.utils.prompt_utils import load_prompt
from src.utils.reporting import build_report
from src.pipeline import build_pipeline


def parse_args():
    p = argparse.ArgumentParser(description="LangChain Gemini Anomaly Pipeline")

    p.add_argument(
        "--sample_csv",
        required=True,
        help="Path to your sample CSV file (e.g. CreditCard.csv)"
    )

    p.add_argument(
        "--metadata_file",
        default="",
        help="Path to metadata/schema file (txt/json/yaml)"
    )

    p.add_argument(
        "--config",
        default="config/config.yaml",
        help="Path to YAML config file"
    )

    p.add_argument(
        "--out_dir",
        default="outputs",
        help="Output folder"
    )

    return p.parse_args()


def main():
    # Load .env (Gemini API key, model)
    load_dotenv()

    args = parse_args()

    # Load config
    with open(args.config, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    # Load prompts (TXT files)
    prompts = {
        "synthetic_generation": load_prompt("prompts/01_synthetic_generation.md"),
        "anomaly_injection": load_prompt("prompts/02_anomaly_injection.md"),
        "anomaly_detection": load_prompt("prompts/03_anomaly_detection.md"),
    }

    # Load input CSV
    sample_df = read_csv(args.sample_csv)

    # Load metadata if provided
    metadata_text = ""
    if args.metadata_file and os.path.exists(args.metadata_file):
        with open(args.metadata_file, "r", encoding="utf-8") as f:
            metadata_text = f.read()

    # Gemini environment
    env = {
        "GEMINI_MODEL": os.getenv("GEMINI_MODEL"),
    }

    # Shared pipeline state
    state = {
        "config": cfg,
        "prompts": prompts,
        "sample_df": sample_df,
        "metadata_text": metadata_text,
        "env": env,
        "steps": {},
        "errors": [],
    }

    # Run LangChain pipeline
    pipeline = build_pipeline()
    final_state = pipeline.invoke(state)

    # Save outputs
    os.makedirs(args.out_dir, exist_ok=True)

    write_csv(final_state["synthetic_df"], os.path.join(args.out_dir, "01_synthetic.csv"))
    write_csv(final_state["anomaly_df"], os.path.join(args.out_dir, "02_with_anomalies.csv"))
    write_csv(final_state["detection_df"], os.path.join(args.out_dir, "03_detection_report.csv"))

    # Build LLM execution validation report
    llm_validation = {
        "provider": "google-gemini",
        "model": env["GEMINI_MODEL"],
        "enabled": cfg["llm"]["enabled"],
        "max_rows_reviewed": cfg["llm"]["max_rows_to_review"],
        "notes": "LLM execution validated via step completion + output artifacts"
    }

    metrics = {
        "synthetic_rows": len(final_state["synthetic_df"]),
        "anomaly_rows": len(final_state["anomaly_df"]),
        "detection_rows": len(final_state["detection_df"]),
    }

    report_path = build_report(
        out_dir=args.out_dir,
        steps=final_state["steps"],
        llm_usage=llm_validation,
        metrics=metrics,
        errors=final_state["errors"],
    )

    print("✅ Done")
    print("Outputs written to:", args.out_dir)
    print("Execution report:", report_path)


if __name__ == "__main__":
    main()
