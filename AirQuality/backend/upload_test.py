import requests

url = "http://127.0.0.1:8000/upload"
files = {"image": open("test_plant.jpg", "rb")}
data = {"plant_id": "plant_1"}

response = requests.post(url, files=files, data=data)
print(response.json())
