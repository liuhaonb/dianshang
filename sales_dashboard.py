import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime

# 设置页面配置
st.set_page_config(
    page_title="电商销售数据可视化看板",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 设置中文字体支持
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

# 生成虚拟销售数据
def generate_sales_data():
    np.random.seed(42)
    
    # 商品品类
    categories = ['电子产品', '服装配饰', '家居用品', '食品饮料', '美妆护肤']
    
    # 年份范围
    years = [2023, 2024, 2025]
    
    # 月份
    months = range(1, 13)
    
    # 生成数据
    data = []
    for year in years:
        for month in months:
            for category in categories:
                # 根据品类和季节调整销量
                base_sales = {
                    '电子产品': 120,
                    '服装配饰': 200,
                    '家居用品': 150,
                    '食品饮料': 300,
                    '美妆护肤': 180
                }
                
                # 季节因素
                seasonal_factor = 1.0
                if category == '服装配饰':
                    if month in [1, 2, 11, 12]:  # 冬季
                        seasonal_factor = 1.5
                    elif month in [7, 8]:  # 夏季
                        seasonal_factor = 1.3
                
                if category == '美妆护肤':
                    if month in [11, 12]:  # 节日季
                        seasonal_factor = 1.4
                
                if category == '食品饮料':
                    if month in [1, 2]:  # 春节
                        seasonal_factor = 1.6
                    elif month in [5, 10]:  # 劳动节/国庆节
                        seasonal_factor = 1.3
                
                # 随机波动
                random_factor = np.random.normal(1, 0.2)
                
                # 计算销量和销售额
                quantity = int(base_sales[category] * seasonal_factor * random_factor)
                unit_price = {
                    '电子产品': np.random.uniform(800, 3000),
                    '服装配饰': np.random.uniform(50, 300),
                    '家居用品': np.random.uniform(100, 500),
                    '食品饮料': np.random.uniform(10, 100),
                    '美妆护肤': np.random.uniform(80, 500)
                }[category]
                
                sales_amount = round(quantity * unit_price, 2)
                
                data.append({
                    '年份': year,
                    '月份': month,
                    '商品品类': category,
                    '销量': quantity,
                    '单价': round(unit_price, 2),
                    '销售额': sales_amount,
                    '日期': datetime(year, month, 1)
                })
    
    return pd.DataFrame(data)

# 生成数据
sales_data = generate_sales_data()

# 侧边栏标题
st.sidebar.header("📊 数据筛选")

# 商品品类筛选
categories = ['全部'] + sorted(sales_data['商品品类'].unique().tolist())
selected_category = st.sidebar.selectbox(
    "选择商品品类",
    categories,
    index=0
)

# 年份筛选
years = ['全部'] + sorted(sales_data['年份'].unique().tolist(), reverse=True)
selected_year = st.sidebar.selectbox(
    "选择年份",
    years,
    index=0
)

# 应用筛选条件
filtered_data = sales_data.copy()

if selected_category != '全部':
    filtered_data = filtered_data[filtered_data['商品品类'] == selected_category]

if selected_year != '全部':
    filtered_data = filtered_data[filtered_data['年份'] == int(selected_year)]

# 主页面标题
st.title("📊 电商销售数据可视化看板")
st.markdown("---")

# 核心统计指标
st.subheader("🎯 核心统计指标")

# 计算统计指标
if not filtered_data.empty:
    total_sales = filtered_data['销售额'].sum()
    avg_quantity = round(filtered_data['销量'].mean(), 2)
    
    # 找出峰值月份
    monthly_sales = filtered_data.groupby(['年份', '月份'])['销售额'].sum().reset_index()
    peak_month_row = monthly_sales.loc[monthly_sales['销售额'].idxmax()]
    peak_month = f"{int(peak_month_row['年份'])}年{int(peak_month_row['月份'])}月"
    peak_sales = peak_month_row['销售额']
    
    # 展示统计指标
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="💰 总销售额",
            value=f"¥ {total_sales:,.2f}",
            delta=None
        )
    
    with col2:
        st.metric(
            label="📦 平均销量",
            value=f"{avg_quantity:.0f} 件",
            delta=None
        )
    
    with col3:
        st.metric(
            label="📈 峰值月份",
            value=peak_month,
            delta=None
        )
    
    with col4:
        st.metric(
            label="🏆 峰值销售额",
            value=f"¥ {peak_sales:,.2f}",
            delta=None
        )
else:
    st.warning("没有符合筛选条件的数据")

st.markdown("---")

# 图表部分
if not filtered_data.empty:
    # 准备数据
    # 按月份汇总
    monthly_summary = filtered_data.groupby(['年份', '月份']).agg({
        '销售额': 'sum',
        '销量': 'sum'
    }).reset_index()
    
    # 按商品品类汇总
    category_summary = filtered_data.groupby('商品品类').agg({
        '销售额': 'sum',
        '销量': 'sum'
    }).reset_index()
    
    # 创建图表布局
    chart_col1, chart_col2 = st.columns(2)
    
    # 折线图：销售额趋势
    with chart_col1:
        st.subheader("📈 销售额月度趋势")
        
        fig1, ax1 = plt.subplots(figsize=(10, 6))
        
        for year in monthly_summary['年份'].unique():
            year_data = monthly_summary[monthly_summary['年份'] == year]
            ax1.plot(
                year_data['月份'],
                year_data['销售额'],
                marker='o',
                linewidth=2,
                label=str(year)
            )
        
        ax1.set_xlabel('月份')
        ax1.set_ylabel('销售额 (¥)')
        ax1.set_title('月度销售额趋势')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        ax1.set_xticks(range(1, 13))
        ax1.set_xticklabels(['1月', '2月', '3月', '4月', '5月', '6月', '7月', '8月', '9月', '10月', '11月', '12月'])
        
        st.pyplot(fig1)
    
    # 柱状图：各品类销售对比
    with chart_col2:
        st.subheader("🏷️ 各品类销售对比")
        
        fig2, ax2 = plt.subplots(figsize=(10, 6))
        
        categories = category_summary['商品品类']
        x_pos = np.arange(len(categories))
        width = 0.35
        
        bars1 = ax2.bar(x_pos - width/2, category_summary['销售额'], width, label='销售额', alpha=0.8)
        ax2.set_ylabel('销售额 (¥)', color='tab:blue')
        ax2.tick_params(axis='y', labelcolor='tab:blue')
        
        ax3 = ax2.twinx()
        bars2 = ax3.bar(x_pos + width/2, category_summary['销量'], width, label='销量', alpha=0.6, color='tab:orange')
        ax3.set_ylabel('销量 (件)', color='tab:orange')
        ax3.tick_params(axis='y', labelcolor='tab:orange')
        
        ax2.set_xticks(x_pos)
        ax2.set_xticklabels(categories, rotation=45, ha='right')
        ax2.set_title('各品类销售对比')
        
        # 合并图例
        lines1, labels1 = ax2.get_legend_handles_labels()
        lines2, labels2 = ax3.get_legend_handles_labels()
        ax2.legend(lines1 + lines2, labels1 + labels2, loc='upper right')
        
        plt.tight_layout()
        st.pyplot(fig2)
    
    st.markdown("---")
    
    # 销量趋势折线图
    st.subheader("📦 销量月度趋势")
    
    fig3, ax4 = plt.subplots(figsize=(12, 6))
    
    for year in monthly_summary['年份'].unique():
        year_data = monthly_summary[monthly_summary['年份'] == year]
        ax4.plot(
            year_data['月份'],
            year_data['销量'],
            marker='s',
            linewidth=2,
            label=str(year)
        )
    
    ax4.set_xlabel('月份')
    ax4.set_ylabel('销量 (件)')
    ax4.set_title('月度销量趋势')
    ax4.legend()
    ax4.grid(True, alpha=0.3)
    ax4.set_xticks(range(1, 13))
    ax4.set_xticklabels(['1月', '2月', '3月', '4月', '5月', '6月', '7月', '8月', '9月', '10月', '11月', '12月'])
    
    st.pyplot(fig3)
    
    st.markdown("---")
    
    # 数据表格
    st.subheader("📋 筛选后的数据明细")
    
    # 准备数据用于展示
    display_data = filtered_data.copy()
    
    # 按日期倒序排列
    display_data = display_data.sort_values(by='日期', ascending=False)
    
    # 选择需要展示的列
    display_columns = ['年份', '月份', '商品品类', '销量', '单价', '销售额']
    
    # 配置列格式，使用Streamlit的货币格式化，保持数值类型以便正确排序
    st.dataframe(
        display_data[display_columns].reset_index(drop=True),
        use_container_width=True,
        height=400,
        column_config={
            "销售额": st.column_config.NumberColumn(
                "销售额",
                format="¥ %.2f",
            ),
            "单价": st.column_config.NumberColumn(
                "单价",
                format="¥ %.2f",
            ),
            "销量": st.column_config.NumberColumn(
                "销量",
                format="%d 件",
            )
        }
    )
    
    # 数据统计信息
    st.markdown(f"**数据记录数：** {len(filtered_data)} 条")
    st.markdown(f"**覆盖商品品类：** {len(filtered_data['商品品类'].unique())} 个")
    st.markdown(f"**覆盖时间范围：** {filtered_data['年份'].min()}年{filtered_data['月份'].min()}月 - {filtered_data['年份'].max()}年{filtered_data['月份'].max()}月")

else:
    st.error("没有符合筛选条件的数据，请调整筛选条件")

# 页脚
st.markdown("---")
st.markdown("📊 电商销售数据可视化看板 | 数据为模拟生成，仅供演示")
