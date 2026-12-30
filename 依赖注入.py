from fastapi import FastAPI, Query,Depends
import uvicorn
app = FastAPI()

#假设分页参数两个接口都通用
#创建通用的依赖项
def page_params(
        skip: int = Query(0, title="Skip parameter"),
        limit: int = Query(10, title="Limit parameter")
):
    return {"skip": skip, "limit": limit}


@app.get("/list/news_list")
def get_news_list(comment = Depends(page_params)):
    return comment

@app.get("/list/user_list")
def get_user_list(comment = Depends(page_params)):
    return comment



if __name__ == "__main__":

    uvicorn.run(app, host="127.0.0.1", port=8000)