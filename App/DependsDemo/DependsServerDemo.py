from fastapi import FastAPI, Depends

app = FastAPI()

# === 第1层依赖：获取配置 ===
def get_config():
    return {"app_name": "MyApp", "debug": True}

# === 第2层依赖：基于配置生成 token（嵌套依赖） ===
def get_token(config: dict = Depends(get_config)):
    # 假装从配置里生成一个 token
    return f"TOKEN_FOR_{config['app_name']}"

# === 第3层依赖：获取当前用户（再嵌套 token） ===
def get_current_user(token: str = Depends(get_token)):
    # 这里假装 token 就是用户名
    return {"username": token.lower()}

# === 路由使用最终依赖 ===
@app.get("/me")
def read_me(user: dict = Depends(get_current_user)):
    return {"user": user}

# 启动服务
# uvicorn DependsServerDemo:app --reload