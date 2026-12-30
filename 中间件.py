from fastapi import FastAPI
import uvicorn
app = FastAPI()

@app.middleware("http")
async def middleware(request, call_next):
    print("中间件start")
    response = await call_next(request)
    print("中间件end")
    return response

@app.get("/")
def read_root():
    return {"Hello": "World"}


@app.get("/list/news_list")
def get_news_list():
    return {"news_list": "this is a news list"}

@app.get("/list/user_list")
def get_user_list():
    return {"user_list": "this is a user list"}

if __name__ == "__main__":

    uvicorn.run(app, host="127.0.0.1", port=8000)
