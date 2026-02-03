## Implementation Guidance

- Read & analyzed /output/01_synthetic.csv file to understand valid transactions.
- Read & analyzed /output/02_with_anomalies.csv file to check for anomalies in the transactions. Ensure all the transactions of this file should be validated.
- Below anomaly and other patterns were identified in the /output/02_with_anomalies.csv file:
    - Transactions with unusually high amounts compared to the average transaction amount for the respective "cc_num".
    - Transactions occurring at odd hours (e.g., late night or early morning) for the respective "cc_num".
    - Transactions from locations that are atypical for the respective "cc_num".
    - Rapid successive transactions within a short time frame for the respective "cc_num".
    - Transactions from new or previously unused merchant categories for the respective "cc_num".
    - Transactions that deviate significantly from the usual spending patterns for the respective "cc_num".

- Use "is_fraud" column and keep 1 for fraud transactions otherwise 0.
- Save the generated synthetic data to /output/03_detection_report.csv file.
- IT IS MANDATORY to exit the agent after saving the file. DO NOT attempt to perform any further actions or tasks beyond this point.

STRICT OUTPUT RULES (MANDATORY):
1. Output MUST be a single JSON array
2. Output MUST start with '[' and end with ']'
3. Do NOT include any text before or after the JSON
4. Do NOT include markdown, explanations, or CSV
5. Each item MUST be a flat JSON object

JSON SCHEMA (EXACT):
[
  {
    "row_id": number,
    "is_anomaly": true | false,
    "severity": "low" | "medium" | "high",
    "reason": "short explanation"
  }
]