# Lab 3 Reflection (draft: reword in your own words)

**1. Why did you select this particular application?**
I run a small D2C clothing brand, so questions about sales, returns and repeat customers are real problems for me. I wanted an API that a brand owner could actually use, not a classroom example.

**2. How does your API address a data science problem?**
It turns raw order data into answers. It summarises sales, finds which sizes get returned most, checks data quality (missing values and outliers) and groups customers into segments using recency, frequency and spend. These are common steps in exploratory data analysis and customer analytics.

**3. What custom actions did you implement?**
Four: `/return-rate` (return percentage by size, product, city or payment mode), `/missing-values` (missing value report), `/detect-outliers` (IQR method on a numeric column) and `/segment-customers` (RFM segmentation with adjustable thresholds).

**4. What is the significance of the OpenAPI specification?**
It is a standard, machine-readable description of the API: the endpoints, inputs, outputs and error responses. FastAPI generates it automatically, and it powers Swagger UI and ReDoc, so anyone can read and test the API without reading my code. Other tools can also use it to generate client code.

**5. What challenges did you encounter, and how did you resolve them?**
Fill this in with your own experience when you run it. Possible points from the build: with the first dataset the segmentation put most customers in the Loyal group because there were too few customers, so I increased the number of customers to get more realistic segments. For the outlier action, the standard multiplier of 1.5 flagged many normal multi-item orders, so I made the multiplier an input and tested 3 for stricter detection. I also had to handle missing values before grouping in the return rate action.

**6. What improvements would you make in the future?**
Upload a real CSV through the API, add a database instead of a CSV file, add a machine learning endpoint to predict which orders will be returned, add authentication, and add charts or a dashboard.
