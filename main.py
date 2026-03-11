#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A 股机构持仓数据统计分析工具
功能：获取 A 股所有股票最近 5 个季度的机构数量，生成包含增长率的 Excel 报表
"""

import akshare as ak
import pandas as pd
import numpy as np
from datetime import datetime
import os
from typing import List, Dict


def get_stock_list() -> pd.DataFrame:
    """获取 A 股所有股票代码和名称"""
    print("正在获取 A 股股票列表...")
    try:
        df = ak.stock_zh_a_spot_em()
        stocks = df[['代码', '名称']].copy()
        print(f"✅ 成功获取 {len(stocks)} 只股票")
        return stocks
    except Exception as e:
        print(f"❌ 获取股票列表失败：{e}")
        return None


def get_institution_hold_data(stock_code: str) -> pd.DataFrame:
    """获取单只股票的机构持仓数据（多个季度）"""
    try:
        # 获取机构持仓历史数据
        df = ak.stock_institute_hold_detail_symbol(symbol=stock_code)
        if df is None or len(df) == 0:
            return pd.DataFrame()
        
        # 重命名列名
        rename_dict = {
            '公告日期': 'quarter',
            '机构数': 'institution_count'
        }
        df = df.rename(columns=rename_dict)
        
        # 提取季度信息（从日期提取年季）
        df['quarter'] = pd.to_datetime(df['quarter']).dt.strftime('%Y-Q%m')
        df['quarter'] = df['quarter'].str.replace('-Q1-', '-Q4-').str.replace('-Q2-', '-Q1-').str.replace('-Q3-', '-Q2-').str.replace('-Q4-', '-Q3-')
        
        # 修正季度映射：1 月 -3 月→Q1，4 月 -6 月→Q2，7 月 -9 月→Q3，10 月 -12 月→Q4
        def fix_quarter(date_str):
            date = pd.to_datetime(date_str)
            month = date.month
            year = date.year
            q = (month - 1) // 3 + 1
            return f"{year}-Q{q}"
        
        df['quarter'] = pd.to_datetime(df['quarter']).map(fix_quarter)
        df = df[['quarter', 'institution_count']].drop_duplicates().sort_values('quarter', ascending=False)
        
        return df.head(5)  # 取最近的 5 个季度
    except Exception as e:
        return pd.DataFrame()


def analyze_growth_rates(stock_df: pd.DataFrame) -> pd.DataFrame:
    """计算每个季度的增长率"""
    if len(stock_df) < 2:
        stock_df['增长率'] = 'N/A'
        return stock_df
    
    stock_df = stock_df.sort_values('quarter')
    
    # 计算环比增长率
    counts = stock_df['机构数'].values
    growth_rates = []
    
    for i in range(len(counts)):
        if i == 0:
            growth_rates.append('-')
        elif counts[i-1] == 0:
            growth_rates.append('∞' if counts[i] > 0 else '0')
        else:
            rate = ((counts[i] - counts[i-1]) / counts[i-1]) * 100
            growth_rates.append(f"{rate:.2f}%")
    
    stock_df['增长率'] = growth_rates
    return stock_df


def main():
    """主函数"""
    print("="*60)
    print("A 股机构持仓统计分析工具")
    print("="*60)
    
    # 创建输出目录
    output_dir = "/home/kaysen/桌面/project/projectB/output"
    os.makedirs(output_dir, exist_ok=True)
    
    # 获取股票列表
    stocks = get_stock_list()
    if stocks is None:
        return
    
    # 准备结果数据
    all_results = []
    total_stocks = len(stocks)
    
    print("\n开始采集数据...\n")
    
    for idx, row in stocks.iterrows():
        code = row['代码']
        name = row['名称']
        
        print(f"[{idx+1}/{total_stocks}] 处理 {code} {name}...", end=" ")
        
        # 获取机构持仓数据
        hold_data = get_institution_hold_data(code)
        
        if len(hold_data) > 0:
            # 添加股票基本信息
            record = {
                '股票代码': code,
                '股票名称': name,
                '最新机构数': hold_data.iloc[-1]['机构数'],
                '最早机构数': hold_data.iloc[0]['机构数']
            }
            
            # 添加各季度数据
            quarters = sorted(hold_data['公告日期'].unique())[:5][::-1]
            for q in quarters:
                quarter_data = hold_data[hold_data['公告日期'] == q].iloc[0]
                record[f'{q}_机构数'] = quarter_data['机构数']
                
                # 计算增长率
                if q != quarters[0]:  # 不是第一个季度
                    prev_q = quarters[quarters.index(q) + 1]
                    prev_count = hold_data[hold_data['公告日期'] == prev_q].iloc[0]['机构数']
                    curr_count = quarter_data['机构数']
                    
                    if prev_count == 0:
                        growth = "新进" if curr_count > 0 else "-"
                    else:
                        growth_rate = ((curr_count - prev_count) / prev_count) * 100
                        growth = f"{growth_rate:.2f}%"
                    record[f'{q}_环比增长率'] = growth
            
            all_results.append(record)
            print("✅")
        else:
            print("⚠️ (无数据)")
        
        # 每处理 50 只保存一次，防止中断丢失
        if (idx + 1) % 50 == 0:
            temp_df = pd.DataFrame(all_results)
            temp_file = os.path.join(output_dir, f"temp_{datetime.now().strftime('%H%M%S')}.xlsx")
            temp_df.to_excel(temp_file, index=False)
            print(f"\n💾 已临时保存：{temp_file}\n")
    
    # 生成最终报告
    if len(all_results) > 0:
        result_df = pd.DataFrame(all_results)
        
        # 按最新机构数排序
        result_df = result_df.sort_values('最新机构数', ascending=False)
        
        # 保存到 Excel
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = os.path.join(output_dir, f"机构持仓统计_{timestamp}.xlsx")
        
        with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
            result_df.to_excel(writer, sheet_name='全部股票', index=False)
            
            # 创建工作表汇总
            summary_df = result_df[['股票代码', '股票名称', '最新机构数']].head(100).copy()
            summary_df.to_excel(writer, sheet_name='Top100 机构持股', index=False)
        
        print("\n" + "="*60)
        print(f"✅ 数据采集完成！")
        print(f"📊 共处理 {len(all_results)} 只股票（有机构持仓数据）")
        print(f"📁 文件已保存：{output_file}")
        print("="*60)
    else:
        print("\n❌ 未能获取有效数据，请检查网络或 API 状态")


if __name__ == "__main__":
    main()
