from fastapi.testclient import TestClient
from DependsServerDemo import app, get_current_user

client = TestClient(app)

def test_read_me_normal():
    response = client.get("/me")
    assert response.status_code == 200
    assert response.json()["user"]["username"] == "token_for_myapp"

# === 测试：mock 依赖 ===
def test_read_me_override():
    # 定义假的依赖函数
    def fake_get_current_user():
        return {"username": "fake_user"}

    # 覆盖原来的依赖
    app.dependency_overrides[get_current_user] = fake_get_current_user

    response = client.get("/me")
    assert response.status_code == 200
    data = response.json()
    assert data["user"]["username"] == "fake_user"

    # 清理覆盖，避免影响其他测试
    app.dependency_overrides.clear()

# 运行测试：
# pytest DependsClientDemo.py::test_read_me -q