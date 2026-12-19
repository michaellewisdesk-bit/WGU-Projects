#!/usr/bin/env python
# coding: utf-8

# In[1]:


import pytest
import json
import sys
import os
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.dirname(os.path.abspath(r"C:/Users/amadi/API_Python_1_0_0_B.py")))


# In[2]:


try: 
    from API_Python_1_0_0_B import app, create_airport_encoding, sec_to_midnight, prediction

    client = TestClient(app)
    API = True
except ImportError as e:
    print(f"Could not import API: {e}")
    API = False
    client = None


# In[3]:


class TestEndpoints:
    def test_endpoint_format(self):
        if not API:
            pytest.skip("API not imported")

        request = client.get("/")
        
        assert request.status_code == 200
        
        data = request.json()

        assert data["status"] == "operational"
        assert "Delay Prediction is fuctional" in data["message"]

        print("Test successful: Root returns appropriate status and message")

    def test_correct_format(self):
        if not API:
            pytest.skip("API not imported")
        params = {
            "dep_airport": "LAX",
            "arr_airport": "DFW",
            "dep_time": "15:30",
            "arr_time": "18:45"
        }

        request = client.get("/predict/delay", params = params)
        
        if request.status_code == 400:
            with open("error_log.txt", "w", encoding="utf-8") as file:
                file.write(f"❌ SERVER CRASHED! Error Detail:\n{request.text}")
        assert request.status_code == 200
        
        data = request.json()

        assert data["dep_airport"] == "LAX"
        assert data["arr_airport"] == "DFW"
        assert data["dep_time"] == "15:30"
        assert data["arr_time"] == "18:45"
        assert isinstance(data["avg_delay"], (int, float))

        print("Test successful: Prediction returns appropriate parameters")

    def test_invalid_time_format(self):
        if not API:
            pytest.skip("API not imported")
        #invalid time parameter for testing
        params = {
            "dep_airport": "LAX",
            "arr_airport": "DFW",
            "dep_time": "25:30",
            "arr_time": "18:45"
        }
        
        request = client.get("/predict/delay", params = params)

        if request.status_code == 500:
            with open("error_log.txt", "w", encoding="utf-8") as file:
                file.write(f"❌ SERVER CRASHED! Error Detail:\n{request.text}")

        assert request.status_code == 400

        data = request.json()

        assert "detail" in data
        assert "Invalid time format." in data["detail"]

        print("Test successful: appropriate error returned")


# In[1]:


def run_tests():
    print("Running API Tests...")

    if not API:
        print("API not available. please check for filename API_Python_1_0_0_B.py and appropriate content.")
        return False

    result = pytest.main([__file__, "-v", "-vv", "--tb=short"])
    
    if result == 0:
        print("All tests passed.")
    else:
        print("One or more tests failed. Review output for details.")


# In[ ]:


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)


# In[ ]:




