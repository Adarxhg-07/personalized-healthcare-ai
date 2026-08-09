import asyncio
from httpx import AsyncClient
from src.api.main import app

async def test():
    async with AsyncClient(app=app, base_url="http://test") as client:
        # Create patient
        patient_data = {
            "name": "Test Patient",
            "age": 45,
            "gender": "male",
        }
        res1 = await client.post("/patients", json=patient_data)
        print("Patient res:", res1.status_code, res1.text)
        if res1.status_code == 200:
            patient_id = res1.json()["id"]
            res2 = await client.post(f"/patients/{patient_id}/recommendations")
            print("Rec res:", res2.status_code, res2.text)

asyncio.run(test())
