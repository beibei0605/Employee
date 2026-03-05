#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
本地HTTP服务器 - 用于访问Confluence文章统计报表
"""

import http.server
import socketserver
import os
import webbrowser
from pathlib import Path

# 配置
PORT = 8000
DIRECTORY = Path(__file__).parent

class ConfluenceReportHandler(http.server.SimpleHTTPRequestHandler):
    """自定义HTTP请求处理器"""

    def do_GET(self):
        # 处理根路径
        if self.path == '/' or self.path == '':
            self.path = '/author_report_with_export.html'

        # 处理HTML文件
        if self.path.endswith('.html'):
            return http.server.SimpleHTTPRequestHandler.do_GET(self)

        return http.server.SimpleHTTPRequestHandler.do_GET(self)

    def end_headers(self):
        # 添加CORS头，允许跨域
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        http.server.SimpleHTTPRequestHandler.end_headers(self)

def start_server():
    """启动本地Web服务器"""

    # 切换到脚本所在目录
    os.chdir(DIRECTORY)

    # 创建服务器
    with socketserver.TCPServer(("", PORT), ConfluenceReportHandler) as httpd:
        url = f"http://localhost:{PORT}"

        print("=" * 60)
        print("🚀 Confluence文章统计报表 - 本地Web服务器")
        print("=" * 60)
        print(f"\n服务器地址: {url}")
        print(f"工作目录: {DIRECTORY}")
        print("\n按 Ctrl+C 停止服务器\n")

        # 自动打开浏览器
        try:
            webbrowser.open(url)
        except:
            pass

        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n\n服务器已停止")

if __name__ == "__main__":
    start_server()
