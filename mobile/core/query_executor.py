import pandas as pd
import re
from typing import Any, List, Dict
from core.config_loader import load_config

config = load_config()

def generate_failure_description_code(question: str, columns: List[str], sample_rows: List[Dict]) -> str:
    """
    Generate pandas code based on natural language question using few-shot examples.
    """
    
    few_shot_examples = """
Q: Where did Android Device Type C fail in high-priority test cases?
A:
result = df[
    (df["Device Type"].str.contains("Android Device Type C", case=False, na=False)) &
    (df["Status"].str.strip().str.lower() == "fail") &
    (df["Priority"].str.strip().str.lower() == "high")
].apply(
    lambda x: f"{x['Device Type']} failed in category: {x['Category']}, subcategory: {x['Subcategory']}. Expected: {x['Expected Result']}",
    axis=1
).tolist()

Q: Show me all Smart TV devices that failed in UI/UX
A:
result = df[
    (df["Device Type"].str.contains("Smart TV", case=False, na=False)) &
    (df["Category"].str.contains("UI/UX", case=False, na=False)) &
    (df["Status"].str.strip().str.lower() == "fail")
]

Q: Which test required the highest time?
A:
result = df.loc[df["Execution Time (min)"].idxmax()]

Q: Which device type has the highest number of failures?
A:
result = df[df["Status"].str.strip().str.lower() == "fail"]["Device Type"].value_counts().head(1)

Q: Which category failed testing and has high priority?
A:
result = df[
    (df["Status"].str.strip().str.lower() == "fail") &
    (df["Priority"].str.strip().str.lower() == "high")
]["Category"].value_counts()

Q: Show devices where test result passed and priority was low
A:
result = df[
    (df["Status"].str.strip().str.lower() == "pass") &
    (df["Priority"].str.strip().str.lower() == "low")
][["Device Type", "Status", "Priority"]]

Q: List all failed test cases with high priority
A:
result = df[
    (df["Status"].str.strip().str.lower() == "fail") &
    (df["Priority"].str.strip().str.lower() == "high")
]
"""
    
    semantic_mappings = {
        "failed tests": 'df["Status"].str.strip().str.lower() == "fail"',
        "high importance": 'df["Priority"].str.strip().str.lower() == "high"',
        "high priority": 'df["Priority"].str.strip().str.lower() == "high"',
        "passed tests": 'df["Status"].str.strip().str.lower() == "pass"',
        "low priority": 'df["Priority"].str.strip().str.lower() == "low"',
        "medium priority": 'df["Priority"].str.strip().str.lower() == "medium"',
        "longest test": 'df["Execution Time (min)"].idxmax()',
        "highest time": 'df["Execution Time (min)"].idxmax()',
        "most failures": 'df[df["Status"].str.strip().str.lower() == "fail"]["Device Type"].value_counts()',
    }
    
    question_lower = question.lower()
    
    if "highest time" in question_lower or "longest test" in question_lower:
        return 'result = df.loc[df["Execution Time (min)"].idxmax()]'
    
    if "highest number of failures" in question_lower or "most failures" in question_lower:
        return 'result = df[df["Status"].str.strip().str.lower() == "fail"]["Device Type"].value_counts().head(1)'
    
    if "category" in question_lower and "failed" in question_lower and "high priority" in question_lower:
        return '''result = df[
    (df["Status"].str.strip().str.lower() == "fail") &
    (df["Priority"].str.strip().str.lower() == "high")
]["Category"].value_counts()'''
    
    conditions = []
    
    if "fail" in question_lower or "failed" in question_lower:
        conditions.append('(df["Status"].str.strip().str.lower() == "fail")')
    elif "pass" in question_lower or "passed" in question_lower:
        conditions.append('(df["Status"].str.strip().str.lower() == "pass")')
    elif "pending" in question_lower:
        conditions.append('(df["Status"].str.strip().str.lower() == "pending")')
    elif "blocked" in question_lower:
        conditions.append('(df["Status"].str.strip().str.lower() == "blocked")')
    
    if "high priority" in question_lower or "high importance" in question_lower:
        conditions.append('(df["Priority"].str.strip().str.lower() == "high")')
    elif "low priority" in question_lower:
        conditions.append('(df["Priority"].str.strip().str.lower() == "low")')
    elif "medium priority" in question_lower:
        conditions.append('(df["Priority"].str.strip().str.lower() == "medium")')
    
    device_types = ["android", "tablet", "smart tv", "wearable"]
    for device_type in device_types:
        if device_type in question_lower:
            conditions.append(f'(df["Device Type"].str.contains("{device_type}", case=False, na=False))')
    
    categories = ["ui/ux", "security", "connectivity", "hardware", "software", "audio", "camera", "performance"]
    for category in categories:
        if category in question_lower:
            conditions.append(f'(df["Category"].str.contains("{category}", case=False, na=False))')
    
    if conditions:
        filter_condition = " & ".join(conditions)
        if "count" in question_lower or "number" in question_lower:
            return f'result = df[{filter_condition}].shape[0]'
        else:
            return f'result = df[{filter_condition}]'
    
    return 'result = df.head(10)'

def execute_query_code(code: str, df: pd.DataFrame) -> Any:
    """
    Safely execute the generated pandas code and return the result.
    """
    try:
        local_vars = {"df": df, "pd": pd}
        exec(code, {"__builtins__": {}}, local_vars)
        return local_vars.get("result", "No result generated")
    except Exception as e:
        return f"Error executing code: {str(e)}"
