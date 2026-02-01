from flask import Flask, Response
import time

app = Flask(__name__)

def generate():
    chunks = ["Hello", " ", "World", "!", " Done."]
    for c in chunks:
        yield c  # 每次返回一块数据
        time.sleep(1)  # 模拟延迟

@app.route("/chunked")
def chunked():
    return Response(generate(), content_type="text/plain")

if __name__ == "__main__":
    app.run(port=5000, debug=True)