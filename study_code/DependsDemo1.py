from fastapi import FastAPI, Depends, HTTPException

app = FastAPI()

# 模拟数据库
fake_db = {"token123": {"username": "alice"}}

def verify_token():
    token = "token123"  # 简化处理
    if token not in fake_db:
        raise HTTPException(status_code=401, detail="Invalid token")
    return token

def get_db():
    return fake_db

def get_current_user(
    token: str = Depends(verify_token),
    db: dict = Depends(get_db)
):
    return db[token]

@app.get("/me")
def read_me(user=Depends(get_current_user)):
    return user

# 依赖注入测试

from fastapi.testclient import TestClient
client = TestClient(app.app)

def test_read_me_with_di():
    # 只要覆盖依赖函数，不需要 monkeypatch
    def fake_get_current_user():
        return {"username": "testuser"}

    app.app.dependency_overrides[app.get_current_user] = fake_get_current_user

    response = client.get("/me")
    assert response.status_code == 200
    assert response.json() == {"username": "testuser"}