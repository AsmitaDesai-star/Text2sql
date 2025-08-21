import pytest
import pandas as pd
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.query_executor import generate_failure_description_code, execute_query_code

class TestSuccessRateQueries:
    
    def setup_method(self):
        """Set up test data for success rate calculations."""
        self.test_data = pd.DataFrame({
            'Category': ['UI/UX', 'UI/UX', 'UI/UX', 'UI/UX', 'UI/UX', 'UI/UX', 'UI/UX', 'UI/UX',
                        'Security', 'Security', 'Security', 'Security', 'Security',
                        'Performance', 'Performance', 'Performance', 'Performance'],
            'Device Type': ['Android Phone A', 'Android Phone A', 'Android Phone B', 'Android Phone B',
                           'Tablet X', 'Tablet X', 'Tablet X', 'Tablet X',
                           'Android Phone A', 'Android Phone B', 'Tablet X', 'Smart TV Y', 'Smart TV Y',
                           'Android Phone A', 'Android Phone B', 'Tablet X', 'Smart TV Y'],
            'Status': ['Pass', 'Pass', 'Pass', 'Fail', 'Pass', 'Pass', 'Pass', 'Fail',
                      'Pass', 'Pass', 'Fail', 'Pass', 'Fail',
                      'Pass', 'Pass', 'Pass', 'Pass'],
            'Priority': ['High', 'Medium', 'Low', 'High', 'Medium', 'Low', 'High', 'Medium',
                        'High', 'Medium', 'Low', 'High', 'Medium',
                        'High', 'Medium', 'Low', 'High'],
            'Execution Time (min)': [10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90]
        })
        
        self.test_data["Status"] = self.test_data["Status"].astype(str).str.strip().str.lower()
        self.test_data["Priority"] = self.test_data["Priority"].astype(str).str.strip().str.lower()
        self.test_data["Category"] = self.test_data["Category"].astype(str).str.strip()
        self.test_data["Device Type"] = self.test_data["Device Type"].astype(str).str.strip()
    
    def test_category_highest_success_rate(self):
        """Test which category has highest success rate query."""
        question = "Which category has highest success rate in terms of test cases?"
        code = generate_failure_description_code(question, self.test_data.columns.tolist(), [])
        result = execute_query_code(code, self.test_data)
        
        assert isinstance(result, pd.DataFrame)
        assert "Success_Rate" in result.columns
        assert "Total_Tests" in result.columns
        assert "Pass_Tests" in result.columns
        
        ui_ux_success_rate = result.loc["UI/UX", "Success_Rate"]
        expected_ui_ux_rate = (6 / 8) * 100  # 6 pass out of 8 total = 75%
        assert abs(ui_ux_success_rate - expected_ui_ux_rate) < 0.01
    
    def test_pass_rate_for_each_category(self):
        """Test pass rate for each category query."""
        question = "What is the pass rate for each category?"
        code = generate_failure_description_code(question, self.test_data.columns.tolist(), [])
        result = execute_query_code(code, self.test_data)
        
        assert isinstance(result, pd.DataFrame)
        assert "Pass_Rate_Percent" in result.columns
        assert "Total_Tests" in result.columns
        assert "Pass_Tests" in result.columns
        
        ui_ux_pass_rate = result.loc["UI/UX", "Pass_Rate_Percent"]
        expected_ui_ux_rate = (6 / 8) * 100  # 6 pass out of 8 total = 75%
        assert abs(ui_ux_pass_rate - expected_ui_ux_rate) < 0.01
        
        performance_pass_rate = result.loc["Performance", "Pass_Rate_Percent"]
        expected_performance_rate = (4 / 4) * 100  # 4 pass out of 4 total = 100%
        assert abs(performance_pass_rate - expected_performance_rate) < 0.01
    
    def test_device_type_highest_pass_percentage(self):
        """Test which device type has highest pass percentage query."""
        question = "Which device type has the highest pass percentage?"
        code = generate_failure_description_code(question, self.test_data.columns.tolist(), [])
        result = execute_query_code(code, self.test_data)
        
        assert isinstance(result, pd.DataFrame)
        assert "Pass_Percentage" in result.columns
        assert "Total_Tests" in result.columns
        assert "Pass_Tests" in result.columns
        
        tablet_x_pass_rate = result.loc["Tablet X", "Pass_Percentage"]
        expected_tablet_x_rate = (4 / 6) * 100  # 4 pass out of 6 total = 66.67%
        assert abs(tablet_x_pass_rate - expected_tablet_x_rate) < 0.01
    
    def test_success_rate_calculation_accuracy(self):
        """Test that success rate calculations are mathematically correct."""
        question = "What is the pass rate for each category?"
        code = generate_failure_description_code(question, self.test_data.columns.tolist(), [])
        result = execute_query_code(code, self.test_data)
        
        for category in result.index:
            category_data = self.test_data[self.test_data["Category"] == category]
            total_tests = len(category_data)
            pass_tests = len(category_data[category_data["Status"] == "pass"])
            expected_rate = (pass_tests / total_tests) * 100
            
            actual_rate = result.loc[category, "Pass_Rate_Percent"]
            actual_total = result.loc[category, "Total_Tests"]
            actual_pass = result.loc[category, "Pass_Tests"]
            
            assert actual_total == total_tests
            assert actual_pass == pass_tests
            assert abs(actual_rate - expected_rate) < 0.01
    
    def test_success_rate_semantic_variations(self):
        """Test that different phrasings of success rate queries work."""
        variations = [
            "Which category has highest success rate in terms of test cases?",
            "What is the pass rate for each category?",
            "Which device type has the highest pass percentage?"
        ]
        
        for question in variations:
            code = generate_failure_description_code(question, self.test_data.columns.tolist(), [])
            result = execute_query_code(code, self.test_data)
            
            assert isinstance(result, pd.DataFrame)
            assert len(result) > 0
            
            rate_columns = [col for col in result.columns if any(term in col.lower() for term in ["rate", "percentage"])]
            assert len(rate_columns) > 0
    
    def test_device_type_success_rate_variations(self):
        """Test that device type success rate queries work with different phrasings."""
        variations = [
            "device type with highest pass percentage",
            "which device type has best success rate",
            "pass rate for each device type"
        ]
        
        for question in variations:
            code = generate_failure_description_code(question, self.test_data.columns.tolist(), [])
            result = execute_query_code(code, self.test_data)
            
            assert isinstance(result, pd.DataFrame)
            assert len(result) > 0
            
            rate_columns = [col for col in result.columns if any(term in col.lower() for term in ["rate", "percentage"])]
            assert len(rate_columns) > 0
    
    def test_edge_case_zero_pass_tests(self):
        """Test handling of categories with zero pass tests."""
        edge_case_data = pd.DataFrame({
            'Category': ['Test_Category', 'Test_Category', 'Test_Category'],
            'Device Type': ['Device_A', 'Device_B', 'Device_C'],
            'Status': ['fail', 'fail', 'fail'],
            'Priority': ['high', 'medium', 'low'],
            'Execution Time (min)': [10, 20, 30]
        })
        
        question = "What is the pass rate for each category?"
        code = generate_failure_description_code(question, edge_case_data.columns.tolist(), [])
        result = execute_query_code(code, edge_case_data)
        
        assert isinstance(result, pd.DataFrame)
        assert result.loc["Test_Category", "Pass_Tests"] == 0
        assert result.loc["Test_Category", "Total_Tests"] == 3
        assert result.loc["Test_Category", "Pass_Rate_Percent"] == 0.0
    
    def test_generated_code_syntax(self):
        """Test that generated pandas code is syntactically correct."""
        questions = [
            "Which category has highest success rate in terms of test cases?",
            "What is the pass rate for each category?",
            "Which device type has the highest pass percentage?"
        ]
        
        for question in questions:
            code = generate_failure_description_code(question, self.test_data.columns.tolist(), [])
            
            assert "groupby" in code.lower()
            assert "agg" in code.lower()
            assert "pass" in code.lower()
            assert "result =" in code
            
            try:
                compile(code, '<string>', 'exec')
            except SyntaxError:
                pytest.fail(f"Generated code has syntax error for question: {question}")

if __name__ == "__main__":
    pytest.main([__file__])
