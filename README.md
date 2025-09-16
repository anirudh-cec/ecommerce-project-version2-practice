# E-commerce Product Assistant v2

🛒 **Advanced E-commerce Intelligence Platform** with Flipkart scraping, AI-powered embeddings, and vector database integration.

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.49.1-red)](https://streamlit.io)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.116.1-green)](https://fastapi.tiangolo.com)
[![LangChain](https://img.shields.io/badge/LangChain-0.3.27-yellow)](https://langchain.com)
[![AstraDB](https://img.shields.io/badge/Vector%20DB-AstraDB-purple)](https://astra.datastax.com)

## 🚀 Features

### 🔧 **Core Capabilities**
- **Web Scraping**: Browserless API integration for Flipkart product data extraction
- **AI-Powered Search**: Vector embeddings with Google Generative AI
- **Multi-LLM Support**: Groq and Google Gemini integration
- **Vector Database**: AstraDB for semantic product search
- **Production Logging**: Structured JSON logging with custom exception handling
- **Interactive UI**: Streamlit-based scraping interface + Chat widget

### 📊 **Data Extraction**
- ✅ Product IDs, titles, ratings, and prices
- ✅ Customer reviews and review counts  
- ✅ Deduplication and data cleaning
- ✅ CSV export with proper formatting
- ✅ Real-time scraping progress tracking

### 🤖 **AI Integration**
- **Embeddings**: `text-embedding-004` for semantic representation
- **LLMs**: `deepseek-r1-distill-llama-70b` and `gemini-2.0-flash`
- **Vector Search**: Similarity-based product retrieval
- **Query Processing**: Natural language product questions

## 🏗️ **Architecture**

```
ecommerce-project-version2-practice/
├── prod_assistant/           # 🎯 Core Package
│   ├── etl/                 # Extract, Transform, Load
│   │   ├── data_scrapper.py # Flipkart scraper (Browserless API)
│   │   └── data_ingestion.py# Vector DB ingestion pipeline
│   ├── utils/               # Utilities
│   │   ├── model_loader.py  # AI model management
│   │   └── config_loader.py # YAML configuration
│   ├── logger/              # Structured logging
│   ├── exception/           # Custom exception handling
│   ├── config/              # Configuration management
│   ├── prompt_library/      # LLM prompt templates
│   └── retriever/           # Vector search & retrieval
├── scrapper_ui.py           # 🖥️ Streamlit scraping interface
├── templates/               # 💬 Chat UI (ShopBuddy)
├── data/                    # 📊 CSV outputs
└── config/                  # ⚙️ YAML configurations
```

## 🛠️ **Installation**

### **1. Clone Repository**
```bash
git clone https://github.com/anirudh-cec/ecommerce-project-version2-practice.git
cd ecommerce-project-version2-practice
```

### **2. Environment Setup**
```bash
# Create virtual environment
python -m venv ecommerce
source ecommerce/bin/activate  # On Windows: ecommerce\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### **3. Configuration**
Create `.env` file with required API keys:
```env
# Browserless API
BROWSERLESS_API_KEY=your_browserless_api_key

# AI/LLM APIs
GOOGLE_API_KEY=your_google_api_key
GROQ_API_KEY=your_groq_api_key

# AstraDB Configuration
ASTRA_DB_API_ENDPOINT=your_astra_endpoint
ASTRA_DB_APPLICATION_TOKEN=your_astra_token
ASTRA_DB_KEYSPACE=your_keyspace
```

## 🚀 **Usage**

### **Web Scraping Interface**
```bash
streamlit run scrapper_ui.py
```
- 🔍 **Multi-product search** with customizable parameters
- 📈 **Real-time progress** tracking
- 📥 **CSV download** functionality
- 🔄 **Automatic deduplication**

### **Programmatic Usage**
```python
from prod_assistant.etl.data_scrapper import FlipkartScraper

# Initialize scraper
scraper = FlipkartScraper()

# Scrape products
products = scraper.scrape_flipkart_products(
    search_query="iphone", 
    max_products=5, 
    review_count=3
)

# Save to CSV
scraper.save_to_csv(products, "product_reviews.csv")
```

### **Vector Database Ingestion**
```python
from prod_assistant.etl.data_ingestion import DataIngestion

# Initialize and run pipeline
ingestion = DataIngestion()
ingestion.run_pipeline()
```

## 📊 **Sample Output**

```csv
product_id,product_title,rating,total_reviews,price,top_reviews
itmc9604f122ae7f,"Apple iPhone 13 (Starlight, 128 GB)",4.6,293735,44999,"Happy to have this phone | Great camera quality"
```

## 🔧 **Configuration**

### **Model Configuration** (`config/config.yaml`)
```yaml
astra_db:
  collection_name: "ecommercedata"

embedding_model:
  provider: "google"
  model_name: "models/text-embedding-004"

llm:
  groq:
    model_name: "deepseek-r1-distill-llama-70b"
    temperature: 0
  google:
    model_name: "gemini-2.0-flash"
    temperature: 0
```

## 🧪 **Testing**

### **Test Scraper**
```python
from prod_assistant.etl.data_scrapper import FlipkartScraper

scraper = FlipkartScraper()
products = scraper.scrape_flipkart_products("laptop", max_products=1)
print(f"Scraped {len(products)} products successfully!")
```

### **Test Package Import**
```python
import prod_assistant
from prod_assistant import FlipkartScraper, CustomLogger
print(f"Package version: {prod_assistant.__version__}")
```

## 🛡️ **Production Features**

- **🔍 Robust Error Handling**: Custom exceptions with detailed logging
- **📝 Structured Logging**: JSON-formatted logs with timestamps
- **🔄 Rate Limiting**: Respectful scraping with delays
- **🎯 CSS Selector Fallbacks**: Multiple selectors for reliability
- **🐛 Debug Mode**: HTML content saving for troubleshooting
- **⚙️ Flexible Configuration**: YAML-based settings management

## 🚀 **Deployment**

### **Streamlit Cloud**
```bash
# Deploy directly from GitHub
# Configure secrets in Streamlit Cloud dashboard
```

### **Docker** (Coming Soon)
```dockerfile
FROM python:3.10-slim
COPY . /app
WORKDIR /app
RUN pip install -r requirements.txt
CMD ["streamlit", "run", "scrapper_ui.py"]
```

## 🤝 **Contributing**

1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

## 📝 **License**

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙋‍♂️ **Author**

**Anirudh** - [@anirudh-cec](https://github.com/anirudh-cec)

---

⭐ **Star this repository** if you found it helpful!

📧 **Questions?** Open an issue or reach out!