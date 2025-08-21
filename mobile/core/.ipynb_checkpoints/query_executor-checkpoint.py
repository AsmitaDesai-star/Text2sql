from openai import OpenAI
import pandas as pd
from core.config_loader import load_config
#from core.match_columns import match_columns
from core.match_columns import match_columns_to_question as match_columns  # ✅ Correct

# Load OpenAI credentials
config = load_config()
client = OpenAI(api_key=config["openai"]["api_key"], organization=config["openai"]["org_id"])

# Load few-shot examples from file
def load_few_shot_examples(path="few_shot_example.txt"):
    with open(path, "r") as f:
        return f.read()

# Generate pandas query code using LLM + embeddings
def generate_failure_description_code(question: str, columns: list[str], sample_rows: list[dict]) -> str:
    few_shots = load_few_shot_examples()

    # 🔍 Use embedding-based matching to get most relevant columns
    relevant_columns = match_columns(question)

    prompt = f"""
You are a Python data analyst working with a pandas DataFrame called `df`.

Here are the relevant columns for the user's question: {relevant_columns}

Your task:
- Write Python code that filters or summarizes `df`
- Use pandas operations like `.str.contains(..., case=False, na=False)` or `.apply(...)`
- Assign final result to a variable named `result`
- If needed, return a list of strings via .tolist()
- If result is empty, set: result = ["No matching records found."]
- Do NOT return explanation, only code

Here are some examples for reference:
{few_shots}

Now answer this:
Q: {question}
A:
"""

    response = client.chat.completions.create(
        model=config["openai"]["model"],
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )

    code = response.choices[0].message.content.strip()

    # Safety check
    if not code.startswith("result"):
        code = 'result = ["❌ Invalid response from GPT."]'

    return code

# Execute the generated Python code safely
def execute_query_code(code: str, df: pd.DataFrame):
    local_vars = {"df": df.copy(), "result": None}
    try:
        exec(code, {}, local_vars)
        result = local_vars["result"]

        # Handle raw DataFrame
        if isinstance(result, pd.DataFrame):
            if result.empty:
                return ["No matching records found."]
            return result.to_dict(orient="records")

        # Handle Series with tolist
        if hasattr(result, "tolist"):
            try:
                return result.tolist()
            except Exception:
                return ["❌ Invalid .tolist() call."]

        # Handle scalar response
        if not isinstance(result, list):
            return [str(result)]

        return result

    except Exception as e:
        return [f"❌ Code execution failed: {str(e)}"]
