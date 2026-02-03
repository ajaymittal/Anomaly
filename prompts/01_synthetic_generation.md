## Implementation Guidance

- Read & analyzed CreditCard Schema.csv file and generate data based on its structure. Below is the schema information for reference:
    -- Column Name, Data Type
- Read & analyzed CreditCard.csv file to understand the data, distributions, and relationships between columns.
- IT IS MANDATORY to Generate a synthetic dataset with 5,000 rows that adheres to the following criteria: 
    - This data should mimic the statistical properties and patterns of the original data while ensuring no real data points are replicated.
    - All the columns should have meaningful values that align with the data types and distributions found in the original data.
    - IT IS CRUCIAL & MANDATORY to have few valid and fraud transactions of the same "cc_num" in the synthetic data to reflect real-world scenarios.
    - DO NOT miss any column from the schema while generating the synthetic data.
    - Output data should have UTF-8 encoding and be in CSV format.
    - Ensure that the synthetic data generation process is efficient and can handle large datasets without significant performance degradation
    - This data should have some corner cases and variations to enhance its utility for testing and development purposes.
    - Save the generated synthetic data to /output/01_synthetic.csv file.
    - IT IS MANDATORY to exit the agent after saving the file. DO NOT attempt to perform any further actions or tasks beyond this point.

STRICT OUTPUT RULES (MANDATORY):
- Output should be saved in /output/01_synthetic.csv.