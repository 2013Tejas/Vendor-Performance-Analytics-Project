📌 Project Overview
This project focuses on building a high-performance data engineering and analytics pipeline to evaluate vendor performance. Dealing with a 2GB dataset, the primary challenge was optimizing the ingestion layer to move data efficiently from raw formats into a structured MySQL environment.



🛠️ Tech Stack

Language: Python (Asyncio) 


Data Processing: Pandas, NumPy 


Database: MySQL 

Architecture: Asynchronous I/O, Connection Pooling

🚀 Key Features (Phase 1: Ingestion)
Asynchronous Ingestion: Developed a non-blocking ingestion script using asyncio and aiomysql to fast-load 2GB of data, significantly outperforming traditional synchronous loops.

Efficient Memory Management: Implemented data chunking strategies to process large files without exhausting system RAM.


Schema Optimization: Designed normalized SQL tables to handle high-volume transaction logs and vendor metadata.

🏗️ Architecture
📈 Roadmap
[x] Phase 1: Data Ingestion (Asynchronous MySQL Loading)

[ ] Phase 2: Exploratory Data Analysis (EDA) & Cleaning 

[ ] Phase 3: KPI Development (Lead times, Defect rates, On-time delivery)

[ ] Phase 4: Visualization (Power BI / Tableau Integration) 

📂 Repository Structure
Plaintext

├── data/               # Raw and processed datasets (Git-ignored for large files)
├── src/
│   ├── ingestion/      # Asynchronous loading scripts
│   └── cleaning/       # Pandas validation scripts
├── sql/                # Database schema and queries
└── README.md
