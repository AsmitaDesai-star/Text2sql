# Mobile Test Data Q&A Application

A comprehensive local application for natural language querying of mobile device test data with semantic search capabilities, FastAPI backend, and interactive dashboards.

## Features

- 🔍 **Natural Language Q&A**: Ask questions about test data in plain English
- 🧠 **Semantic Search**: Intelligent matching of synonyms and concepts
- 🚀 **FastAPI Backend**: RESTful API with `/ask` endpoint
- 📊 **Interactive Dashboard**: Rich visualizations including Sunburst, Sankey, and Pie/Bar charts
- 🎯 **Vector Database**: Qdrant-powered semantic search with embeddings
- ✅ **Test Suite**: Comprehensive testing for reliability

## Quick Start

### Prerequisites

- Python 3.8+
- Qdrant vector database
- OpenAI API key (optional, for advanced features)

### Installation

1. **Clone and navigate to the mobile directory**:
```bash
cd mobile
```

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Set up environment variables** (create `.env` file):
```bash
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_ORG_ID=your_openai_org_id_here
```

4. **Start Qdrant database**:
```bash
# Option 1: Using the provided executable
./qdrant.exe

# Option 2: Using Docker
docker run -p 6333:6333 qdrant/qdrant

# Option 3: Install Qdrant locally
# Follow instructions at https://qdrant.tech/documentation/quick-start/
```

### Data Indexing

**Index the CSV data** to create embeddings:
```bash
python core/embed_mobile_data.py
```

This will:
- Create embeddings for column names and data values
- Store semantic mappings in Qdrant
- Enable intelligent query understanding

## Usage

### 1. Running the Q&A API

Start the FastAPI server:
```bash
uvicorn api:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

#### API Endpoints

- **POST `/ask`**: Submit natural language questions
- **GET `/health`**: Health check
- **GET `/data/summary`**: Get data statistics

#### Example API Usage

```bash
# Using curl
curl -X POST "http://localhost:8000/ask" \
     -H "Content-Type: application/json" \
     -d '{"question": "Which category failed testing and has high priority?"}'

# Using Python requests
import requests
response = requests.post(
    "http://localhost:8000/ask",
    json={"question": "Which test required the highest time?"}
)
print(response.json())
```

### 2. Running the Dashboard

Start the Streamlit dashboard:
```bash
streamlit run app.py
```

The dashboard will be available at `http://localhost:8501`

#### Dashboard Features

- **Q&A Interface**: Interactive question answering with semantic context
- **Interactive Visualizations**:
  - 🌅 **Sunburst Chart**: Category → Subcategory → Device Type → Status
  - 🌊 **Sankey Diagram**: Category → Status → Priority
  - 📊 **Pie Charts**: Status and Priority distributions
  - 📊 **Bar Charts**: Device type and category analysis
  - ⏱️ **Time Analysis**: Execution time distributions

## Example Queries

The application supports various types of natural language questions:

### Basic Queries
- "Which category failed testing and has high priority?"
- "Which test required the highest time?"
- "Which device type has the highest number of failures?"

### Semantic Queries
- "failed tests with high importance" → Status=Fail AND Priority=High
- "longest test execution" → Test with maximum execution time
- "most failures by device" → Device type with most failed tests

### Specific Filters
- "Show all Android devices that failed"
- "List high priority tests in UI/UX category"
- "Find tests executed by Tester_A"
- "Show pending tests with medium priority"

## Testing

Run the comprehensive test suite:

```bash
# Run all tests
pytest tests/

# Run specific test files
pytest tests/test_semantic_search.py
pytest tests/test_api.py

# Run with verbose output
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=core --cov=api
```

### Test Coverage

- **Semantic Search Tests**: Validate question understanding and code generation
- **API Tests**: Test all endpoints and response formats
- **Safety Tests**: Ensure generated code is safe to execute
- **Integration Tests**: End-to-end functionality validation

## Configuration

The application uses `config.yaml` for configuration:

```yaml
qdrant:
  host: localhost
  port: 6333

sentence_transformer:
  model: all-MiniLM-L6-v2

semantic_search:
  general_top_k: 5
  column_top_k: 5

llm:
  model: gpt-3.5-turbo
  temperature: 0.0
```

## Data Schema

The application works with mobile test data containing these fields:

- **Test ID**: Unique identifier
- **Category**: Main testing category (UI/UX, Security, Hardware, etc.)
- **Subcategory**: Specific subcategory
- **Device Type**: Device being tested (Android, Tablet, Smart TV, Wearable)
- **Status**: Test result (Pass, Fail, Pending, Blocked)
- **Priority**: Test priority (High, Medium, Low)
- **Execution Time (min)**: Time taken to execute
- **Tester**: Person who executed the test
- **Date**: Execution date
- **Build Version**: Software version tested
- **Notes**: Additional information

## Architecture

```
mobile/
├── core/
│   ├── __init__.py
│   ├── config_loader.py          # Configuration management
│   ├── query_executor.py         # Code generation and execution
│   ├── semantic_search.py        # Vector search functionality
│   └── embed_mobile_data.py      # Data indexing and embeddings
├── tests/
│   ├── test_semantic_search.py   # Semantic search tests
│   └── test_api.py              # API endpoint tests
├── api.py                       # FastAPI backend
├── app.py                       # Streamlit dashboard
├── config.yaml                  # Configuration file
├── requirements.txt             # Dependencies
├── mobile_test_data.csv         # Test data
└── README.md                    # This file
```

## Troubleshooting

### Common Issues

1. **Qdrant Connection Error**:
   - Ensure Qdrant is running on localhost:6333
   - Check firewall settings
   - Verify Qdrant installation

2. **Import Errors**:
   - Ensure all dependencies are installed: `pip install -r requirements.txt`
   - Check Python path and virtual environment

3. **Empty Results**:
   - Verify data indexing completed successfully
   - Check if embeddings were created in Qdrant
   - Try simpler queries first

4. **API Not Responding**:
   - Check if port 8000 is available
   - Verify FastAPI server started successfully
   - Check logs for error messages

### Performance Tips

- **Large Datasets**: For datasets larger than 10,000 rows, consider increasing Qdrant memory allocation
- **Query Speed**: Use more specific questions for faster results
- **Embedding Quality**: Ensure good data quality for better semantic matching

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## License

This project is licensed under the MIT License.
