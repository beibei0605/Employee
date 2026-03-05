#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
统计Confluence网站上特定作者的文章数量 - 生成HTML统计报表（带Excel导出功能）
"""

import requests
import re
from collections import defaultdict
from html import unescape
import sys
import io
import json
from datetime import datetime

# 设置标准输出编码为UTF-8
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 目标作者
TARGET_AUTHOR = "陈萍"

# 基础URL
BASE_URL = "https://wiki.nbhx.com.cn"

# 目录页面
DIRECTORY_URL = "https://wiki.nbhx.com.cn/pages/viewpage.action?pageId=331998"

# HTML报告输出文件
HTML_REPORT_FILE = "author_report_export.html"

# 中文月份映射（用于可能的日期解析）
MONTH_MAP = {
    '一月': 1, '二月': 2, '三月': 3, '四月': 4,
    '五月': 5, '六月': 6, '七月': 7, '八月': 8,
    '九月': 9, '十月': 10, '十一月': 11, '十二月': 12
}

def get_page_ids_from_directory():
    """从目录页面获取所有文章ID"""
    try:
        print(f"正在获取目录页面: {DIRECTORY_URL}")
        response = requests.get(DIRECTORY_URL, timeout=30)
        response.encoding = 'utf-8'
        content = response.text

        # 提取所有pageId
        page_ids = re.findall(r'pageId=(\d+)', content)
        # 去重并排序
        page_ids = sorted(set(page_ids))
        print(f"从目录页面找到 {len(page_ids)} 个文章ID")
        return page_ids
    except Exception as e:
        print(f"获取目录页面失败: {e}")
        return []

def get_page_author_and_date(page_id):
    """获取文章的作者和创建日期，返回详细信息"""
    try:
        url = f"{BASE_URL}/pages/viewpage.action?pageId={page_id}"
        response = requests.get(url, timeout=15)
        response.encoding = 'utf-8'
        content = response.text

        # 查找创建信息
        # 格式: 由<span class='author'>...>作者名</a></span>创建于...月 DD, YYYY
        pattern = r"由\s*<span\s+class='author'[^>]*>.*?>([^<]+)</a>"
        author_match = re.search(pattern, content, re.DOTALL)

        author = None
        if author_match:
            author = author_match.group(1).strip()
            # 清理可能的空白字符
            author = re.sub(r'\s+', '', author)

        # 查找日期 - 支持多种格式
        # 格式1: 创建于...月 DD, YYYY
        # 格式2: 最后修改于...月 DD, YYYY
        year = None
        full_date = None

        # 先尝试"创建于"格式
        date_pattern = r"创建于[^>]*?>([一二三四五六七八九十]+月\s+\d+,\s*\d{4})"
        date_match = re.search(date_pattern, content)

        # 如果没找到，尝试"最后修改于"格式
        if not date_match:
            date_pattern = r"最后修改于[^>]*?>([一二三四五六七八九十]+月\s+\d+,\s*\d{4})"
            date_match = re.search(date_pattern, content)

        if date_match:
            date_text = date_match.group(1)
            full_date = date_text
            # 提取年份
            year_match = re.search(r'(\d{4})', date_text)
            if year_match:
                year = year_match.group(1)

        # 获取页面标题
        title_match = re.search(r'<title>([^<]+)</title>', content)
        title = title_match.group(1).split(' - ')[0] if title_match else f"页面{page_id}"

        return {
            'page_id': page_id,
            'url': url,
            'author': author,
            'year': year,
            'full_date': full_date,
            'title': title
        }
    except Exception as e:
        print(f"获取页面 {page_id} 失败: {e}")
        return None

def generate_html_report(target_articles, all_authors, target_author):
    """生成HTML统计报表（带Excel导出功能）"""
    # 计算统计数据
    total_articles = sum(len(articles) for articles in target_articles.values())
    years = sorted([y for y in target_articles.keys() if y != '未知年份'])
    if '未知年份' in target_articles:
        years.append('未知年份')

    # 按年份统计
    year_stats = {}
    for year in years:
        year_stats[year] = len(target_articles.get(year, []))

    # 获取最大值用于计算百分比
    max_count = max(year_stats.values()) if year_stats else 1

    # 构建文章数据（用于导出）
    articles_data = []
    for year in years:
        for article in target_articles.get(year, []):
            articles_data.append({
                'year': year,
                'title': article.get('title', ''),
                'date': article.get('full_date', ''),
                'url': article.get('url', '')
            })

    # 将数据转换为JSON字符串供JavaScript使用
    articles_json = json.dumps(articles_data, ensure_ascii=False)
    year_stats_json = json.dumps(year_stats, ensure_ascii=False)

    # 生成HTML
    html_content = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Confluence文章统计报表 - {target_author}</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: "Microsoft YaHei", "PingFang SC", "Helvetica Neue", Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}

        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
            overflow: hidden;
        }}

        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 40px;
        }}

        .header h1 {{
            font-size: 2.5em;
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.2);
        }}

        .header .subtitle {{
            font-size: 1.1em;
            opacity: 0.9;
        }}

        .export-btn {{
            background: white;
            color: #667eea;
            border: none;
            padding: 12px 24px;
            border-radius: 8px;
            font-size: 1em;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
        }}

        .export-btn:hover {{
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(0, 0, 0, 0.3);
            background: #f8f9fa;
        }}

        .content {{
            padding: 40px;
        }}

        .summary-cards {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 40px;
        }}

        .card {{
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            border-radius: 15px;
            padding: 25px;
            text-align: center;
            transition: transform 0.3s ease, box-shadow 0.3s ease;
        }}

        .card:hover {{
            transform: translateY(-5px);
            box-shadow: 0 10px 25px rgba(0, 0, 0, 0.15);
        }}

        .card h3 {{
            color: #333;
            font-size: 1em;
            margin-bottom: 10px;
            opacity: 0.8;
        }}

        .card .number {{
            font-size: 3em;
            font-weight: bold;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }}

        .section {{
            margin-bottom: 40px;
        }}

        .section-title {{
            font-size: 1.5em;
            color: #333;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 3px solid #667eea;
        }}

        .stats-table {{
            width: 100%;
            border-collapse: collapse;
            background: white;
            border-radius: 15px;
            overflow: hidden;
            box-shadow: 0 5px 15px rgba(0, 0, 0, 0.05);
        }}

        .stats-table thead {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }}

        .stats-table th {{
            padding: 15px;
            text-align: left;
            font-weight: 600;
        }}

        .stats-table td {{
            padding: 15px;
            border-bottom: 1px solid #eee;
        }}

        .stats-table tbody tr:hover {{
            background: #f9fafb;
        }}

        .progress-bar {{
            height: 8px;
            background: #e0e0e0;
            border-radius: 4px;
            overflow: hidden;
            margin-top: 5px;
        }}

        .progress-fill {{
            height: 100%;
            background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
            border-radius: 4px;
            transition: width 0.5s ease;
        }}

        .year-badge {{
            display: inline-block;
            padding: 5px 12px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border-radius: 20px;
            font-size: 0.9em;
            font-weight: 600;
        }}

        .article-list {{
            display: grid;
            gap: 15px;
        }}

        .article-item {{
            background: white;
            border: 1px solid #eee;
            border-radius: 10px;
            padding: 15px 20px;
            transition: all 0.3s ease;
        }}

        .article-item:hover {{
            border-color: #667eea;
            box-shadow: 0 5px 15px rgba(102, 126, 234, 0.2);
        }}

        .article-title {{
            font-weight: 600;
            color: #333;
            margin-bottom: 8px;
        }}

        .article-meta {{
            display: flex;
            gap: 20px;
            font-size: 0.9em;
            color: #666;
        }}

        .article-link {{
            color: #667eea;
            text-decoration: none;
            transition: color 0.3s ease;
        }}

        .article-link:hover {{
            color: #764ba2;
            text-decoration: underline;
        }}

        .footer {{
            text-align: center;
            padding: 20px;
            color: #666;
            font-size: 0.9em;
            border-top: 1px solid #eee;
        }}

        @media (max-width: 768px) {{
            .header {{
                flex-direction: column !important;
                text-align: center;
            }}
            .header h1 {{
                font-size: 1.8em;
            }}
            .summary-cards {{
                grid-template-columns: 1fr;
            }}
            .content {{
                padding: 20px;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header" style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 20px;">
            <div>
                <h1>📊 Confluence 文章统计报表</h1>
                <p class="subtitle">作者: <strong>{target_author}</strong> | 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            </div>
            <button onclick="exportToExcel()" class="export-btn">
                📥 导出Excel
            </button>
        </div>

        <div class="content">
            <!-- 汇总卡片 -->
            <div class="summary-cards">
                <div class="card">
                    <h3>📝 总文章数</h3>
                    <div class="number">{total_articles}</div>
                </div>
                <div class="card">
                    <h3>📅 涉及年份</h3>
                    <div class="number">{len([y for y in years if y != '未知年份'])}</div>
                </div>
                <div class="card">
                    <h3>📈 最高年份</h3>
                    <div class="number" style="font-size: 2em;">
                        {max(year_stats.items(), key=lambda x: x[1])[0] if year_stats else '-'}
                    </div>
                </div>
            </div>

            <!-- 统计表格 -->
            <div class="section">
                <h2 class="section-title">📋 年份统计详情</h2>
                <table class="stats-table">
                    <thead>
                        <tr>
                            <th>年份</th>
                            <th>文章数量</th>
                            <th>占比</th>
                            <th>分布</th>
                        </tr>
                    </thead>
                    <tbody>
'''

    for year in years:
        count = year_stats.get(year, 0)
        percentage = (count / total_articles * 100) if total_articles > 0 else 0
        bar_width = (count / max_count * 100) if max_count > 0 else 0

        html_content += f'''
                        <tr>
                            <td><span class="year-badge">{year}</span></td>
                            <td><strong>{count}</strong> 篇</td>
                            <td>{percentage:.1f}%</td>
                            <td style="width: 30%;">
                                <div class="progress-bar">
                                    <div class="progress-fill" style="width: {bar_width}%;"></div>
                                </div>
                            </td>
                        </tr>
'''

    html_content += '''
                    </tbody>
                </table>
            </div>

            <!-- 文章列表 -->
            <div class="section">
                <h2 class="section-title">📄 文章列表</h2>
'''

    for year in years:
        if year in target_articles and target_articles[year]:
            html_content += f'''
                <h3 style="margin: 20px 0 15px 0; color: #667eea;">{year} ({len(target_articles[year])} 篇)</h3>
                <div class="article-list">
'''
            for article in target_articles[year]:
                html_content += f'''
                    <div class="article-item">
                        <div class="article-title">{article.get('title', 'N/A')}</div>
                        <div class="article-meta">
                            <span>📅 {article.get('full_date', '未知日期')}</span>
                            <span>🔗 <a href="{article['url']}" target="_blank" class="article-link">查看文章</a></span>
                        </div>
                    </div>
'''
            html_content += '''
                </div>
'''

    html_content += f'''
            </div>
        </div>

        <div class="footer">
            <p>本报表由 Python 脚本自动生成 | Confluence 知识库文章统计</p>
        </div>
    </div>

    <script>
        // 文章数据
        const articlesData = {articles_json};
        const yearStats = {year_stats_json};

        function exportToExcel() {{
            // 创建Excel内容
            let excelContent = '\\uFEFF'; // UTF-8 BOM
            excelContent += '年份\\t文章标题\\t创建日期\\t链接\\n';

            // 按年份排序
            const sortedArticles = articlesData.sort((a, b) => a.year.localeCompare(b.year));

            sortedArticles.forEach(article => {{
                excelContent += article.year + '\\t';
                excelContent += article.title + '\\t';
                excelContent += article.date + '\\t';
                excelContent += article.url + '\\n';
            }});

            // 添加统计汇总
            excelContent += '\\n年份统计\\t文章数量\\t占比\\n';
            const total = Object.values(yearStats).reduce((a, b) => a + b, 0);
            Object.keys(yearStats).sort().forEach(year => {{
                const count = yearStats[year];
                const pct = ((count / total) * 100).toFixed(1) + '%';
                excelContent += year + '\\t' + count + '\\t' + pct + '\\n';
            }});

            // 创建Blob并下载
            const blob = new Blob([excelContent], {{ type: 'text/csv;charset=utf-8;' }});
            const link = document.createElement('a');
            const url = URL.createObjectURL(blob);

            link.setAttribute('href', url);
            link.setAttribute('download', 'author_report_' + new Date().toISOString().slice(0,10) + '.csv');
            link.style.visibility = 'hidden';

            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
        }}
    </script>
</body>
</html>
'''

    # 保存HTML文件
    with open(HTML_REPORT_FILE, 'w', encoding='utf-8') as f:
        f.write(html_content)

    print(f"\\n[OK] HTML报告已生成: {HTML_REPORT_FILE}")
    print(f"   请在浏览器中打开 {HTML_REPORT_FILE} 查看完整报表")
    print(f"   点击页面右上角的 '导出Excel' 按钮即可导出数据")

    return HTML_REPORT_FILE

def main():
    print("=" * 60)
    print(f"开始统计作者 '{{TARGET_AUTHOR}}' 的文章数量...")
    print("=" * 60)

    # 方法2: 逐个检查目录中的文章
    print("\\n正在获取文章列表...")
    page_ids = get_page_ids_from_directory()

    if not page_ids:
        print("无法获取文章列表")
        print("\\n建议:")
        print("1. 检查网络连接")
        print("2. 确认网站是否需要登录")
        print("3. 提供页面HTML源代码进行分析")
        return

    print(f"\\n开始检查 {{len(page_ids)}} 个文章...\\n")

    # 统计所有作者
    all_authors = defaultdict(int)
    # 目标作者的文章，按年份分组，存储完整信息
    target_articles = defaultdict(list)  # {{year: [article_details]}}

    for i, page_id in enumerate(page_ids, 1):
        article_info = get_page_author_and_date(page_id)

        if article_info and article_info.get('author'):
            author = article_info['author']
            all_authors[author] += 1

            if TARGET_AUTHOR in author:
                year = article_info.get('year')
                if year:
                    target_articles[year].append(article_info)
                else:
                    target_articles['未知年份'].append(article_info)
                print(f"  \\u2713 找到: {{article_info['title']}} - {{year or '未知年份'}}")

        # 每50个页面显示进度
        if i % 50 == 0:
            print(f"  进度: {{i}}/{{len(page_ids)}} 已检查")

        # 避免请求过快
        if i % 20 == 0:
            import time
            time.sleep(0.5)

    # 输出控制台结果
    print("\\n" + "=" * 60)
    print(f"作者 '{{TARGET_AUTHOR}}' 创建的文章统计:")
    print("=" * 60)

    if target_articles:
        total = 0
        for year in sorted(target_articles.keys()):
            articles = target_articles[year]
            count = len(articles)
            total += count
            print(f"  {{year}}年: {{count}} 篇")
        print(f"\\n总计: {{total}} 篇文章")
    else:
        print(f"未找到作者 '{{TARGET_AUTHOR}}' 创建的文章")
        print("\\n可能的原因:")
        print("1. 该作者没有在此目录中创建文章")
        print("2. 文章作者名称格式不同（可能包含空格或其他字符）")
        print("3. 需要登录才能查看完整信息")

    # 显示找到的所有作者（前15个）
    print("\\n" + "=" * 60)
    print("页面中找到的所有作者（前15个）:")
    print("=" * 60)
    for author, count in sorted(all_authors.items(), key=lambda x: x[1], reverse=True)[:15]:
        print(f"  {{author}}: {{count}} 篇")

    # 生成HTML报告
    if target_articles:
        print("\\n" + "=" * 60)
        print("正在生成HTML统计报表（带导出功能）...")
        print("=" * 60)
        generate_html_report(target_articles, all_authors, TARGET_AUTHOR)

if __name__ == "__main__":
    main()
