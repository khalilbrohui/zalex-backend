import requests

endpoint = "http://localhost:8000/api/products/1/update" 

data = {
    "title" : "Hellow World once again",
    "price": 129.55,
}

get_response = requests.put(endpoint, json=data)

print(get_response.json())