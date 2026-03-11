# A 股机构持仓统计分析工具

## 功能说明

自动获取 A 股所有股票最近 5 个季度的机构持仓数量，并生成包含环比增长率的 Excel 报表。

## 项目结构

```
projectB/
├── main.py          # 主程序
├── requirements.txt # Python 依赖包
├── run.sh          # 快速启动脚本
├── README.md       # 说明文档
└── output/         # 生成的 Excel 文件目录
```

## 使用方法

### 方式一：使用启动脚本（推荐）

```bash
cd /home/kaysen/桌面/project/projectB
./run.sh
```

### 方式二：手动安装依赖后运行

```bash
# 安装依赖
pip install akshare pandas openpyxl numpy

# 运行程序
python3 main.py
```

## 输出文件

程序会在 `output/` 目录下生成 Excel 文件，文件名格式：
```
机构持仓统计_YYYYMMDD_HHMMSS.xlsx
```

Excel 包含两个工作表：
1. **全部股票** - 所有有机构持仓数据的股票完整信息
2. **Top100 机构持股** - 最新机构数最多的前 100 只股票

## Excel 数据列

| 列名 | 说明 |
|------|------|
| 股票代码 | 股票代码 |
| 股票名称 | 股票名称 |
| 最新机构数 | 最近一个季度的机构持仓数量 |
| 最早机构数 | 5 个季度前最早的机构持仓数量 |
| YYYY-QX_机构数 | 各季度的机构持仓数量 |
| YYYY-QX_环比增长率 | 相比上一季度的增长率百分比 |

## 注意事项

1. **首次运行需要安装 Python 依赖包**
2. **数据采集需要一定时间**（几百到几千只股票）
3. **程序每处理 50 只股票会自动保存临时文件**，防止中断丢失
4. **确保网络连接正常**（需要从 AKShare API 获取数据）

## 数据来源

使用 [AKShare](https://akshare.akfamily.xyz/) 开源金融数据接口库

---

祝你投资顺利！📈
