from flask import Flask, render_template
from flask_socketio import SocketIO, send, emit

# FlaskアプリとSocketIOの初期化
app = Flask(__name__)
# 適切なシークレットキーを設定してください
app.config['SECRET_KEY'] = 'your_secret_key_here' 

# 🌟 修正点: cors_allowed_origins を追加し、接続元を許可する 🌟
# '*' は全てのアドレスからの接続を許可しますが、セキュリティ上の理由から開発時のみ推奨されます。
# ログにあるIPアドレス（192.168.10.24, 192.168.10.19）を明示的に含めています。
socketio = SocketIO(app, cors_allowed_origins=["http://127.0.0.1:8080", "http://192.168.10.24:8080", "http://192.168.10.19:8080", "*"], logger=True, engineio_logger=True)

# サーバー側でチャット履歴を保存するリストを作成
chat_history = []

@app.route('/')
def index():
    # index.html をレンダリング
    return render_template('index.html')

# 誰かが新しく "接続" してきた時の処理
@socketio.on('connect')
def handle_connect():
    print('クライアントが接続しました。履歴を送信します。')
    # 接続してきたクライアントだけに、今までの履歴をすべて送る
    for msg in chat_history:
        # メッセージを 'message' イベントとして送信
        send(msg) 

# 'message' イベントでメッセージが受信された時の処理
@socketio.on('message')
def handle_message(msg):
    print('Received message: ' + msg)
    
    # 新しいメッセージを履歴リストに追加
    chat_history.append(msg)
    
    # 接続している全員（自分を含む）にメッセージを送信（ブロードキャスト）
    send(msg, broadcast=True)

# サーバーの実行
if __name__ == '__main__':
    # host='0.0.0.0' (全員に公開), port=8080 (ポート指定)
    print("サーバーを http://0.0.0.0:8080/ で起動します")
    socketio.run(app, debug=True, host='0.0.0.0', port=8080, allow_unsafe_werkzeug=True)