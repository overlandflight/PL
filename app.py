# app.py - 东方财富股吧弹幕后端服务（带时间字段）
from flask import Flask, jsonify, request
from flask_cors import CORS
from stock_stil import comments
import logging
import time

logging.basicConfig(level=logging.INFO)

app = Flask(__name__)
CORS(app)

@app.route('/')
def home():
    return "股吧弹幕后端服务运行中，请访问 /api/guba?code=股票代码"

@app.route('/api/guba', methods=['GET'])
def get_guba_posts():
    stock_code = request.args.get('code', '603689')
    app.logger.info(f"收到请求，股票代码: {stock_code}")

    try:
        post_list = comments.getEastMoneyPostList(stock_code=stock_code)
        post_list = post_list[:30]  # 取前30条
        
        result = []
        for post in post_list:
            # 获取昵称
            nickname = getattr(post, 'user_nickname', None)
            if not nickname:
                nickname = getattr(post, 'userScreenName', '股吧用户')
            
            # 获取标题/内容
            title = getattr(post, 'post_title', '')
            if not title:
                title = getattr(post, 'title', '分享观点')
            content = title[:40] + ('…' if len(title) > 40 else '')
            
            # 获取发布时间（重点）
            # 常见属性名：post_publish_time, post_time, publish_time
            post_time = getattr(post, 'post_publish_time', None)
            if not post_time:
                post_time = getattr(post, 'post_time', None)
            if not post_time:
                post_time = getattr(post, 'publish_time', '')
            
            # 格式化时间（如果post_time是时间戳则转换，否则原样）
            formatted_time = format_time(post_time)
            
            full_text = f"{nickname} : {content}"
            
            result.append({
                'user': nickname,
                'content': content,
                'time': formatted_time,      # 添加时间字段
                'full_text': full_text
            })
        
        app.logger.info(f"成功获取 {len(result)} 条帖子")
        return jsonify({
            'code': stock_code,
            'list': result
        })
    
    except Exception as e:
        app.logger.error(f"抓取失败: {str(e)}")
        return jsonify({'error': '抓取失败'}), 500

def format_time(t):
    """简单格式化时间，如果是时间戳则转成字符串，否则原样返回"""
    if not t:
        return ''
    # 如果是数字（时间戳），转换为可读时间
    if isinstance(t, (int, float)):
        # 假设是秒级时间戳
        return time.strftime('%m-%d %H:%M', time.localtime(t))
    # 如果是字符串，直接返回（可能已经是格式化的）
    return str(t)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)