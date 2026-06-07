import requests

endpoint = "http://localhost:8000/api/"

get_response = requests.post(
    endpoint, params={"abc": 123}, data={"title": "Hello World!"}
)
print(get_response.json())
