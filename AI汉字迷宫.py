import datetime
import  json

from openai import OpenAI

import 提示词
import fastapi
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import os
from pydantic import BaseModel
from typing import Any
import logging

#配置日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(filename)s:%(lineno)d- %(levelname)s - %(message)s"#日志格式
)


app = fastapi.FastAPI()
@app.get("/")
def read_root():
    return FileResponse("./static/index.html")
#挂载静态文件
app.mount("/static", StaticFiles(directory="static"), name="static")  # 挂载静态文件


#创建存放会话记录的文件夹
if not os.path.exists("./session"):
    os.makedirs("./session")

#根据会话id获取会话记录
def get_session(session_id):
    with open(f"./session/{session_id}.json", "r", encoding="utf-8") as f:
        return json.load(f)

#封装（数据模型）
class api_response(BaseModel):
    code: int
    message: str
    data: Any

class chat_message(BaseModel):
    session_id:Any
    message: str



#生成会话id方法
def generate_session_id():
    return datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

#加载会话列表
@app.get("/api/sessions")
def load_session_list():
    session_list = os.listdir("./session")
    ids = [file.split(".")[0] for file in session_list]#获取会话ID
    ids.sort(reverse=True)#倒序排序
    return api_response(code=200, message="获取会话列表成功", data=ids)


#加载指定会话
@app.get("/api/sessions/{session_id}")
def load_session(session_id: str) -> api_response:
    #获取文件
    sessiondata = get_session(session_id)
    return api_response(code=200, message="获取会话成功", data=sessiondata)


#删除对话
@app.delete("/api/sessions/{session_id}")
def delete_session(session_id: str):
    os.remove(f"./session/{session_id}.json")
    return api_response(code=200,message='删除成功', data={})





#创建会话
@app.post("/api/sessions")
def create_session():
    #生成会话ID
    session_id = generate_session_id()

    #组装会话信息,保存到文件
    session_data={
        "cruet_id": session_id,
        "message":[]
    }
    with open(f"./session/{session_id}.json", "w", encoding="utf-8") as f:
        json.dump(session_data, f, ensure_ascii=False, indent=4)
    #返回会话信息
    # return {
    #     "code":200,
    #     "message":"创建会话成功",
    #     "time":generate_session_id()
    # }
    return api_response(code=200, message="创建会话成功", data=session_id)


#与ai对话
@app.post("/api/chat")
def chat(message: chat_message):
    logging.info(f"{message.session_id}")

    #逻辑交互
    #1，加载json文件中的会话
    cursession = get_session(message.session_id)


    #2，构建ai模型会话数据
    messages = [
        {"role": "system", "content": 提示词.SYSTEM_PROMPT}
    ]
    #循环会话数据，添加到messages中
    for se in cursession["message"]:
       messages.append(se)
    #把用户新的消息添加到messages中
    messages.append({"role": "user", "content": message.message})



    #3，调用ai模型
    client = OpenAI(
        api_key="sk-86fab73560804bcd990eccda4dc33b27",
        base_url="https://api.deepseek.com")

    response = client.chat.completions.create(
        model="deepseek-flash",
        messages=messages,
    )



    #4，获取响应的数据
    ai_response = response.choices[0].message.content
    logging.info(ai_response)


    #5，更新列表中的消息
    messages.pop(0)
    messages.append({"role": "assistant", "content": ai_response})
    cursession["message"] = messages


    #6，保存消息到json文件
    with open(f"./session/{message.session_id}.json", "w", encoding="utf-8") as f:
        json.dump(cursession, f, ensure_ascii=False, indent=4)


    #7，返回数据
    return api_response(code=200, message="对话成功", data=ai_response)



if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host='127.0.0.1', port=8000,access_log=False)

