import pytest
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient
from api import app

client = TestClient(app)

class TestAPI:
    
    def test_health_check(self):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert data["status"] == "healthy"
        assert "data_rows" in data
    
    def test_data_summary(self):
        """Test data summary endpoint."""
        response = client.get("/data/summary")
        assert response.status_code == 200
        data = response.json()
        
        required_fields = [
            "total_tests", "status_distribution", "priority_distribution",
            "category_distribution", "device_type_distribution",
            "avg_execution_time", "max_execution_time", "min_execution_time"
        ]
        
        for field in required_fields:
            assert field in data
    
    def test_ask_endpoint_basic(self):
        """Test basic ask endpoint functionality."""
        response = client.post("/ask", json={"question": "Show all tests"})
        assert response.status_code == 200
        data = response.json()
        
        assert "question" in data
        assert "generated_code" in data
        assert "result" in data
        assert "semantic_context" in data
        assert "success" in data
    
    def test_ask_endpoint_failed_tests(self):
        """Test ask endpoint with failed tests query."""
        response = client.post("/ask", json={"question": "Which category failed testing and has high priority?"})
        assert response.status_code == 200
        data = response.json()
        
        assert data["success"] == True
        assert "fail" in data["generated_code"].lower()
        assert "high" in data["generated_code"].lower()
    
    def test_ask_endpoint_highest_time(self):
        """Test ask endpoint with highest execution time query."""
        response = client.post("/ask", json={"question": "Which test required the highest time?"})
        assert response.status_code == 200
        data = response.json()
        
        assert data["success"] == True
        assert "execution time" in data["generated_code"].lower() or "idxmax" in data["generated_code"]
    
    def test_ask_endpoint_device_failures(self):
        """Test ask endpoint with device failure query."""
        response = client.post("/ask", json={"question": "Which device type has the highest number of failures?"})
        assert response.status_code == 200
        data = response.json()
        
        assert data["success"] == True
        assert "fail" in data["generated_code"].lower()
        assert "device type" in data["generated_code"].lower()
    
    def test_ask_endpoint_semantic_queries(self):
        """Test ask endpoint with semantic queries."""
        semantic_questions = [
            "failed tests with high importance",
            "passed tests with low priority",
            "longest test execution",
            "most failures by device"
        ]
        
        for question in semantic_questions:
            response = client.post("/ask", json={"question": question})
            assert response.status_code == 200
            data = response.json()
            assert "success" in data
    
    def test_ask_endpoint_invalid_request(self):
        """Test ask endpoint with invalid request."""
        response = client.post("/ask", json={})
        assert response.status_code == 422
    
    def test_ask_endpoint_empty_question(self):
        """Test ask endpoint with empty question."""
        response = client.post("/ask", json={"question": ""})
        assert response.status_code == 200
        data = response.json()
        assert "success" in data
    
    def test_ask_endpoint_success_rate_category(self):
        """Test ask endpoint with category success rate query."""
        response = client.post("/ask", json={"question": "Which category has highest success rate in terms of test cases?"})
        assert response.status_code == 200
        data = response.json()
        
        assert data["success"] == True
        assert "success_rate" in data["generated_code"].lower() or "pass_tests" in data["generated_code"].lower()
        assert "groupby" in data["generated_code"].lower()
        assert "category" in data["generated_code"].lower()
    
    def test_ask_endpoint_pass_rate_category(self):
        """Test ask endpoint with pass rate for each category query."""
        response = client.post("/ask", json={"question": "What is the pass rate for each category?"})
        assert response.status_code == 200
        data = response.json()
        
        assert data["success"] == True
        assert "pass_rate" in data["generated_code"].lower() or "pass_tests" in data["generated_code"].lower()
        assert "groupby" in data["generated_code"].lower()
        assert "category" in data["generated_code"].lower()
    
    def test_ask_endpoint_device_pass_percentage(self):
        """Test ask endpoint with device type pass percentage query."""
        response = client.post("/ask", json={"question": "Which device type has the highest pass percentage?"})
        assert response.status_code == 200
        data = response.json()
        
        assert data["success"] == True
        assert "pass_percentage" in data["generated_code"].lower() or "pass_tests" in data["generated_code"].lower()
        assert "groupby" in data["generated_code"].lower()
        assert "device type" in data["generated_code"].lower()

if __name__ == "__main__":
    pytest.main([__file__])
