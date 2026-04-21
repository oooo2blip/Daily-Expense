import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date
import os
import json

# ==================== 配置与常量 ====================
DATA_FILE = 'expenses.json'

# 默认消费类别
DEFAULT_CATEGORIES = [
    '餐饮美食', '交通出行', '购物消费', '娱乐休闲',
    '居住支出', '医疗健康', '教育学习', '其他支出'
]

# 默认支付方式
DEFAULT_PAYMENT_METHODS = ['微信支付', '支付宝', '现金', '银行卡', '信用卡', '其他']

# Pastel 色系（柔和色调）
PASTEL_COLORS = {
    '餐饮美食': '#FF9AA2',    # 浅红
    '交通出行': '#FFB7B2',    # 浅橙红
    '购物消费': '#FFDAC1',    # 浅橙
    '娱乐休闲': '#E2F0CB',    # 浅绿
    '居住支出': '#B5EAD7',    # 浅青绿
    '医疗健康': '#C7CEEA',    # 浅紫蓝
    '教育学习': '#D0F0C0',    # 浅黄绿
    '其他支出': '#F0E6D3'     # 浅黄
}

# 图表颜色序列
CHART_COLORS = list(PASTEL_COLORS.values())

# ==================== 数据管理 ====================
def load_data():
    """加载消费数据"""
    if not os.path.exists(DATA_FILE):
        return pd.DataFrame(columns=['id', '日期', '类别', '金额', '备注', '支付方式'])
    
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            if not data:
                return pd.DataFrame(columns=['id', '日期', '类别', '金额', '备注', '支付方式'])
            df = pd.DataFrame(data)
            # 确保金额是数值类型
            if '金额' in df.columns:
                df['金额'] = pd.to_numeric(df['金额'], errors='coerce')
            # 确保日期是日期类型
            if '日期' in df.columns:
                df['日期'] = pd.to_datetime(df['日期']).dt.date
            return df
    except:
        return pd.DataFrame(columns=['id', '日期', '类别', '金额', '备注', '支付方式'])

def save_data(df):
    """保存消费数据"""
    # 创建副本以避免修改原始 DataFrame
    df_save = df.copy()
    
    # 转换日期为字符串以便序列化
    if not df_save.empty and '日期' in df_save.columns:
        df_save['日期'] = df_save['日期'].apply(lambda x: x.isoformat() if hasattr(x, 'isoformat') else str(x))
    
    data = df_save.to_dict('records')
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def add_expense(date_val, category, amount, note, payment_method):
    """添加新消费记录"""
    df = load_data()
    new_id = 1 if df.empty else int(df['id'].max()) + 1
    
    new_record = {
        'id': new_id,
        '日期': date_val,
        '类别': category,
        '金额': amount,
        '备注': note,
        '支付方式': payment_method
    }
    
    df = pd.concat([df, pd.DataFrame([new_record])], ignore_index=True)
    save_data(df)
    return new_id

def update_expense(expense_id, date_val, category, amount, note, payment_method):
    """更新消费记录"""
    df = load_data()
    df.loc[df['id'] == expense_id, ['日期', '类别', '金额', '备注', '支付方式']] = \
        [date_val, category, amount, note, payment_method]
    save_data(df)

def delete_expense(expense_id):
    """删除消费记录"""
    df = load_data()
    df = df[df['id'] != expense_id]
    save_data(df)

# ==================== 自定义样式 ====================
def apply_custom_styles():
    """应用自定义 UI 样式"""
    st.markdown("""
    <style>
    /* 全局样式 */
    * {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Microsoft YaHei", "Segoe UI", sans-serif;
    }
    
    /* 主背景 */
    .stApp {
        background: linear-gradient(135deg, #f5f7fa 0%, #e4e8ec 100%);
    }
    
    /* 主容器 */
    .main .block-container {
        padding: 2rem 2rem 3rem 2rem;
        max-width: 1200px;
    }
    
    /* 侧边栏样式 - 毛玻璃效果 */
    .css-1d391kg, .css-1wrcr25 {
        background: rgba(255, 255, 255, 0.7) !important;
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border-right: 1px solid rgba(255, 255, 255, 0.3);
    }
    
    /* 卡片样式 - 毛玻璃效果 */
    div[data-testid="stMetric"], 
    div.stDataFrame,
    .element-container .stExpander {
        background: rgba(255, 255, 255, 0.85) !important;
        backdrop-filter: blur(15px);
        -webkit-backdrop-filter: blur(15px);
        border-radius: 20px !important;
        border: 1px solid rgba(255, 255, 255, 0.5) !important;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.06);
        padding: 1rem;
        margin-bottom: 1rem;
    }
    
    /* 展开器样式 */
    .stExpander {
        border-radius: 20px !important;
        overflow: hidden;
    }
    
    /* 按钮样式 */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 12px;
        border: none;
        padding: 0.6rem 1.5rem;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
    }
    
    /* 次要按钮 */
    .stButton.secondary > button {
        background: rgba(255, 255, 255, 0.9);
        color: #667eea;
        border: 1px solid rgba(102, 126, 234, 0.3);
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
    }
    
    /* 输入框样式 */
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stDateInput > div > div > input,
    .stSelectbox > div > div > select,
    .stMultiSelect > div > div > div {
        background: rgba(255, 255, 255, 0.9);
        border-radius: 12px;
        border: 1px solid rgba(0, 0, 0, 0.08);
        padding: 0.75rem 1rem;
        transition: all 0.3s ease;
    }
    
    .stTextInput > div > div > input:focus,
    .stNumberInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus,
    .stDateInput > div > div > input:focus,
    .stSelectbox > div > div > select:focus {
        border-color: rgba(102, 126, 234, 0.5);
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
    }
    
    /* 标题样式 */
    h1 {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-weight: 700;
        margin-bottom: 0.5rem;
    }
    
    h2, h3 {
        color: #2d3748;
        font-weight: 600;
    }
    
    /* 分段控制器样式（Tabs） */
    .stTabs [data-baseweb="tab-list"] {
        background: rgba(255, 255, 255, 0.8);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border-radius: 16px;
        padding: 0.5rem;
        gap: 0.5rem;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.5);
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 12px;
        padding: 0.75rem 1.5rem;
        font-weight: 600;
        transition: all 0.3s ease;
        color: #718096;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white !important;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
    }
    
    .stTabs [data-baseweb="tab-highlight"] {
        display: none;
    }
    
    /* 成功/警告/错误消息样式 */
    .stSuccess, .stInfo, .stWarning, .stError {
        border-radius: 16px;
        border: none;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05);
    }
    
    /* 图表容器 */
    .js-plotly-plot {
        border-radius: 20px !important;
        overflow: hidden;
    }
    
    /* 侧边栏标题 */
    .css-1lcbmhc .css-10trblm {
        color: #667eea;
    }
    
    /* 悬停效果 */
    div[data-testid="stMetric"]:hover,
    .stExpander:hover {
        transform: translateY(-2px);
        transition: transform 0.3s ease;
    }
    
    /* 数据表格样式 */
    .stDataFrame [data-testid="stDataFrameResizable"] {
        border-radius: 16px;
        overflow: hidden;
    }
    
    /* 减少主容器上边距 */
    .css-13sf2ik {
        padding-top: 2rem;
    }
    
    /* 隐藏默认的 Streamlit 菜单和页脚 */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    </style>
    """, unsafe_allow_html=True)

# ==================== 功能模块 ====================
def show_add_expense_form():
    """显示添加记录的表单（底部弹窗样式）"""
    
    # 使用 expander 模拟底部弹窗
    with st.expander("➕ 快速记账", expanded=False):
        col1, col2 = st.columns(2)
        
        with col1:
            date_val = st.date_input("日期", value=date.today(), key="add_date")
            category = st.selectbox("类别", options=DEFAULT_CATEGORIES, key="add_category")
            amount = st.number_input("金额 (元)", min_value=0.01, step=0.01, format="%.2f", key="add_amount")
        
        with col2:
            payment_method = st.selectbox("支付方式", options=DEFAULT_PAYMENT_METHODS, key="add_payment")
            note = st.text_input("备注 (可选)", key="add_note")
        
        if st.button("💾 保存记录", type="primary", key="save_expense_btn"):
            if amount <= 0:
                st.error("请输入有效的金额！")
            else:
                try:
                    add_expense(
                        date_val=date_val,
                        category=category,
                        amount=amount,
                        note=note,
                        payment_method=payment_method
                    )
                    st.success(f"✅ 记录已保存！{category}: ¥{amount:.2f}")
                    # 重置表单（通过重新运行）
                    st.rerun()
                except Exception as e:
                    st.error(f"保存失败：{str(e)}")

def show_overview(df):
    """显示消费概览"""
    if df.empty:
        st.info("📊 暂无消费数据，快来记录第一笔支出吧！")
        return
    
    # 计算统计数据
    total_amount = df['金额'].sum()
    count_records = len(df)
    
    # 获取本月数据
    today = date.today()
    this_month_start = date(today.year, today.month, 1)
    this_month_df = df[df['日期'] >= this_month_start]
    this_month_amount = this_month_df['金额'].sum() if not this_month_df.empty else 0
    
    # 获取本日数据
    today_df = df[df['日期'] == today]
    today_amount = today_df['金额'].sum() if not today_df.empty else 0
    
    # 显示统计卡片
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="📅 今日消费",
            value=f"¥{today_amount:.2f}",
            delta=f"{len(today_df)} 笔" if len(today_df) > 0 else None
        )
    
    with col2:
        st.metric(
            label="📆 本月消费",
            value=f"¥{this_month_amount:.2f}",
            delta=f"{len(this_month_df)} 笔" if len(this_month_df) > 0 else None
        )
    
    with col3:
        st.metric(
            label="💰 累计消费",
            value=f"¥{total_amount:.2f}",
            delta=f"{count_records} 笔"
        )
    
    with col4:
        avg_per_day = total_amount / len(df['日期'].unique()) if len(df['日期'].unique()) > 0 else 0
        st.metric(
            label="📈 日均消费",
            value=f"¥{avg_per_day:.2f}"
        )
    
    # 最近消费记录
    st.subheader("📝 最近消费记录")
    
    # 按日期排序，取最近10条
    recent_df = df.sort_values('日期', ascending=False).head(10)
    
    # 格式化显示
    display_df = recent_df[['日期', '类别', '金额', '支付方式', '备注']].copy()
    display_df['金额'] = display_df['金额'].apply(lambda x: f"¥{x:.2f}")
    
    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "日期": st.column_config.DateColumn("日期", format="YYYY-MM-DD"),
            "金额": st.column_config.TextColumn("金额"),
        }
    )

def show_trend_analysis(df):
    """显示趋势分析"""
    if df.empty:
        st.info("📊 暂无消费数据，无法进行趋势分析")
        return
    
    # 创建副本以避免修改原始 DataFrame 的日期类型
    df_analysis = df.copy()
    
    # 按日期聚合
    df_analysis['日期'] = pd.to_datetime(df_analysis['日期'])
    daily_df = df_analysis.groupby('日期')['金额'].sum().reset_index()
    daily_df.columns = ['日期', '消费金额']
    
    # 按周聚合
    df_analysis['周'] = df_analysis['日期'].dt.isocalendar().week
    df_analysis['年'] = df_analysis['日期'].dt.year
    weekly_df = df_analysis.groupby(['年', '周'])['金额'].sum().reset_index()
    weekly_df['周标识'] = weekly_df['年'].astype(str) + '-W' + weekly_df['周'].astype(str)
    
    # 按月聚合
    df_analysis['月份'] = df_analysis['日期'].dt.to_period('M')
    monthly_df = df_analysis.groupby('月份')['金额'].sum().reset_index()
    monthly_df['月份'] = monthly_df['月份'].astype(str)
    
    # 图表选项
    chart_type = st.radio(
        "选择时间粒度",
        ["按日", "按周", "按月"],
        horizontal=True
    )
    
    # 根据选择显示不同图表
    if chart_type == "按日":
        if len(daily_df) > 0:
            fig = px.line(
                daily_df,
                x='日期',
                y='消费金额',
                markers=True,
                color_discrete_sequence=['#667eea'],
                title='每日消费趋势'
            )
            fig.update_layout(
                plot_bgcolor='rgba(255,255,255,0.8)',
                paper_bgcolor='rgba(0,0,0,0)',
                title_x=0.5,
                title_font_size=18,
                xaxis_title="日期",
                yaxis_title="消费金额 (元)",
                showlegend=False
            )
            fig.update_traces(
                line=dict(width=3),
                marker=dict(size=10, line=dict(width=2, color='white'))
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("数据不足，无法显示按日趋势")
    
    elif chart_type == "按周":
        if len(weekly_df) > 0:
            fig = px.bar(
                weekly_df,
                x='周标识',
                y='金额',
                color_discrete_sequence=['#764ba2'],
                title='每周消费统计'
            )
            fig.update_layout(
                plot_bgcolor='rgba(255,255,255,0.8)',
                paper_bgcolor='rgba(0,0,0,0)',
                title_x=0.5,
                title_font_size=18,
                xaxis_title="周",
                yaxis_title="消费金额 (元)",
                showlegend=False
            )
            fig.update_traces(
                textposition='outside',
                texttemplate='¥%{y:.0f}',
                marker_line_color='white',
                marker_line_width=1.5
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("数据不足，无法显示按周趋势")
    
    else:  # 按月
        if len(monthly_df) > 0:
            fig = px.bar(
                monthly_df,
                x='月份',
                y='金额',
                color_discrete_sequence=['#667eea'],
                title='每月消费统计'
            )
            fig.update_layout(
                plot_bgcolor='rgba(255,255,255,0.8)',
                paper_bgcolor='rgba(0,0,0,0)',
                title_x=0.5,
                title_font_size=18,
                xaxis_title="月份",
                yaxis_title="消费金额 (元)",
                showlegend=False
            )
            fig.update_traces(
                textposition='outside',
                texttemplate='¥%{y:.0f}',
                marker_line_color='white',
                marker_line_width=1.5
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("数据不足，无法显示按月趋势")

def show_structure_analysis(df):
    """显示结构分析"""
    if df.empty:
        st.info("📊 暂无消费数据，无法进行结构分析")
        return
    
    # 按类别统计
    category_df = df.groupby('类别')['金额'].agg(['sum', 'count']).reset_index()
    category_df.columns = ['类别', '总金额', '消费次数']
    category_df = category_df.sort_values('总金额', ascending=False)
    
    # 按支付方式统计
    payment_df = df.groupby('支付方式')['金额'].agg(['sum', 'count']).reset_index()
    payment_df.columns = ['支付方式', '总金额', '消费次数']
    
    # 创建两列布局
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("📦 类别分布")
        
        # 饼图
        fig_pie = px.pie(
            category_df,
            values='总金额',
            names='类别',
            color='类别',
            color_discrete_map=PASTEL_COLORS,
            title='消费类别占比',
            hole=0.4
        )
        fig_pie.update_layout(
            plot_bgcolor='rgba(255,255,255,0.8)',
            paper_bgcolor='rgba(0,0,0,0)',
            title_x=0.5,
            title_font_size=16,
            legend_title="类别",
            legend=dict(orientation="h", yanchor="bottom", y=-0.3)
        )
        fig_pie.update_traces(
            textposition='inside',
            textinfo='percent+label',
            textfont_size=12,
            marker=dict(line=dict(color='white', width=2))
        )
        st.plotly_chart(fig_pie, use_container_width=True)
        
        # 类别排名表格
        st.markdown("**类别消费排名**")
        category_display = category_df.copy()
        category_display['总金额'] = category_display['总金额'].apply(lambda x: f"¥{x:.2f}")
        category_display = category_display[['类别', '总金额', '消费次数']]
        category_display = category_display.reset_index(drop=True)
        category_display.index = category_display.index + 1
        st.dataframe(
            category_display,
            use_container_width=True,
            column_config={
                "类别": st.column_config.TextColumn("类别"),
                "总金额": st.column_config.TextColumn("消费金额"),
                "消费次数": st.column_config.NumberColumn("消费次数", format="%d 次")
            }
        )
    
    with col2:
        st.subheader("💳 支付方式分布")
        
        # 支付方式柱状图
        fig_payment = px.bar(
            payment_df,
            x='支付方式',
            y='总金额',
            color='支付方式',
            color_discrete_sequence=CHART_COLORS,
            title='支付方式统计'
        )
        fig_payment.update_layout(
            plot_bgcolor='rgba(255,255,255,0.8)',
            paper_bgcolor='rgba(0,0,0,0)',
            title_x=0.5,
            title_font_size=16,
            xaxis_title="支付方式",
            yaxis_title="消费金额 (元)",
            showlegend=False
        )
        fig_payment.update_traces(
            textposition='outside',
            texttemplate='¥%{y:.0f}',
            marker_line_color='white',
            marker_line_width=1.5
        )
        st.plotly_chart(fig_payment, use_container_width=True)
        
        # 支付方式表格
        st.markdown("**支付方式详情**")
        payment_display = payment_df.copy()
        payment_display['总金额'] = payment_display['总金额'].apply(lambda x: f"¥{x:.2f}")
        payment_display = payment_display[['支付方式', '总金额', '消费次数']]
        payment_display = payment_display.reset_index(drop=True)
        payment_display.index = payment_display.index + 1
        st.dataframe(
            payment_display,
            use_container_width=True,
            column_config={
                "支付方式": st.column_config.TextColumn("支付方式"),
                "总金额": st.column_config.TextColumn("消费金额"),
                "消费次数": st.column_config.NumberColumn("消费次数", format="%d 次")
            }
        )

def show_detail_management(df):
    """显示明细管理"""
    if df.empty:
        st.info("📝 暂无消费记录")
        return
    
    # 筛选器
    st.subheader("🔍 筛选条件")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # 类别筛选
        all_categories = ['全部'] + list(df['类别'].unique())
        category_filter = st.selectbox("选择类别", options=all_categories)
    
    with col2:
        # 支付方式筛选
        all_payments = ['全部'] + list(df['支付方式'].unique())
        payment_filter = st.selectbox("选择支付方式", options=all_payments)
    
    with col3:
        # 日期范围筛选
        min_date = df['日期'].min()
        max_date = df['日期'].max()
        date_range = st.date_input(
            "日期范围",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date
        )
    
    # 应用筛选
    filtered_df = df.copy()
    
    if category_filter != '全部':
        filtered_df = filtered_df[filtered_df['类别'] == category_filter]
    
    if payment_filter != '全部':
        filtered_df = filtered_df[filtered_df['支付方式'] == payment_filter]
    
    if len(date_range) == 2:
        start_date, end_date = date_range
        filtered_df = filtered_df[
            (filtered_df['日期'] >= start_date) &
            (filtered_df['日期'] <= end_date)
        ]
    
    # 显示统计
    if not filtered_df.empty:
        filtered_amount = filtered_df['金额'].sum()
        st.success(f"📊 共 {len(filtered_df)} 条记录，合计：¥{filtered_amount:.2f}")
    else:
        st.warning("没有符合条件的记录")
        return
    
    # 按日期排序
    filtered_df = filtered_df.sort_values('日期', ascending=False)
    
    # 显示详细表格（可编辑和删除）
    st.subheader("📋 消费记录列表")
    
    # 格式化显示
    display_df = filtered_df[['id', '日期', '类别', '金额', '支付方式', '备注']].copy()
    display_df['金额'] = display_df['金额'].apply(lambda x: f"¥{x:.2f}")
    display_df['操作'] = '查看'
    
    st.dataframe(
        display_df[['日期', '类别', '金额', '支付方式', '备注']],
        use_container_width=True,
        hide_index=True,
        column_config={
            "日期": st.column_config.DateColumn("日期", format="YYYY-MM-DD"),
            "金额": st.column_config.TextColumn("金额"),
            "类别": st.column_config.TextColumn("类别"),
            "支付方式": st.column_config.TextColumn("支付方式"),
            "备注": st.column_config.TextColumn("备注")
        }
    )
    
    # 编辑/删除功能
    st.subheader("✏️ 编辑/删除记录")
    
    # 选择要操作的记录
    record_options = [
        f"[{row['id']}] {row['日期']} - {row['类别']}: ¥{row['金额']:.2f}"
        for _, row in filtered_df.iterrows()
    ]
    
    if record_options:
        selected_option = st.selectbox("选择要操作的记录", options=record_options)
        
        if selected_option:
            # 提取记录ID
            record_id = int(selected_option.split(']')[0][1:])
            
            # 获取原始数据
            original_record = df[df['id'] == record_id].iloc[0]
            
            # 显示编辑表单
            with st.form(f"edit_form_{record_id}"):
                col1, col2 = st.columns(2)
                
                with col1:
                    edit_date = st.date_input("日期", value=original_record['日期'], key=f"edit_date_{record_id}")
                    edit_category = st.selectbox(
                        "类别",
                        options=DEFAULT_CATEGORIES,
                        index=DEFAULT_CATEGORIES.index(original_record['类别']) if original_record['类别'] in DEFAULT_CATEGORIES else 0,
                        key=f"edit_category_{record_id}"
                    )
                    edit_amount = st.number_input(
                        "金额",
                        min_value=0.01,
                        value=float(original_record['金额']),
                        step=0.01,
                        format="%.2f",
                        key=f"edit_amount_{record_id}"
                    )
                
                with col2:
                    edit_payment = st.selectbox(
                        "支付方式",
                        options=DEFAULT_PAYMENT_METHODS,
                        index=DEFAULT_PAYMENT_METHODS.index(original_record['支付方式']) if original_record['支付方式'] in DEFAULT_PAYMENT_METHODS else 0,
                        key=f"edit_payment_{record_id}"
                    )
                    edit_note = st.text_input(
                        "备注",
                        value=str(original_record['备注']) if pd.notna(original_record['备注']) else "",
                        key=f"edit_note_{record_id}"
                    )
                
                col_update, col_delete = st.columns(2)
                
                with col_update:
                    update_submitted = st.form_submit_button("💾 更新记录")
                
                with col_delete:
                    delete_submitted = st.form_submit_button("🗑️ 删除记录")
            
            if update_submitted:
                try:
                    update_expense(
                        expense_id=record_id,
                        date_val=edit_date,
                        category=edit_category,
                        amount=edit_amount,
                        note=edit_note,
                        payment_method=edit_payment
                    )
                    st.success("✅ 记录已更新！")
                    st.rerun()
                except Exception as e:
                    st.error(f"更新失败：{str(e)}")
            
            if delete_submitted:
                try:
                    delete_expense(record_id)
                    st.success("✅ 记录已删除！")
                    st.rerun()
                except Exception as e:
                    st.error(f"删除失败：{str(e)}")

# ==================== 主应用 ====================
def main():
    # 设置页面配置
    st.set_page_config(
        page_title="每日消费记录",
        page_icon="💰",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # 应用自定义样式
    apply_custom_styles()
    
    # 侧边栏
    with st.sidebar:
        st.title("💰 每日消费记录")
        st.markdown("---")
        
        # 显示一些统计信息
        df = load_data()
        
        if not df.empty:
            total = df['金额'].sum()
            count = len(df)
            st.metric("累计消费", f"¥{total:.2f}", f"{count} 笔记录")
        else:
            st.info("暂无数据")
        
        st.markdown("---")
        st.markdown("### 📊 功能导航")
        st.markdown("- 📝 快速记账")
        st.markdown("- 📈 消费概览")
        st.markdown("- 📉 趋势分析")
        st.markdown("- 📊 结构分析")
        st.markdown("- 📋 明细管理")
        
        st.markdown("---")
        st.markdown("© 2026 每日消费记录")
    
    # 主内容区
    st.title("📊 消费数据分析仪表板")
    st.markdown("---")
    
    # 快速记账（底部弹窗样式）
    show_add_expense_form()
    
    st.markdown("---")
    
    # 创建分段控制器（Tabs）
    tab_overview, tab_trend, tab_structure, tab_detail = st.tabs([
        "📈 消费概览",
        "📉 趋势分析",
        "📊 结构分析",
        "📋 明细管理"
    ])
    
    # 加载数据
    df = load_data()
    
    with tab_overview:
        st.header("📈 消费概览")
        show_overview(df)
    
    with tab_trend:
        st.header("📉 趋势分析")
        show_trend_analysis(df)
    
    with tab_structure:
        st.header("📊 结构分析")
        show_structure_analysis(df)
    
    with tab_detail:
        st.header("📋 明细管理")
        show_detail_management(df)

if __name__ == "__main__":
    main()
