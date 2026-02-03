## Implementation Guidance 

- Read & analyzed Credit Card Schema.csv file and generate data based on its structure. Below is the schema information for reference: 
	-- Column Name, Data Type 
- Read & analyzed /output/01_synthetic.csv file to understand the data, distributions, and relationships between columns. 
- Keep "is_fraud" column empty while generating synthetic data. 
- Generate a synthetic dataset with 1,000 rows that adheres to the following criteria: 
	- This data should mimic the statistical properties and patterns of the original data while ensuring no real data points are replicated. 
	- All the columns should have meaningful values that align with the data types and distributions found in the original data. 
	- IT IS CRUCIAL & MANDATORY to have few valid and fraud transactions of the same "cc_num" in the synthetic data to reflect real-world scenarios and also met below scenarios: 
	- At least 30% of the total transactions should be labeled as fraud. This contains: 
		- Few transactions valued more than their average transaction amount for the respective "cc_num". 
		- Few transactions occurring at unusual times (e.g., late night or early morning) for the respective "cc_num". 
		- Few transactions from locations that are atypical for the respective "cc_num". 
		- Few rapid successive transactions within a short time frame for the respective "cc_num". 
		- Few transactions from new or previously unused merchant categories for the respective "cc_num". 
		- Few transactions that deviate significantly from the usual spending patterns for the respective "cc_num". 
	- At least 10% of the "cc_num" should have both valid and fraud transactions. 
- Keep "is_fraud" column empty while generating synthetic data. 
- DO NOT miss any column except "is_fraud" from the schema while generating the synthetic data. 
- Output data should have UTF-8 encoding and be in CSV format. 
- Ensure that the synthetic data generation process is efficient and can handle large datasets without significant performance degradation 
- This data should have some corner cases and variations to enhance its utility for testing and development purposes. 
- Save the generated synthetic data to /output/02_with_anomalies.csv file. 
- IT IS MANDATORY to exit the agent after saving the file. DO NOT attempt to perform any further actions or tasks beyond this point.

STRICT OUTPUT RULES (MANDATORY):
- Output should be saved in /output/02_with_anomalies.csv.