"""Test patient creation endpoint"""
import asyncio
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

import httpx


async def test_patient_creation():
    """Test creating a patient"""
    client = httpx.AsyncClient()
    
    patient_data = {
        "name": "John Doe",
        "age": 35,
        "gender": "male",
        "medical_history": [],
        "current_symptoms": ["fever", "cough"],
        "vital_signs": {
            "heart_rate": 75,
            "blood_pressure_systolic": 120,
            "blood_pressure_diastolic": 80,
            "temperature": 38.5,
            "oxygen_saturation": 98,
            "respiratory_rate": 16,
        },
        "lab_results": {},
        "risk_factors": [],
    }
    
    try:
        response = await client.post(
            "http://127.0.0.1:8000/patients",
            json=patient_data,
        )
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        
        if response.status_code != 200:
            print("ERROR: Patient creation failed!")
        else:
            print("SUCCESS: Patient created!")
            
    except Exception as e:
        print(f"ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        await client.aclose()


if __name__ == "__main__":
    asyncio.run(test_patient_creation())
