from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import pandas as pd
from typing import Any, Dict, List
from core.query_executor import generate_failure_description_code, execute_query_code
from core.semantic_search import enhance_question_with_semantic_search

app = FastAPI(title="Mobile Test Data Q&A API", version="1.0.0")

df = pd.read_csv("mobile_test_data.csv")

df["Device Type"] = df["Device Type"].astype(str).str.lower()
df["Status"] = df["Status"].astype(str).str.strip().str.lower()
df["Priority"] = df["Priority"].astype(str).str.strip().str.lower()
df["Tester"] = df["Tester"].astype(str).str.strip().str.lower()
df["Category"] = df["Category"].astype(str).str.strip()
df["Subcategory"] = df["Subcategory"].astype(str).str.strip()

class QuestionRequest(BaseModel):
    question: str

class QuestionResponse(BaseModel):
    question: str
    generated_code: str
    result: Any
    semantic_context: List[str]
    success: bool
    error: str = ""

@app.post("/ask", response_model=QuestionResponse)
async def ask_question(request: QuestionRequest):
    """
    Process natural language questions about mobile test data.
    
    Example questions:
    - "Which category failed testing and has high priority?"
    - "Which test required the highest time?"
    - "Which device type has the highest number of failures?"
    """
    try:
        question = request.question
        
        semantic_context = enhance_question_with_semantic_search(question)
        
        columns = df.columns.tolist()
        sample_rows = df.sample(n=min(3, len(df))).to_dict(orient="records")
        
        generated_code = generate_failure_description_code(question, columns, sample_rows)
        
        result = execute_query_code(generated_code, df)
        
        if isinstance(result, pd.DataFrame):
            result = result.to_dict(orient="records")
        elif isinstance(result, pd.Series):
            result = result.to_dict()
        
        return QuestionResponse(
            question=question,
            generated_code=generated_code,
            result=result,
            semantic_context=semantic_context,
            success=True
        )
    
    except Exception as e:
        return QuestionResponse(
            question=request.question,
            generated_code="",
            result=None,
            semantic_context=[],
            success=False,
            error=str(e)
        )

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "data_rows": len(df)}

@app.get("/data/summary")
async def data_summary():
    """Get summary statistics of the mobile test data."""
    summary = {
        "total_tests": int(len(df)),
        "status_distribution": {k: int(v) for k, v in df["Status"].value_counts().to_dict().items()},
        "priority_distribution": {k: int(v) for k, v in df["Priority"].value_counts().to_dict().items()},
        "category_distribution": {k: int(v) for k, v in df["Category"].value_counts().to_dict().items()},
        "device_type_distribution": {k: int(v) for k, v in df["Device Type"].value_counts().to_dict().items()},
        "avg_execution_time": float(df["Execution Time (min)"].mean()),
        "max_execution_time": float(df["Execution Time (min)"].max()),
        "min_execution_time": float(df["Execution Time (min)"].min())
    }
    return summary

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
