# RAG-KnowledgeBase（项目2：企业知识库）

## 一、先申请 APIKEY（必须你自己做）

1. 打开 https://bailian.console.aliyun.com/
2. 用支付宝/钉钉登录（新用户送 100 万 tokens 免费额度）
3. 右上角点 **API-KEY** → 创建，复制那串 `sk-xxx`

## 二、填 APIKEY

1. 把 `.env.example` 复制一份改名为 `.env`
2. 把 `sk-xxx` 填进去：
   ```
   DASHSCOPE_API_KEY=sk-你的真实key
   ```

## 三、装依赖（PowerShell 跑一次）

```powershell
cd C:\Users\1\IdeaProjects\RAG-KnowledgeBase
pip install -r requirements.txt
```

## 四、跑 10/28 练习：第一次对话

```powershell
python chat.py
```
看到大模型回答 = 成功。

## 五、跑 10/29 练习：FastAPI 服务

```powershell
python main.py
```
浏览器打开 http://localhost:8000/docs ，在 Swagger 页面试：
- POST `/chat` → 传 `{"message":"你好"}` → 一次性返回回答
- POST `/chat/stream` → 流式逐字返回
