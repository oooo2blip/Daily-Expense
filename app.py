import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date
import os
import json
import uuid

# ==================== 配置与常量 ====================
DATA_DIR = 'data'
LEDGERS_FILE = os.path.join(DATA_DIR, 'ledgers.json')
DEFAULT_LEDGER_ID = 'default'

# 确保数据目录存在
def init_data_directory():
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)

# 获取账本数据文件路径
def get_ledger_data_file(ledger_id):
    return os.path.join(DATA_DIR, f'ledger_{ledger_id}.json')

# 获取账本预算文件路径
def get_ledger_budget_file(ledger_id):
    return os.path.join(DATA_DIR, f'budget_{ledger_id}.json')

# 默认消费类别
DEFAULT_CATEGORIES = [
    '餐饮美食', '交通出行', '购物消费', '娱乐休闲',
    '居住支出', '医疗健康', '教育学习', '其他支出'
]

# 默认支付方式
DEFAULT_PAYMENT_METHODS = ['微信支付', '支付宝', '现金', '银行卡', '信用卡', '其他']

# 默认预算
DEFAULT_MONTHLY_BUDGET = 3000.0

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

# 进度条颜色
PROGRESS_COLORS = {
    'safe': '#667eea',      # 安全 - 紫色
    'warning': '#FFB7B2',   # 警告 - 浅橙红
    'danger': '#FF6B6B'     # 危险 - 红色
}

# ==================== 账本管理 ====================
def load_ledgers():
    """加载账本列表"""
    init_data_directory()
    
    if not os.path.exists(LEDGERS_FILE):
        # 创建默认账本
        default_ledgers = [{
            'id': DEFAULT_LEDGER_ID,
            'name': '默认账本',
            'created_at': datetime.now().isoformat(),
            'is_default': True
        }]
        save_ledgers(default_ledgers)
        return default_ledgers
    
    try:
        with open(LEDGERS_FILE, 'r', encoding='utf-8') as f:
            ledgers = json.load(f)
            # 确保默认账本存在
            if not any(l['id'] == DEFAULT_LEDGER_ID for l in ledgers):
                default_ledger = {
                    'id': DEFAULT_LEDGER_ID,
                    'name': '默认账本',
                    'created_at': datetime.now().isoformat(),
                    'is_default': True
                }
                ledgers.insert(0, default_ledger)
                save_ledgers(ledgers)
            return ledgers
    except:
        default_ledgers = [{
            'id': DEFAULT_LEDGER_ID,
            'name': '默认账本',
            'created_at': datetime.now().isoformat(),
            'is_default': True
        }]
        save_ledgers(default_ledgers)
        return default_ledgers

def save_ledgers(ledgers):
    """保存账本列表"""
    init_data_directory()
    with open(LEDGERS_FILE, 'w', encoding='utf-8') as f:
        json.dump(ledgers, f, ensure_ascii=False, indent=2)

def create_ledger(name):
    """创建新账本"""
    ledgers = load_ledgers()
    new_ledger_id = str(uuid.uuid4())[:8]
    
    # 检查名称是否已存在
    if any(l['name'] == name for l in ledgers):
        return None, "账本名称已存在"
    
    new_ledger = {
        'id': new_ledger_id,
        'name': name,
        'created_at': datetime.now().isoformat(),
        'is_default': False
    }
    
    ledgers.append(new_ledger)
    save_ledgers(ledgers)
    
    # 创建空的数据文件
    empty_df = pd.DataFrame(columns=['id', '日期', '类别', '金额', '备注', '支付方式'])
    save_data(empty_df, new_ledger_id)
    
    return new_ledger, None

def delete_ledger(ledger_id):
    """删除账本"""
    if ledger_id == DEFAULT_LEDGER_ID:
        return False, "默认账本不可删除"
    
    ledgers = load_ledgers()
    
    # 查找要删除的账本
    ledger_to_delete = next((l for l in ledgers if l['id'] == ledger_id), None)
    if not ledger_to_delete:
        return False, "账本不存在"
    
    # 从列表中移除
    ledgers = [l for l in ledgers if l['id'] != ledger_id]
    save_ledgers(ledgers)
    
    # 删除数据文件
    data_file = get_ledger_data_file(ledger_id)
    budget_file = get_ledger_budget_file(ledger_id)
    
    if os.path.exists(data_file):
        os.remove(data_file)
    if os.path.exists(budget_file):
        os.remove(budget_file)
    
    return True, None

def import_ledger_from_csv(csv_file, name):
    """从CSV导入账本"""
    ledgers = load_ledgers()
    
    # 检查名称是否已存在
    if any(l['name'] == name for l in ledgers):
        return None, "账本名称已存在"
    
    try:
        # 读取CSV文件
        df = pd.read_csv(csv_file)
        
        # 验证必要的列
        required_columns = ['日期', '类别', '金额']
        for col in required_columns:
            if col not in df.columns:
                return None, f"CSV文件缺少必要列: {col}"
        
        # 添加缺失的列
        if 'id' not in df.columns:
            df['id'] = range(1, len(df) + 1)
        if '备注' not in df.columns:
            df['备注'] = ''
        if '支付方式' not in df.columns:
            df['支付方式'] = '其他'
        
        # 创建新账本
        new_ledger_id = str(uuid.uuid4())[:8]
        new_ledger = {
            'id': new_ledger_id,
            'name': name,
            'created_at': datetime.now().isoformat(),
            'is_default': False
        }
        
        ledgers.append(new_ledger)
        save_ledgers(ledgers)
        
        # 保存数据
        save_data(df, new_ledger_id)
        
        return new_ledger, None
    except Exception as e:
        return None, f"导入失败: {str(e)}"

def get_current_ledger():
    """获取当前选中的账本"""
    if 'current_ledger_id' not in st.session_state:
        st.session_state.current_ledger_id = DEFAULT_LEDGER_ID
    
    ledgers = load_ledgers()
    current_ledger = next((l for l in ledgers if l['id'] == st.session_state.current_ledger_id), None)
    
    # 如果当前账本不存在，使用默认账本
    if not current_ledger:
        current_ledger = next((l for l in ledgers if l['id'] == DEFAULT_LEDGER_ID), ledgers[0])
        st.session_state.current_ledger_id = current_ledger['id']
    
    return current_ledger

def set_current_ledger(ledger_id):
    """设置当前选中的账本"""
    st.session_state.current_ledger_id = ledger_id

# ==================== 数据管理 ====================
def load_data(ledger_id=None):
    """加载消费数据"""
    if ledger_id is None:
        ledger_id = get_current_ledger()['id']
    
    data_file = get_ledger_data_file(ledger_id)
    
    if not os.path.exists(data_file):
        return pd.DataFrame(columns=['id', '日期', '类别', '金额', '备注', '支付方式'])
    
    try:
        with open(data_file, 'r', encoding='utf-8') as f:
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

def save_data(df, ledger_id=None):
    """保存消费数据"""
    if ledger_id is None:
        ledger_id = get_current_ledger()['id']
    
    # 创建副本以避免修改原始 DataFrame
    df_save = df.copy()
    
    # 转换日期为字符串以便序列化
    if not df_save.empty and '日期' in df_save.columns:
        df_save['日期'] = df_save['日期'].apply(lambda x: x.isoformat() if hasattr(x, 'isoformat') else str(x))
    
    data_file = get_ledger_data_file(ledger_id)
    data = df_save.to_dict('records')
    
    with open(data_file, 'w', encoding='utf-8') as f:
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

def load_budget(ledger_id=None):
    """加载月度预算设置"""
    if ledger_id is None:
        ledger_id = get_current_ledger()['id']
    
    budget_file = get_ledger_budget_file(ledger_id)
    
    if not os.path.exists(budget_file):
        return DEFAULT_MONTHLY_BUDGET
    
    try:
        with open(budget_file, 'r', encoding='utf-8') as f:
            budget_data = json.load(f)
            return budget_data.get('monthly_budget', DEFAULT_MONTHLY_BUDGET)
    except:
        return DEFAULT_MONTHLY_BUDGET

def save_budget(monthly_budget, ledger_id=None):
    """保存月度预算设置"""
    if ledger_id is None:
        ledger_id = get_current_ledger()['id']
    
    budget_data = {
        'monthly_budget': monthly_budget,
        'last_updated': date.today().isoformat()
    }
    
    budget_file = get_ledger_budget_file(ledger_id)
    
    with open(budget_file, 'w', encoding='utf-8') as f:
        json.dump(budget_data, f, ensure_ascii=False, indent=2)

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
    
    /* 预算进度条样式 */
    .budget-progress-container {
        background: rgba(255, 255, 255, 0.85);
        backdrop-filter: blur(15px);
        -webkit-backdrop-filter: blur(15px);
        border-radius: 20px;
        border: 1px solid rgba(255, 255, 255, 0.5);
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.06);
        padding: 1.5rem;
        margin-bottom: 1rem;
    }
    
    .progress-bar-wrapper {
        background: rgba(0, 0, 0, 0.05);
        border-radius: 15px;
        height: 24px;
        overflow: hidden;
        position: relative;
    }
    
    .progress-bar {
        height: 100%;
        border-radius: 15px;
        transition: width 0.5s ease, background 0.3s ease;
        position: relative;
    }
    
    .progress-bar::after {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: linear-gradient(90deg, transparent 0%, rgba(255,255,255,0.3) 50%, transparent 100%);
        animation: shimmer 2s infinite;
    }
    
    @keyframes shimmer {
        0% { transform: translateX(-100%); }
        100% { transform: translateX(100%); }
    }
    
    .progress-text {
        font-weight: 600;
        margin-top: 0.75rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    
    .progress-percentage {
        font-size: 1.2rem;
        font-weight: 700;
    }
    
    .overbudget-warning {
        background: rgba(255, 107, 107, 0.15);
        border: 2px solid #FF6B6B;
        border-radius: 15px;
        padding: 1rem;
        margin-top: 1rem;
        text-align: center;
        animation: pulse 2s infinite;
    }
    
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.7; }
    }
    
    /* 日历视图样式 */
    .calendar-container {
        background: rgba(255, 255, 255, 0.85);
        backdrop-filter: blur(15px);
        -webkit-backdrop-filter: blur(15px);
        border-radius: 20px;
        border: 1px solid rgba(255, 255, 255, 0.5);
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.06);
        padding: 1.5rem;
        margin-bottom: 1rem;
    }
    
    .calendar-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 1.5rem;
    }
    
    .calendar-title {
        font-size: 1.5rem;
        font-weight: 700;
        color: #2d3748;
    }
    
    .calendar-nav-btn {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 0.5rem 1rem;
        font-weight: 600;
        cursor: pointer;
        transition: all 0.3s ease;
    }
    
    .calendar-nav-btn:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
    }
    
    </style>
    """, unsafe_allow_html=True)

# ==================== 功能模块 ====================
def show_budget_progress(df):
    """显示预算进度条"""
    # 加载预算设置
    monthly_budget = load_budget()
    
    # 获取本月数据
    today = date.today()
    this_month_start = date(today.year, today.month, 1)
    this_month_df = df[df['日期'] >= this_month_start]
    this_month_amount = this_month_df['金额'].sum() if not this_month_df.empty else 0
    
    # 计算百分比
    percentage = (this_month_amount / monthly_budget) * 100 if monthly_budget > 0 else 0
    
    # 确定颜色
    if percentage <= 70:
        color = PROGRESS_COLORS['safe']
        color_label = 'safe'
    elif percentage <= 90:
        color = PROGRESS_COLORS['warning']
        color_label = 'warning'
    else:
        color = PROGRESS_COLORS['danger']
        color_label = 'danger'
    
    # 限制显示的百分比最大为100%（超支时进度条填满）
    display_percentage = min(percentage, 100)
    
    # 显示进度条容器
    st.markdown(f"""
    <div class="budget-progress-container">
        <h3 style="margin: 0 0 1rem 0; color: #2d3748;">📊 本月预算进度</h3>
        <div class="progress-bar-wrapper">
            <div class="progress-bar" style="width: {display_percentage}%; background: {color};"></div>
        </div>
        <div class="progress-text">
            <div>
                <span style="color: #4a5568;">已用: </span>
                <span style="color: {color}; font-weight: 700;">¥{this_month_amount:.2f}</span>
            </div>
            <div class="progress-percentage" style="color: {color};">
                {percentage:.1f}%
            </div>
            <div>
                <span style="color: #4a5568;">预算: </span>
                <span style="color: #667eea; font-weight: 700;">¥{monthly_budget:.2f}</span>
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    # 超支警告
    if percentage > 100:
        overage = this_month_amount - monthly_budget
        st.markdown(f"""
        <div class="overbudget-warning">
            <div style="font-size: 1.1rem; font-weight: 700; color: #FF6B6B;">
                ⚠️ 预算超支！
            </div>
            <div style="margin-top: 0.5rem; color: #FF6B6B;">
                超支金额: ¥{overage:.2f}
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    return monthly_budget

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
    
    # 显示预算进度条
    show_budget_progress(df)
    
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

def show_calendar_view(df):
    """显示日历视图"""
    # 初始化会话状态中的当前日期
    if 'calendar_current_date' not in st.session_state:
        st.session_state.calendar_current_date = date.today()
    
    current_date = st.session_state.calendar_current_date
    current_year = current_date.year
    current_month = current_date.month
    
    # 定义当月开始和结束日期 - 移到最开始确保变量有定义
    month_start = date(current_year, current_month, 1)
    if current_month == 12:
        month_end = date(current_year + 1, 1, 1)
    else:
        month_end = date(current_year, current_month + 1, 1)
    
    # 月份导航
    st.markdown(f"""
    <div class="calendar-container">
        <div class="calendar-header">
            <button class="calendar-nav-btn" onclick="window.location.reload()">&larr; 上月</button>
            <div class="calendar-title">{current_year}年{current_month}月</div>
            <button class="calendar-nav-btn" onclick="window.location.reload()">下月 &rarr;</button>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # 使用Streamlit的按钮进行月份导航
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col1:
        if st.button("◀ 上月", use_container_width=True):
            # 计算上月
            if current_month == 1:
                st.session_state.calendar_current_date = date(current_year - 1, 12, 1)
            else:
                st.session_state.calendar_current_date = date(current_year, current_month - 1, 1)
            st.rerun()
    
    with col2:
        st.markdown(f"<h3 style='text-align: center; color: #2d3748;'>{current_year}年{current_month}月</h3>", unsafe_allow_html=True)
    
    with col3:
        if st.button("下月 ▶", use_container_width=True):
            # 计算下月
            if current_month == 12:
                st.session_state.calendar_current_date = date(current_year + 1, 1, 1)
            else:
                st.session_state.calendar_current_date = date(current_year, current_month + 1, 1)
            st.rerun()
    
    # 按日期聚合数据
    daily_stats = pd.DataFrame()
    df_analysis = pd.DataFrame()
    
    if not df.empty:
        df_analysis = df.copy()
        df_analysis['日期'] = pd.to_datetime(df_analysis['日期'])
        
        # 按日期聚合
        daily_stats = df_analysis.groupby('日期').agg({
            '金额': 'sum',
            'id': 'count'
        }).reset_index()
        
        daily_stats.columns = ['日期', '消费金额', '消费笔数']
        daily_stats['日期'] = daily_stats['日期'].dt.date
    
    # 创建日历数据
    # 获取当月第一天是星期几（0=周一，6=周日）
    first_day = date(current_year, current_month, 1)
    first_day_weekday = first_day.weekday()  # 0=周一
    
    # 获取当月天数
    if current_month == 12:
        next_month = date(current_year + 1, 1, 1)
    else:
        next_month = date(current_year, current_month + 1, 1)
    days_in_month = (next_month - first_day).days
    
    # 准备日历数据
    calendar_data = []
    week = []
    
    # 填充月初的空白
    for i in range(first_day_weekday):
        week.append(None)
    
    # 填充日期 - 确保显示整个月份的所有日期
    for day in range(1, days_in_month + 1):
        current_date_obj = date(current_year, current_month, day)
        
        # 查找该日期的消费数据
        if not daily_stats.empty:
            day_data = daily_stats[daily_stats['日期'] == current_date_obj]
            
            if not day_data.empty:
                amount = day_data.iloc[0]['消费金额']
                count = day_data.iloc[0]['消费笔数']
                week.append({
                    'date': current_date_obj,
                    'amount': amount,
                    'count': count,
                    'day': day
                })
            else:
                # 无消费数据的日期
                week.append({
                    'date': current_date_obj,
                    'amount': 0,
                    'count': 0,
                    'day': day
                })
        else:
            # 无任何消费数据时，显示所有日期
            week.append({
                'date': current_date_obj,
                'amount': 0,
                'count': 0,
                'day': day
            })
        
        # 每周日结束后换行
        if len(week) == 7:
            calendar_data.append(week)
            week = []
    
    # 填充最后一周
    if week:
        while len(week) < 7:
            week.append(None)
        calendar_data.append(week)
    
    # 计算颜色范围
    all_amounts = [d['amount'] for week in calendar_data for d in week if d is not None and d['amount'] > 0]
    
    if all_amounts:
        max_amount = max(all_amounts)
        min_amount = min(all_amounts)
    else:
        max_amount = 1
        min_amount = 0
    
    # 显示星期标题
    st.markdown("<div style='margin-top: 1rem;'></div>", unsafe_allow_html=True)
    
    # 创建星期标题
    week_days = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
    header_cols = st.columns(7)
    
    for i, day_name in enumerate(week_days):
        with header_cols[i]:
            st.markdown(f"""
            <div style="
                text-align: center;
                font-weight: 600;
                color: #718096;
                padding: 0.5rem;
                background: rgba(255, 255, 255, 0.5);
                border-radius: 12px;
                margin-bottom: 0.5rem;
            ">
                {day_name}
            </div>
            """, unsafe_allow_html=True)
    
    # 显示日历
    for week_data in calendar_data:
        day_cols = st.columns(7)
        
        for i, day_info in enumerate(week_data):
            with day_cols[i]:
                if day_info is None:
                    # 空白日期
                    st.markdown("""
                    <div style="
                        height: 80px;
                        background: rgba(255, 255, 255, 0.3);
                        border-radius: 12px;
                        margin-bottom: 0.5rem;
                    "></div>
                    """, unsafe_allow_html=True)
                else:
                    # 有数据的日期
                    amount = day_info['amount']
                    count = day_info['count']
                    day = day_info['day']
                    
                    # 计算颜色强度
                    if amount > 0 and max_amount > 0:
                        # 归一化到0-1范围
                        intensity = (amount - min_amount) / (max_amount - min_amount) if max_amount > min_amount else 0.5
                        
                        # 使用紫色渐变
                        # 从淡紫色 (#f0f4ff) 到深紫色 (#667eea)
                        r = int(240 - (240 - 102) * intensity)
                        g = int(244 - (244 - 126) * intensity)
                        b = int(255 - (255 - 234) * intensity)
                        
                        bg_color = f"rgba({r}, {g}, {b}, 0.8)"
                        text_color = "white" if intensity > 0.5 else "#2d3748"
                    else:
                        # 无消费数据
                        bg_color = "rgba(255, 255, 255, 0.6)"
                        text_color = "#718096"
                    
                    # 悬停文本
                    if amount > 0:
                        hover_text = f"消费: ¥{amount:.2f}<br>笔数: {count}笔"
                    else:
                        hover_text = "无消费记录"
                    
                    # 显示日期卡片
                    st.markdown(f"""
                    <div style="
                        height: 80px;
                        background: {bg_color};
                        border-radius: 12px;
                        padding: 0.5rem;
                        margin-bottom: 0.5rem;
                        cursor: pointer;
                        transition: all 0.3s ease;
                        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
                        border: 1px solid rgba(255, 255, 255, 0.5);
                    "
                    title="{hover_text}"
                    onmouseover="this.style.transform='translateY(-2px)'; this.style.boxShadow='0 4px 15px rgba(0,0,0,0.1)';"
                    onmouseout="this.style.transform='translateY(0)'; this.style.boxShadow='0 2px 8px rgba(0,0,0,0.05)';">
                        <div style="
                            font-weight: 600;
                            font-size: 0.9rem;
                            color: {text_color};
                            margin-bottom: 0.25rem;
                        ">
                            {day}
                        </div>
                        {f'<div style="font-size: 0.75rem; color: {text_color}; font-weight: 500;">¥{amount:.0f}</div>' if amount > 0 else ''}
                        {f'<div style="font-size: 0.65rem; color: {text_color}; opacity: 0.8;">{count}笔</div>' if amount > 0 else ''}
                    </div>
                    """, unsafe_allow_html=True)
    
    # 显示颜色图例
    st.markdown("<div style='margin-top: 1rem;'></div>", unsafe_allow_html=True)
    
    with st.expander("📊 颜色图例说明", expanded=True):
        col_legend1, col_legend2, col_legend3, col_legend4 = st.columns(4)
        
        with col_legend1:
            st.markdown("""
            <div style="
                background: rgba(240, 244, 255, 0.8);
                padding: 0.75rem;
                border-radius: 12px;
                text-align: center;
            ">
                <div style="font-weight: 600; color: #718096;">无消费</div>
                <div style="font-size: 0.75rem; color: #a0aec0;">¥0</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col_legend2:
            st.markdown("""
            <div style="
                background: rgba(194, 207, 234, 0.8);
                padding: 0.75rem;
                border-radius: 12px;
                text-align: center;
            ">
                <div style="font-weight: 600; color: #4a5568;">低消费</div>
                <div style="font-size: 0.75rem; color: #718096;">较低金额</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col_legend3:
            st.markdown("""
            <div style="
                background: rgba(148, 170, 214, 0.8);
                padding: 0.75rem;
                border-radius: 12px;
                text-align: center;
            ">
                <div style="font-weight: 600; color: #2d3748;">中消费</div>
                <div style="font-size: 0.75rem; color: #4a5568;">中等金额</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col_legend4:
            st.markdown("""
            <div style="
                background: rgba(102, 126, 234, 0.8);
                padding: 0.75rem;
                border-radius: 12px;
                text-align: center;
            ">
                <div style="font-weight: 600; color: white;">高消费</div>
                <div style="font-size: 0.75rem; color: rgba(255,255,255,0.8);">最高金额</div>
            </div>
            """, unsafe_allow_html=True)
    
    # 显示当月统计
    st.markdown("<div style='margin-top: 1rem;'></div>", unsafe_allow_html=True)
    
    # 确保 month_start 和 month_end 有定义
    current_date_check = st.session_state.calendar_current_date
    current_year_check = current_date_check.year
    current_month_check = current_date_check.month
    
    month_start_check = date(current_year_check, current_month_check, 1)
    if current_month_check == 12:
        month_end_check = date(current_year_check + 1, 1, 1)
    else:
        month_end_check = date(current_year_check, current_month_check + 1, 1)
    
    # 计算当月统计
    if not df_analysis.empty:
        # 筛选当月数据
        month_df = df_analysis[
            (df_analysis['日期'].dt.date >= month_start_check) &
            (df_analysis['日期'].dt.date < month_end_check)
        ]
    else:
        month_df = pd.DataFrame()
    
    if not month_df.empty:
        st.subheader("📊 当月消费统计")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            total_month = month_df['金额'].sum()
            st.metric(
                label="当月总消费",
                value=f"¥{total_month:.2f}",
                delta=f"{len(month_df)} 笔"
            )
        
        with col2:
            # 有消费的天数
            days_with_spending = month_df['日期'].dt.date.nunique()
            st.metric(
                label="消费天数",
                value=f"{days_with_spending} 天"
            )
        
        with col3:
            # 日均消费
            avg_per_day = total_month / days_with_spending if days_with_spending > 0 else 0
            st.metric(
                label="日均消费",
                value=f"¥{avg_per_day:.2f}"
            )
        
        # 每日消费趋势图
        st.markdown("<div style='margin-top: 1rem;'></div>", unsafe_allow_html=True)
        
        daily_trend = month_df.groupby(month_df['日期'].dt.date)['金额'].sum().reset_index()
        daily_trend.columns = ['日期', '消费金额']
        
        if len(daily_trend) > 0:
            fig = px.bar(
                daily_trend,
                x='日期',
                y='消费金额',
                color_discrete_sequence=['#667eea'],
                title='当月每日消费趋势'
            )
            fig.update_layout(
                plot_bgcolor='rgba(255,255,255,0.8)',
                paper_bgcolor='rgba(0,0,0,0)',
                title_x=0.5,
                title_font_size=18,
                xaxis_title="日期",
                yaxis_title="消费金额 (元)",
                showlegend=False,
                yaxis=dict(
                    rangemode='nonnegative',
                    title="消费金额 (元)"
                )
            )
            fig.update_traces(
                textposition='outside',
                texttemplate='¥%{y:.0f}',
                marker_line_color='white',
                marker_line_width=1.5
            )
            st.plotly_chart(
                fig, 
                use_container_width=True,
                config={
                    'displayModeBar': False,
                    'staticPlot': True,
                    'responsive': False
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
    
    # 初始化数据目录
    init_data_directory()
    
    # 加载账本列表
    ledgers = load_ledgers()
    current_ledger = get_current_ledger()
    
    # 侧边栏 - 只保留账本功能
    with st.sidebar:
        st.title("💰 账本管理")
        st.markdown("---")
        
        # 选择账本
        st.markdown("### 📚 选择账本")
        # 账本选择器
        ledger_options = [f"{l['name']}" for l in ledgers]
        current_index = next((i for i, l in enumerate(ledgers) if l['id'] == current_ledger['id']), 0)
        
        selected_ledger_name = st.selectbox(
            "选择账本",
            options=ledger_options,
            index=current_index,
            key="ledger_selector_sidebar"
        )
        
        # 切换账本
        if selected_ledger_name != current_ledger['name']:
            new_ledger = next((l for l in ledgers if l['name'] == selected_ledger_name), None)
            if new_ledger:
                set_current_ledger(new_ledger['id'])
                st.rerun()
        
        # 显示当前账本名称
        st.markdown(f"""
        <div style="
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 0.75rem 1rem;
            border-radius: 12px;
            text-align: center;
            margin-top: 0.5rem;
            margin-bottom: 1rem;
        ">
            <span style="color: white; font-weight: 600;">📖 {current_ledger['name']}</span>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # 新建账本按钮
        st.markdown("### 📝 新建账本")
        new_ledger_name = st.text_input("账本名称", key="new_ledger_name")
        if st.button("➕ 创建账本", type="primary"):
            if new_ledger_name.strip():
                result, error = create_ledger(new_ledger_name.strip())
                if result:
                    st.success(f"✅ 账本 \"{new_ledger_name}\" 创建成功！")
                    st.rerun()
                else:
                    st.error(f"❌ {error}")
            else:
                st.error("请输入账本名称")
        
        st.markdown("---")
        
        # 删除账本按钮
        st.markdown("### 🗑️ 删除账本")
        # 显示可删除的账本列表（排除默认账本）
        deletable_ledgers = [l for l in ledgers if not l.get('is_default', False)]
        
        if deletable_ledgers:
            delete_options = [f"{l['name']} ({l['id']})" for l in deletable_ledgers]
            selected_delete = st.selectbox("选择要删除的账本", options=delete_options, key="delete_ledger_select")
            
            # 确认删除
            confirm_delete = st.checkbox("我确认要删除此账本及其所有数据", key="confirm_delete")
            
            if st.button("🗑️ 删除账本", type="secondary"):
                if confirm_delete:
                    # 提取账本ID
                    ledger_id_to_delete = selected_delete.split('(')[-1][:-1]
                    result, error = delete_ledger(ledger_id_to_delete)
                    if result:
                        st.success("✅ 账本已删除！")
                        # 如果删除的是当前账本，切换到默认账本
                        if ledger_id_to_delete == st.session_state.current_ledger_id:
                            st.session_state.current_ledger_id = DEFAULT_LEDGER_ID
                        st.rerun()
                    else:
                        st.error(f"❌ {error}")
                else:
                    st.warning("请先确认删除")
        else:
            st.info("只有默认账本，无法删除")
        
        st.markdown("---")
        
        # 导入账本按钮
        st.markdown("### 📥 导入账本")
        import_ledger_name = st.text_input("新账本名称", key="import_ledger_name")
        uploaded_file = st.file_uploader("选择CSV文件", type=['csv'], key="import_csv_file")
        
        if st.button("📥 导入账本", type="secondary"):
            if uploaded_file is not None and import_ledger_name.strip():
                result, error = import_ledger_from_csv(uploaded_file, import_ledger_name.strip())
                if result:
                    st.success(f"✅ 账本 \"{import_ledger_name}\" 导入成功！")
                    st.rerun()
                else:
                    st.error(f"❌ {error}")
            elif uploaded_file is None:
                st.error("请选择CSV文件")
            else:
                st.error("请输入新账本名称")
        
        st.markdown("---")
        st.markdown("© 2026 每日消费记录")
    
    # 主内容区顶部 - 显示当前账本和预算设置
    # 顶部栏：账本选择器 + 预算设置 + 累计消费
    st.markdown("""
    <div style="
        background: rgba(255, 255, 255, 0.85);
        backdrop-filter: blur(15px);
        border-radius: 20px;
        padding: 1.5rem;
        margin-bottom: 1.5rem;
        border: 1px solid rgba(255, 255, 255, 0.5);
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.06);
    ">
        <h2 style="margin: 0 0 1rem 0; color: #2d3748;">� 消费数据分析仪表板</h2>
    </div>
    """, unsafe_allow_html=True)
    
    # 顶部控制栏
    col_budget, col_stats = st.columns([1, 1])
    
    with col_budget:
        st.markdown("### 📊 预算设置")
        current_budget = load_budget()
        new_budget = st.number_input(
            "月度预算 (元)",
            min_value=0.0,
            value=float(current_budget),
            step=100.0,
            format="%.2f",
            key="top_budget_input"
        )
        
        if new_budget != current_budget:
            save_budget(new_budget)
            st.success(f"预算已更新为: ¥{new_budget:.2f}")
    
    with col_stats:
        st.markdown("### 📈 累计消费")
        df = load_data()
        if not df.empty:
            total = df['金额'].sum()
            count = len(df)
            today = date.today()
            this_month_start = date(today.year, today.month, 1)
            this_month_df = df[df['日期'] >= this_month_start]
            this_month_amount = this_month_df['金额'].sum() if not this_month_df.empty else 0
            
            col_stat1, col_stat2 = st.columns(2)
            with col_stat1:
                st.metric(
                    label="本月消费",
                    value=f"¥{this_month_amount:.2f}",
                    delta=f"{len(this_month_df)} 笔"
                )
            with col_stat2:
                st.metric(
                    label="累计消费",
                    value=f"¥{total:.2f}",
                    delta=f"{count} 笔"
                )
        else:
            st.info("暂无数据")
    
    st.markdown("---")
    
    # 快速记账（底部弹窗样式）
    show_add_expense_form()
    
    st.markdown("---")
    
    # 创建分段控制器（Tabs）
    tab_overview, tab_trend, tab_structure, tab_calendar, tab_detail = st.tabs([
        "📈 消费概览",
        "📉 趋势分析",
        "📊 结构分析",
        "📅 日历视图",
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
    
    with tab_calendar:
        st.header("📅 日历视图")
        show_calendar_view(df)
    
    with tab_detail:
        st.header("📋 明细管理")
        show_detail_management(df)

if __name__ == "__main__":
    main()
