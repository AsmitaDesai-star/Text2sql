import pytest
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.semantic_search import semantic_search_mobile, enhance_question_with_semantic_search
from core.query_executor import generate_failure_description_code, execute_query_code
import pandas as pd

class TestSemanticSearch:
    
    def setup_method(self):
        """Setup test data."""
        self.test_df = pd.DataFrame({
            "Test ID": ["TC_001", "TC_002", "TC_003"],
            "Category": ["UI/UX", "Security", "Hardware"],
            "Subcategory": ["Layout", "Encryption", "Battery"],
            "Device Type": ["Android Device Type-A", "Tablet Device Type-1", "Wearable Device Type-Beta"],
            "Status": ["Fail", "Pass", "Fail"],
            "Priority": ["High", "Low", "High"],
            "Execution Time (min)": [15, 30, 45],
            "Tester": ["Tester_A", "Tester_B", "Tester_C"],
            "Expected Result": ["Should work", "Should be secure", "Should last 8 hours"],
            "Actual Result": ["Failed", "Passed", "Failed"],
            "Date": ["2024-01-01", "2024-01-02", "2024-01-03"],
            "Build Version": ["1.0.0", "1.0.1", "1.0.2"],
            "Notes": ["Issue found", "All good", "Battery drain"],
            "Test Case Description": ["Test layout", "Test encryption", "Test battery"]
        })
    
    def test_failed_tests_high_priority(self):
        """Test semantic search for failed tests with high priority."""
        question = "Which category failed testing and has high priority?"
        code = generate_failure_description_code(question, self.test_df.columns.tolist(), [])
        result = execute_query_code(code, self.test_df)
        
        assert isinstance(result, (pd.Series, dict, list))
        
    def test_highest_execution_time(self):
        """Test finding test with highest execution time."""
        question = "Which test required the highest time?"
        code = generate_failure_description_code(question, self.test_df.columns.tolist(), [])
        result = execute_query_code(code, self.test_df)
        
        assert result is not None
        
    def test_device_failures(self):
        """Test finding device type with most failures."""
        question = "Which device type has the highest number of failures?"
        code = generate_failure_description_code(question, self.test_df.columns.tolist(), [])
        result = execute_query_code(code, self.test_df)
        
        assert result is not None
    
    def test_semantic_enhancement(self):
        """Test semantic enhancement of questions."""
        question = "failed tests with high importance"
        context = enhance_question_with_semantic_search(question)
        
        assert isinstance(context, list)
    
    def test_code_generation_safety(self):
        """Test that generated code is safe to execute."""
        question = "Show all tests"
        code = generate_failure_description_code(question, self.test_df.columns.tolist(), [])
        
        assert "import" not in code
        assert "exec" not in code
        assert "eval" not in code
        assert "__" not in code
    
    def test_various_question_types(self):
        """Test different types of questions."""
        questions = [
            "Show failed tests",
            "List high priority tests",
            "Find Android devices",
            "Show UI/UX category tests",
            "Count pending tests"
        ]
        
        for question in questions:
            code = generate_failure_description_code(question, self.test_df.columns.tolist(), [])
            result = execute_query_code(code, self.test_df)
            assert result is not None

if __name__ == "__main__":
    pytest.main([__file__])
