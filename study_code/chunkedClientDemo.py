import requests

resp = requests.get("http://127.0.0.1:5000/chunked", stream=True)

for chunk in resp.iter_content(chunk_size=None):
    if chunk:
        print("收到一块数据:", chunk.decode())