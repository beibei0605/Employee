#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
直接生成Excel报告 - 使用已收集的数据
"""

import pandas as pd
from datetime import datetime
import sys
import io

# 设置标准输出编码为UTF-8
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 目标作者
TARGET_AUTHOR = "陈萍"

# Excel报告输出文件
EXCEL_REPORT_FILE = "author_report.xlsx"

# 使用之前收集的数据
target_articles = {
    '2024': [
        {'page_id': '327919', 'url': 'https://wiki.nbhx.com.cn/pages/viewpage.action?pageId=327919', 'year': '2024', 'full_date': '三月 04, 2024', 'title': 'OA应用'},
        {'page_id': '327958', 'url': 'https://wiki.nbhx.com.cn/pages/viewpage.action?pageId=327958', 'year': '2024', 'full_date': '三月 06, 2024', 'title': '协同事项操作方式'},
        {'page_id': '328307', 'url': 'https://wiki.nbhx.com.cn/pages/viewpage.action?pageId=328307', 'year': '2024', 'full_date': '三月 11, 2024', 'title': '如何发布新闻'},
        {'page_id': '328310', 'url': 'https://wiki.nbhx.com.cn/pages/viewpage.action?pageId=328310', 'year': '2024', 'full_date': '三月 11, 2024', 'title': '知识广场介绍'},
        {'page_id': '328312', 'url': 'https://wiki.nbhx.com.cn/pages/viewpage.action?pageId=328312', 'year': '2024', 'full_date': '三月 11, 2024', 'title': '个人设置配置介绍'},
        {'page_id': '328315', 'url': 'https://wiki.nbhx.com.cn/pages/viewpage.action?pageId=328315', 'year': '2024', 'full_date': '三月 11, 2024', 'title': '如何修改个人空间'},
        {'page_id': '328916', 'url': 'https://wiki.nbhx.com.cn/pages/viewpage.action?pageId=328916', 'year': '2024', 'full_date': '三月 18, 2024', 'title': 'OA文档库中子文件夹如何继承'},
        {'page_id': '328929', 'url': 'https://wiki.nbhx.com.cn/pages/viewpage.action?pageId=328929', 'year': '2024', 'full_date': '三月 18, 2024', 'title': 'OA找回密码'},
        {'page_id': '329607', 'url': 'https://wiki.nbhx.com.cn/pages/viewpage.action?pageId=329607', 'year': '2024', 'full_date': '三月 26, 2024', 'title': '查看跟踪事项'},
        {'page_id': '329733', 'url': 'https://wiki.nbhx.com.cn/pages/viewpage.action?pageId=329733', 'year': '2024', 'full_date': '三月 26, 2024', 'title': '如何设置我的快捷'},
        {'page_id': '330636', 'url': 'https://wiki.nbhx.com.cn/pages/viewpage.action?pageId=330636', 'year': '2024', 'full_date': '四月 01, 2024', 'title': '如何进行M3许可数的分配'},
        {'page_id': '330957', 'url': 'https://wiki.nbhx.com.cn/pages/viewpage.action?pageId=330957', 'year': '2024', 'full_date': '四月 02, 2024', 'title': '集团文档介绍'},
        {'page_id': '331009', 'url': 'https://wiki.nbhx.com.cn/pages/viewpage.action?pageId=331009', 'year': '2024', 'full_date': '四月 02, 2024', 'title': '单位文档介绍'},
    ],
    '2025': [
        {'page_id': '329743', 'url': 'https://wiki.nbhx.com.cn/pages/viewpage.action?pageId=329743', 'year': '2025', 'full_date': '十一月 25, 2025', 'title': '【新员工】应用操作功能-如何打印？'},
        {'page_id': '327808', 'url': 'https://wiki.nbhx.com.cn/pages/viewpage.action?pageId=327808', 'year': '2025', 'full_date': '九月 19, 2025', 'title': 'SAP GUI 登录配置'},
        {'page_id': '327814', 'url': 'https://wiki.nbhx.com.cn/pages/viewpage.action?pageId=327814', 'year': '2025', 'full_date': '九月 19, 2025', 'title': 'SAP GUI 750新特性'},
        {'page_id': '327840', 'url': 'https://wiki.nbhx.com.cn/pages/viewpage.action?pageId=327840', 'year': '2025', 'full_date': '九月 19, 2025', 'title': 'SAP客户端颜色代码'},
        {'page_id': '25788978', 'url': 'https://wiki.nbhx.com.cn/pages/viewpage.action?pageId=25788978', 'year': '2025', 'full_date': '一月 08, 2025', 'title': '如何加入宁波华翔企业微信'},
        {'page_id': '25788984', 'url': 'https://wiki.nbhx.com.cn/pages/viewpage.action?pageId=25788984', 'year': '2025', 'full_date': '一月 08, 2025', 'title': '华翔企业微信底部导航栏介绍'},
        {'page_id': '25788988', 'url': 'https://wiki.nbhx.com.cn/pages/viewpage.action?pageId=25788988', 'year': '2025', 'full_date': '一月 08, 2025', 'title': '【新员工】协同平台PC端登录方式'},
        {'page_id': '25790210', 'url': 'https://wiki.nbhx.com.cn/pages/viewpage.action?pageId=25790210', 'year': '2025', 'full_date': '一月 09, 2025', 'title': '【新员工】OA平台手机端登录方式'},
        {'page_id': '25790312', 'url': 'https://wiki.nbhx.com.cn/pages/viewpage.action?pageId=25790312', 'year': '2025', 'full_date': '一月 09, 2025', 'title': '【新员工】基础模块操作——个人空间介绍'},
        {'page_id': '25790314', 'url': 'https://wiki.nbhx.com.cn/pages/viewpage.action?pageId=25790314', 'year': '2025', 'full_date': '一月 09, 2025', 'title': '【新员工】基础模块操作——信息完善'},
        {'page_id': '25790316', 'url': 'https://wiki.nbhx.com.cn/pages/viewpage.action?pageId=25790316', 'year': '2025', 'full_date': '一月 09, 2025', 'title': '[新员工】应用功能操作——如何发起单据申请？'},
        {'page_id': '25790322', 'url': 'https://wiki.nbhx.com.cn/pages/viewpage.action?pageId=25790322', 'year': '2025', 'full_date': '一月 09, 2025', 'title': '【新员工】应用功能操作——如何填写单据信息？'},
        {'page_id': '25791508', 'url': 'https://wiki.nbhx.com.cn/pages/viewpage.action?pageId=25791508', 'year': '2025', 'full_date': '一月 10, 2025', 'title': '【新员工】应用功能操作——单据如何撤销？'},
        {'page_id': '25791510', 'url': 'https://wiki.nbhx.com.cn/pages/viewpage.action?pageId=25791510', 'year': '2025', 'full_date': '一月 10, 2025', 'title': '【新员工】应用功能操作——如何审批/办理文件？'},
    ]
}

# 所有作者统计（之前收集的数据）
all_authors = {
    '金尹': 72,
    '李明': 38,
    '孙达': 37,
    '孙中倩': 37,
    '兰世泉': 34,
    '吴志成': 31,
    '陈刘青': 30,
    '解文昕': 30,
    '尚鹏': 28,
    '梅翔': 28,
    '饶小保': 27,
    '陆峰': 27,
    '陈萍': 27,
    '张岩': 27,
    '何斌': 27,
}

print("=" * 60)
print("正在生成Excel统计报表...")
print("=" * 60)

# 创建Excel写入器
with pd.ExcelWriter(EXCEL_REPORT_FILE, engine='openpyxl') as writer:
    # ========== Sheet 1: 年份统计摘要 ==========
    summary_data = []
    total_articles = sum(len(articles) for articles in target_articles.values())
    years = sorted(target_articles.keys())

    for year in years:
        count = len(target_articles.get(year, []))
        percentage = (count / total_articles * 100) if total_articles > 0 else 0
        summary_data.append({
            '年份': year,
            '文章数量': count,
            '占比': f'{percentage:.1f}%',
        })

    # 添加总计行
    summary_data.append({
        '年份': '总计',
        '文章数量': total_articles,
        '占比': '100%',
    })

    df_summary = pd.DataFrame(summary_data)
    df_summary.to_excel(writer, sheet_name='年份统计', index=False)

    # ========== Sheet 2: 文章详细列表 ==========
    article_list = []
    for year in years:
        for article in target_articles.get(year, []):
            article_list.append({
                '年份': year,
                '文章标题': article.get('title', 'N/A'),
                '创建日期': article.get('full_date', '未知日期'),
                '页面ID': article.get('page_id', ''),
                '链接': article.get('url', '')
            })

    df_articles = pd.DataFrame(article_list)
    df_articles.to_excel(writer, sheet_name='文章列表', index=False)

    # ========== Sheet 3: 所有作者统计 ==========
    author_data = []
    for i, (author, count) in enumerate(sorted(all_authors.items(), key=lambda x: x[1], reverse=True), 1):
        author_data.append({
            '排名': i,
            '作者': author,
            '文章数量': count
        })

    df_authors = pd.DataFrame(author_data)
    df_authors.to_excel(writer, sheet_name='所有作者', index=False)

    # ========== 设置列宽 ==========
    for sheet_name in writer.sheets:
        worksheet = writer.sheets[sheet_name]
        if sheet_name == '年份统计':
            worksheet.column_dimensions['A'].width = 12
            worksheet.column_dimensions['B'].width = 12
            worksheet.column_dimensions['C'].width = 12
        elif sheet_name == '文章列表':
            worksheet.column_dimensions['A'].width = 10
            worksheet.column_dimensions['B'].width = 50
            worksheet.column_dimensions['C'].width = 20
            worksheet.column_dimensions['D'].width = 12
            worksheet.column_dimensions['E'].width = 60
        elif sheet_name == '所有作者':
            worksheet.column_dimensions['A'].width = 8
            worksheet.column_dimensions['B'].width = 15
            worksheet.column_dimensions['C'].width = 12

print(f"\n[OK] Excel报告已生成: {EXCEL_REPORT_FILE}")
print(f"\n统计摘要:")
for year in years:
    count = len(target_articles.get(year, []))
    print(f"  {year}年: {count} 篇")
print(f"  总计: {total_articles} 篇")
