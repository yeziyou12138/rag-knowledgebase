import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from routers import search
from routers import knowledge
from routers import documents
from database import init_tables
from routers import qa


# 1. 创建 FastAPI 应用实例
app = FastAPI(title="RAG 企业知识库")


# 2. 全局异常处理：数据库挂了、LLM 超时了，统一返回友好错误，不直接崩
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": f"服务器内部错误: {str(exc)}"},
    )


# 3. 启动前确保表存在
init_tables()

# 4. 挂载知识库路由、文档路由（prefix 已在各自 router 里定义）
app.include_router(qa.router)
app.include_router(knowledge.router)
app.include_router(documents.router)
app.include_router(search.router)


if __name__ == "__main__":
    # 5. 启动服务，监听 8000 端口
    uvicorn.run(app, host="0.0.0.0", port=8000)
