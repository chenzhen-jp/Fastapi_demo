# coding=utf-8
import websocket
import time
import threading

def on_message(ws, message):
    print(f"收到消息: {message}")

def on_error(ws, error):
    print(f"错误: {error}")

def on_close(ws, close_status_code, close_msg):
    print("连接已关闭")

def on_open(ws):
    print("连接已建立")
    
    # 发送测试订阅消息
    def run(*args):
        time.sleep(1)
        ws.send('{"type": "subscribe", "drone_id": "1581F6QAD249M00G3GY9"}')
        print("已发送订阅消息")
        time.sleep(5)
        ws.close()
        print("连接已关闭")
    
    threading.Thread(target=run).start()

if __name__ == "__main__":
    ws = websocket.WebSocketApp("ws://localhost:9999",
                                on_open=on_open,
                                on_message=on_message,
                                on_error=on_error,
                                on_close=on_close)
    
    ws.run_forever()