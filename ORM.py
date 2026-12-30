import datetime
from fastapi import FastAPI,Depends
from sqlalchemy import *
from sqlalchemy.ext.asyncio import async_engine_from_config,AsyncSession,async_sessionmaker
from sqlalchemy.orm import DeclarativeBase,Mapped,mapped_column
from contextlib import asynccontextmanager


app = FastAPI()

url = "mysql+asyncmy://root:123456@127.0.0.1:3306/testdb?charset=utf8mb4"

#1，创建异步引擎
async_engine = async_engine_from_config(
    {"sqlalchemy.url": url,
     "echo": True,#可选，输出日志
     "pool_size": 10,#可选，连接池大小
     "max_overflow": 20#可选，连接池最大溢出数
     }
)

#2，定义模型类 基类+表对应的模型类
#创建一个基表，包含创建时间、更新时间
class base(DeclarativeBase):
    create_time: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.now, comment="创建时间")
    update_time: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.now, onupdate=datetime.datetime.now, comment="更新时间")

#创建一个表，继承自base，包含id，书名，作者，价格，出版社
class book(base):
    __tablename__ = "book"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="主键")
    name: Mapped[str] = mapped_column(String(100), comment="书名")
    author: Mapped[str] = mapped_column(String(100), comment="作者")
    price: Mapped[float] = mapped_column(Float, comment="价格")
    publisher: Mapped[str] = mapped_column(String(100), comment="出版社")

#3，创建表,定义函数建表 -》fastapi启动的时候调用这个建表函数
async def create_table():
    #获取异步引擎，创建事务，建表
    async with async_engine.begin() as conn:
        await conn.run_sync(base.metadata.create_all)   #使用base模型类的元数据创建

@asynccontextmanager
async def startup_event():
    await create_table()

"""
定义一个查询图书功能的接口 -> 创建依赖项获取数据库会话-》Depends注入路由函数就行
"""
#创建数据库会话
async_sessionmaker = async_sessionmaker(
    async_engine,#绑定引擎
    class_=AsyncSession,#使用AsyncSession
    expire_on_commit=False,#可选，提交后不过期，不需要再重新查询数据库
   )

async def get_db():
    async with async_sessionmaker() as session:
        try :
            yield session #返回数据库会话交由路由函数使用
            await session.commit()
        except Exception as e:
            await session.rollback()
            raise e
        finally:
            await session.close()


@app.get("/")
def read_root():
    return {"Hello": "World"}

@app.get("/book")
async def get_book(db: AsyncSession = Depends(get_db)):
    #查询所有图书
    result = await db.execute(select(book))
    return result.scalars().all()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
