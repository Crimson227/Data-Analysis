from sqlite3.dbapi2 import Timestamp
from copyreg import pickle
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
from fastapi import UploadFile, File
import numpy as np
import pickle

# 引入 sklearn 相关库
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error

from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from fastapi.responses import FileResponse
import datetime

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始数据
df = pd.DataFrame({
    'area': [80, 120, 150, 200],
    'room': [2, 3, 4, 5],      
    'age': [5, 10, 20, 25],
    'price': [100, 180, 220, 350]
})

# 全局模型变量（可选，用于后续预测）
model = None

@app.get('/data')
def get_data():
    return {
        'columns': list(df.columns),
        'rows': df.shape[0],
        'preview': df.head(20).to_dict(orient='records'),
    }

@app.post("/upload")
async def upload_data(file: UploadFile = File(...)):
    global df
    df = pd.read_csv(file.file)
    return {
        'status': 'ok',
        'rows': len(df)
    }

@app.post('/train')
def train_model():
    global df, model
    
    # 1. 检查列名
    required_cols = {'area', 'room', 'age', 'price'}
    
    # 检查所有必需列是否都在 df 的列中
    if not required_cols.issubset(set(df.columns)):
        return {'error': f"数据缺少必需列: {required_cols - set(df.columns)}"}

    # 2. 准备数据 X 和 y
    X = df[['area', 'room', 'age']] 
    y = df['price']

    # 任务1：划分训练集和测试集 (80% 训练, 20% 测试)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # 任务2：创建线性回归模型
    model = LinearRegression()

    # 任务3：训练:fit
    model.fit(X_train, y_train)

    # 任务4：预测:predict (在测试集上验证)
    y_pred = model.predict(X_test)

    # 任务5：评估结果：mae, rmse
    mae = mean_absolute_error(y_test, y_pred)
    mse = mean_squared_error(y_test, y_pred)
    rmse = np.sqrt(mse) # RMSE 是 MSE 的平方根

    pickle.dump(model, open('model.pkl', 'wb'))
    return {
        'mae': mae,
        'rmse': rmse,
        'message':'模型训练成功'
    }

from pydantic import BaseModel
class PredictInput(BaseModel):
    area: float
    room: int
    age: float

@app.post('/predict')
def predict_value(input:PredictInput):

    try:
        model = pickle.load(open('model.pkl', 'rb'))
    except:
        return {'error':' 模型未训练，点击/trian'}
        
    X_new = [{input.area, input.room, input.age}]
    prediction = model.predict(X_new)[0]

    return {'prediction': float(prediction)}

@app.get('/generate-report')
def generate_report(area: float,
                    rooms: int,
                    age: float,
                    prediction: float):
    pdfmetrics.registerFont(
        TTFont("SimHei","C:/Windows/Fonts/simhei.ttf")
    )
    filename = 'report.pdf'
    c = canvas.Canvas(filename)
    c.setFont('SimHei', 20)
    c.drawCentredString(300, 800, "机器学习预测报告")
    
    c.setFont("SimHei", 12)
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.drawString(50, 770, f"报告生成时间：{timestamp}")

    # 预测的输入特征
    c.drawString(50, 740, "输入参数：")
    c.drawString(70, 720, f"面积（area）：{area} 平方米")
    c.drawString(70, 700, f"房间数（rooms）：{rooms} 间")
    c.drawString(70, 680, f"屋龄（age）：{age} 年")

    # 预测的结果
    c.setFont("SimHei", 14)
    c.drawString(50, 650, f"预测房价：{prediction:.2f} 万元")

    # 保存结果
    c.showPage()
    c.save()

    return FileResponse(
        filename,
        media_type="application/pdf",
        filename="ML_Report.pdf"
    )


