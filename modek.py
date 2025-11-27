import requests
def response():
    api_url = "http://192.168.137.1:5000/mri"
    response = requests.post(api_url)
response()
