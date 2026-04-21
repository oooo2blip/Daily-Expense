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

# 默认币种
DEFAULT_CURRENCIES = ['CNY', 'USD', 'EUR', 'GBP', 'JPY', 'HKD']
DEFAULT_CURRENCY = 'CNY'

# 默认预算
DEFAULT_MONTHLY_BUDGET = 3000.0

# 默认类别预算（按类别）
DEFAULT_CATEGORY_BUDGETS = {
    '餐饮美食': 1000.0,
    '交通出行': 500.0,
    '购物消费': 800.0,
    '娱乐休闲': 300.0,
    '居住支出': 2000.0,
    '医疗健康': 200.0,
    '教育学习': 300.0,
    '其他支出': 200.0
}

# 评分选项
RATING_OPTIONS = [1, 2, 3, 4, 5]
RATING_LABELS = {
    1: '😞 很差',
    2: '😕 一般',
    3: '😊 满意',
    4: '😄 很好',
    5: '🤩 非常好'
}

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
    empty_df = pd.DataFrame(columns=[
        'id', '日期', '类别', '金额', '币种', '支付方式', 
        '地点', '评分', '感受', '备注'
    ])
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
        if '币种' not in df.columns:
            df['币种'] = DEFAULT_CURRENCY
        if '地点' not in df.columns:
            df['地点'] = ''
        if '评分' not in df.columns:
            df['评分'] = 3  # 默认满意
        if '感受' not in df.columns:
            df['感受'] = ''
        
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
    
    default_columns = [
        'id', '日期', '类别', '金额', '币种', '支付方式',
        '地点', '评分', '感受', '备注'
    ]
    
    if not os.path.exists(data_file):
        return pd.DataFrame(columns=default_columns)
    
    try:
        with open(data_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            if not data:
                return pd.DataFrame(columns=default_columns)
            df = pd.DataFrame(data)
            # 确保金额是数值类型
            if '金额' in df.columns:
                df['金额'] = pd.to_numeric(df['金额'], errors='coerce')
            # 确保日期是日期类型
            if '日期' in df.columns:
                df['日期'] = pd.to_datetime(df['日期']).dt.date
            # 添加缺失的新字段
            if '币种' not in df.columns:
                df['币种'] = DEFAULT_CURRENCY
            if '地点' not in df.columns:
                df['地点'] = ''
            if '评分' not in df.columns:
                df['评分'] = 3
            if '感受' not in df.columns:
                df['感受'] = ''
            # 确保评分是整数
            if '评分' in df.columns:
                df['评分'] = pd.to_numeric(df['评分'], errors='coerce').fillna(3).astype(int)
            return df
    except:
        return pd.DataFrame(columns=default_columns)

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

def add_expense(date_val, category, amount, currency, payment_method, location, rating, feeling, note):
    """添加新消费记录"""
    df = load_data()
    new_id = 1 if df.empty else int(df['id'].max()) + 1
    
    new_record = {
        'id': new_id,
        '日期': date_val,
        '类别': category,
        '金额': amount,
        '币种': currency,
        '支付方式': payment_method,
        '地点': location,
        '评分': rating,
        '感受': feeling,
        '备注': note
    }
    
    df = pd.concat([df, pd.DataFrame([new_record])], ignore_index=True)
    save_data(df)
    return new_id

def update_expense(expense_id, date_val, category, amount, currency, payment_method, location, rating, feeling, note):
    """更新消费记录"""
    df = load_data()
    df.loc[df['id'] == expense_id, [
        '日期', '类别', '金额', '币种', '支付方式', 
        '地点', '评分', '感受', '备注'
    ]] = [
        date_val, category, amount, currency, payment_method, 
        location, rating, feeling, note
    ]
    save_data(df)

def delete_expense(expense_id):
    """删除消费记录"""
    df = load_data()
    df = df[df['id'] != expense_id]
    save_data(df)

def load_budget(ledger_id=None):
    """加载月度预算设置（返回总预算）"""
    budget_data = load_full_budget(ledger_id)
    return budget_data.get('monthly_budget', DEFAULT_MONTHLY_BUDGET)

def load_full_budget(ledger_id=None):
    """加载完整的预算设置（包含类别预算）"""
    if ledger_id is None:
        ledger_id = get_current_ledger()['id']
    
    budget_file = get_ledger_budget_file(ledger_id)
    
    if not os.path.exists(budget_file):
        # 返回默认预算配置
        return {
            'monthly_budget': DEFAULT_MONTHLY_BUDGET,
            'category_budgets': DEFAULT_CATEGORY_BUDGETS.copy(),
            'last_updated': date.today().isoformat()
        }
    
    try:
        with open(budget_file, 'r', encoding='utf-8') as f:
            budget_data = json.load(f)
            # 确保包含类别预算
            if 'category_budgets' not in budget_data:
                budget_data['category_budgets'] = DEFAULT_CATEGORY_BUDGETS.copy()
            else:
                # 补充缺失的类别预算
                for category in DEFAULT_CATEGORIES:
                    if category not in budget_data['category_budgets']:
                        budget_data['category_budgets'][category] = DEFAULT_CATEGORY_BUDGETS.get(category, 0.0)
            if 'monthly_budget' not in budget_data:
                budget_data['monthly_budget'] = DEFAULT_MONTHLY_BUDGET
            return budget_data
    except:
        return {
            'monthly_budget': DEFAULT_MONTHLY_BUDGET,
            'category_budgets': DEFAULT_CATEGORY_BUDGETS.copy(),
            'last_updated': date.today().isoformat()
        }

def save_budget(monthly_budget, ledger_id=None):
    """保存月度总预算设置"""
    budget_data = load_full_budget(ledger_id)
    budget_data['monthly_budget'] = monthly_budget
    budget_data['last_updated'] = date.today().isoformat()
    save_full_budget(budget_data, ledger_id)

def save_full_budget(budget_data, ledger_id=None):
    """保存完整的预算设置"""
    if ledger_id is None:
        ledger_id = get_current_ledger()['id']
    
    budget_file = get_ledger_budget_file(ledger_id)
    
    with open(budget_file, 'w', encoding='utf-8') as f:
        json.dump(budget_data, f, ensure_ascii=False, indent=2)

def save_category_budgets(category_budgets, ledger_id=None):
    """保存类别预算设置"""
    budget_data = load_full_budget(ledger_id)
    budget_data['category_budgets'] = category_budgets
    budget_data['last_updated'] = date.today().isoformat()
    save_full_budget(budget_data, ledger_id)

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
    
    /* 纯HTML导航栏样式 - 真正固定 */
    .pure-html-navbar {
        position: fixed !important;
        top: 0 !important;
        left: 0 !important;
        right: 0 !important;
        z-index: 999999 !important;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        padding: 0.75rem 2rem !important;
        margin: 0 !important;
        border-radius: 0 0 20px 20px !important;
        box-shadow: 0 6px 24px rgba(102, 126, 234, 0.4) !important;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif !important;
    }
    
    .pure-html-navbar * {
        box-sizing: border-box !important;
    }
    
    .pure-html-navbar .navbar-header {
        display: flex !important;
        align-items: center !important;
        justify-content: space-between !important;
        margin-bottom: 0.6rem !important;
    }
    
    .pure-html-navbar .navbar-title {
        color: white !important;
        font-size: 1.25rem !important;
        font-weight: 700 !important;
        margin: 0 !important;
    }
    
    .pure-html-navbar .navbar-date {
        color: rgba(255, 255, 255, 0.7) !important;
        font-size: 0.75rem !important;
        margin-top: 0.2rem !important;
    }
    
    .pure-html-navbar .navbar-stats {
        display: flex !important;
        gap: 0.5rem !important;
        align-items: center !important;
    }
    
    .pure-html-navbar .stat-item {
        background: rgba(255, 255, 255, 0.15) !important;
        padding: 0.35rem 0.75rem !important;
        border-radius: 10px !important;
        text-align: center !important;
        min-width: 65px !important;
    }
    
    .pure-html-navbar .stat-label {
        color: rgba(255, 255, 255, 0.75) !important;
        font-size: 0.6rem !important;
        margin-bottom: 0.1rem !important;
        display: block !important;
    }
    
    .pure-html-navbar .stat-value {
        color: white !important;
        font-size: 0.85rem !important;
        font-weight: 700 !important;
        display: block !important;
    }
    
    .pure-html-navbar .settings-btn {
        background: rgba(255, 255, 255, 0.18) !important;
        color: white !important;
        border-radius: 8px !important;
        padding: 0.45rem 0.9rem !important;
        font-weight: 500 !important;
        font-size: 0.8rem !important;
        border: 1px solid rgba(255, 255, 255, 0.25) !important;
        transition: all 0.25s ease !important;
        cursor: pointer !important;
        white-space: nowrap !important;
    }
    
    .pure-html-navbar .settings-btn:hover {
        background: rgba(255, 255, 255, 0.28) !important;
        transform: translateY(-1px) !important;
    }
    
    /* 纯HTML表单样式 */
    .pure-html-navbar .navbar-form {
        background: rgba(255, 255, 255, 0.1) !important;
        border-radius: 12px !important;
        padding: 0.6rem 0.75rem !important;
        display: flex !important;
        gap: 0.5rem !important;
        align-items: center !important;
        flex-wrap: wrap !important;
    }
    
    .pure-html-navbar .form-group {
        display: flex !important;
        flex-direction: column !important;
        gap: 0.25rem !important;
    }
    
    .pure-html-navbar .form-label {
        color: rgba(255, 255, 255, 0.8) !important;
        font-size: 0.6rem !important;
        font-weight: 500 !important;
    }
    
    /* 输入框样式 - 白色背景，深色文字 */
    .pure-html-navbar .form-input,
    .pure-html-navbar .form-select,
    .pure-html-navbar .form-date {
        background: #FFFFFF !important;
        border-radius: 8px !important;
        padding: 0.45rem 0.7rem !important;
        font-size: 0.82rem !important;
        border: 1px solid #E2E8F0 !important;
        color: #1A202C !important;
        height: 38px !important;
        min-width: 80px !important;
        outline: none !important;
        transition: all 0.2s ease !important;
        font-family: inherit !important;
    }
    
    .pure-html-navbar .form-input:focus,
    .pure-html-navbar .form-select:focus,
    .pure-html-navbar .form-date:focus {
        border-color: #667eea !important;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.15) !important;
    }
    
    .pure-html-navbar .form-input::placeholder {
        color: #A0AEC0 !important;
    }
    
    /* 不同宽度的输入框 */
    .pure-html-navbar .form-date {
        width: 120px !important;
    }
    
    .pure-html-navbar .form-select {
        width: 110px !important;
        background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 20 20'%3E%3Cpath stroke='%236B7280' stroke-linecap='round' stroke-linejoin='round' stroke-width='1.5' d='M6 8l4 4 4-4'/%3E%3C/svg%3E") !important;
        background-position: right 0.5rem center !important;
        background-repeat: no-repeat !important;
        background-size: 1.2em 1.2em !important;
        padding-right: 2rem !important;
        -webkit-appearance: none !important;
        -moz-appearance: none !important;
        appearance: none !important;
        cursor: pointer !important;
    }
    
    .pure-html-navbar .form-amount {
        width: 100px !important;
    }
    
    .pure-html-navbar .form-currency {
        width: 70px !important;
    }
    
    .pure-html-navbar .form-payment {
        width: 90px !important;
    }
    
    /* 按钮样式 */
    .pure-html-navbar .form-btn {
        border-radius: 8px !important;
        padding: 0.5rem 1rem !important;
        font-weight: 600 !important;
        font-size: 0.8rem !important;
        border: none !important;
        transition: all 0.25s ease !important;
        cursor: pointer !important;
        height: 38px !important;
        white-space: nowrap !important;
        font-family: inherit !important;
    }
    
    .pure-html-navbar .btn-more {
        background: rgba(255, 255, 255, 0.18) !important;
        color: white !important;
        border: 1px solid rgba(255, 255, 255, 0.25) !important;
    }
    
    .pure-html-navbar .btn-more:hover {
        background: rgba(255, 255, 255, 0.28) !important;
        transform: translateY(-1px) !important;
    }
    
    .pure-html-navbar .btn-save {
        background: linear-gradient(135deg, #10B981 0%, #059669 100%) !important;
        color: white !important;
        box-shadow: 0 3px 10px rgba(16, 185, 129, 0.35) !important;
    }
    
    .pure-html-navbar .btn-save:hover {
        transform: translateY(-1px) !important;
        box-shadow: 0 5px 14px rgba(16, 185, 129, 0.45) !important;
        background: linear-gradient(135deg, #059669 0%, #047857 100%) !important;
    }
    
    /* 更多选项区域 */
    .pure-html-navbar .more-options {
        display: none !important;
        width: 100% !important;
        background: rgba(255, 255, 255, 0.05) !important;
        border-radius: 8px !important;
        padding: 0.75rem !important;
        margin-top: 0.5rem !important;
        gap: 0.5rem !important;
        flex-wrap: wrap !important;
    }
    
    .pure-html-navbar .more-options.show {
        display: flex !important;
    }
    
    .pure-html-navbar .form-location {
        width: 150px !important;
    }
    
    .pure-html-navbar .form-rating {
        width: 80px !important;
    }
    
    .pure-html-navbar .form-feeling {
        width: 180px !important;
    }
    
    .pure-html-navbar .form-note {
        width: 150px !important;
    }
    
    /* 页面内容占位符 */
    .navbar-placeholder {
        height: 160px !important;
        width: 100% !important;
    }
    
    /* 隐藏的通信组件样式 */
    .hidden-communication {
        display: none !important;
        visibility: hidden !important;
        opacity: 0 !important;
        height: 0 !important;
        margin: 0 !important;
        padding: 0 !important;
    }
    
    /* 消息提示样式 */
    .toast-message {
        position: fixed !important;
        top: 180px !important;
        right: 20px !important;
        z-index: 999998 !important;
        padding: 1rem 1.5rem !important;
        border-radius: 10px !important;
        font-weight: 500 !important;
        animation: slideIn 0.3s ease !important;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15) !important;
    }
    
    .toast-success {
        background: #DEF7EC !important;
        color: #03543F !important;
        border-left: 4px solid #10B981 !important;
    }
    
    .toast-error {
        background: #FEE2E2 !important;
        color: #7F1D1D !important;
        border-left: 4px solid #EF4444 !important;
    }
    
    @keyframes slideIn {
        from {
            opacity: 0;
            transform: translateX(20px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    /* 固定顶部导航栏样式 - 使用 position: fixed 真正固定 */
    .fixed-top-container {
        position: fixed !important;
        top: 0 !important;
        left: 0 !important;
        right: 0 !important;
        z-index: 999999 !important;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        padding: 0.75rem 2rem !important;
        margin: 0 !important;
        border-radius: 0 0 20px 20px !important;
        box-shadow: 0 6px 24px rgba(102, 126, 234, 0.4) !important;
    }
    
    /* 页面内容区域 - 为固定导航栏留出空间 */
    .main-content-area {
        margin-top: 180px !important;
    }
    
    .navbar-title {
        color: white !important;
        font-size: 1.25rem !important;
        font-weight: 700 !important;
        margin: 0 !important;
        white-space: nowrap !important;
    }
    
    .navbar-stats {
        display: flex !important;
        gap: 0.5rem !important;
        align-items: center !important;
        justify-content: center !important;
    }
    
    .navbar-stat-item {
        background: rgba(255, 255, 255, 0.15) !important;
        padding: 0.35rem 0.75rem !important;
        border-radius: 10px !important;
        text-align: center !important;
        min-width: 65px !important;
    }
    
    .navbar-stat-label {
        color: rgba(255, 255, 255, 0.75) !important;
        font-size: 0.6rem !important;
        margin-bottom: 0.1rem !important;
    }
    
    .navbar-stat-value {
        color: white !important;
        font-size: 0.85rem !important;
        font-weight: 700 !important;
    }
    
    /* 导航栏内的表单样式 */
    .navbar-form-row {
        background: rgba(255, 255, 255, 0.1) !important;
        border-radius: 12px !important;
        padding: 0.6rem 0.75rem !important;
        margin-top: 0.6rem !important;
    }
    
    /* 导航栏中的输入框样式 - 白色背景，深色文字 */
    .navbar-form-row .stTextInput > div > div > input,
    .navbar-form-row .stNumberInput > div > div > input,
    .navbar-form-row .stSelectbox > div > div > select,
    .navbar-form-row .stDateInput > div > div > input {
        background: #FFFFFF !important;
        border-radius: 8px !important;
        padding: 0.45rem 0.7rem !important;
        font-size: 0.82rem !important;
        border: 1px solid #E2E8F0 !important;
        color: #1A202C !important;
        height: 38px !important;
    }
    
    /* 确保输入框内的文字颜色是深色 */
    .navbar-form-row .stTextInput > div > div > input::placeholder,
    .navbar-form-row .stNumberInput > div > div > input::placeholder {
        color: #A0AEC0 !important;
    }
    
    .navbar-form-row .stTextInput > div > div > input:focus,
    .navbar-form-row .stNumberInput > div > div > input:focus,
    .navbar-form-row .stSelectbox > div > div > select:focus,
    .navbar-form-row .stDateInput > div > div > input:focus {
        border-color: #667eea !important;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.15) !important;
        outline: none !important;
    }
    
    /* 下拉选择框样式 */
    .navbar-form-row .stSelectbox > div > div > select {
        background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 20 20'%3E%3Cpath stroke='%236B7280' stroke-linecap='round' stroke-linejoin='round' stroke-width='1.5' d='M6 8l4 4 4-4'/%3E%3C/svg%3E") !important;
        background-position: right 0.5rem center !important;
        background-repeat: no-repeat !important;
        background-size: 1.5em 1.5em !important;
        padding-right: 2.5rem !important;
        -webkit-appearance: none !important;
        -moz-appearance: none !important;
        appearance: none !important;
    }
    
    /* 导航栏中的按钮样式 */
    .navbar-save-btn {
        background: linear-gradient(135deg, #10B981 0%, #059669 100%) !important;
        color: white !important;
        border-radius: 8px !important;
        padding: 0.5rem 1.25rem !important;
        font-weight: 600 !important;
        font-size: 0.85rem !important;
        border: none !important;
        transition: all 0.25s ease !important;
        box-shadow: 0 3px 10px rgba(16, 185, 129, 0.35) !important;
        height: 38px !important;
        white-space: nowrap !important;
    }
    
    .navbar-save-btn:hover {
        transform: translateY(-1px) !important;
        box-shadow: 0 5px 14px rgba(16, 185, 129, 0.45) !important;
        background: linear-gradient(135deg, #059669 0%, #047857 100%) !important;
    }
    
    .navbar-toggle-btn {
        background: rgba(255, 255, 255, 0.18) !important;
        color: white !important;
        border-radius: 8px !important;
        padding: 0.45rem 0.9rem !important;
        font-weight: 500 !important;
        font-size: 0.8rem !important;
        border: 1px solid rgba(255, 255, 255, 0.25) !important;
        transition: all 0.25s ease !important;
        height: 38px !important;
        white-space: nowrap !important;
    }
    
    .navbar-toggle-btn:hover {
        background: rgba(255, 255, 255, 0.28) !important;
        transform: translateY(-1px) !important;
    }
    
    /* 隐藏Streamlit默认的一些样式 */
    .navbar-form-row .stTextInput label,
    .navbar-form-row .stNumberInput label,
    .navbar-form-row .stSelectbox label,
    .navbar-form-row .stDateInput label {
        display: none !important;
    }
    
    /* 调整输入框容器 */
    .navbar-form-row .stTextInput > div,
    .navbar-form-row .stNumberInput > div,
    .navbar-form-row .stSelectbox > div,
    .navbar-form-row .stDateInput > div {
        margin: 0 !important;
        padding: 0 !important;
    }
    
    /* 移除输入框的上边框和圆角问题 */
    .navbar-form-row .stTextInput > div > div,
    .navbar-form-row .stNumberInput > div > div,
    .navbar-form-row .stSelectbox > div > div,
    .navbar-form-row .stDateInput > div > div {
        border: none !important;
        background: transparent !important;
        padding: 0 !important;
    }
    
    /* 数字输入框的增减按钮 */
    .navbar-form-row .stNumberInput button {
        background: #F7FAFC !important;
        border: 1px solid #E2E8F0 !important;
        color: #4A5568 !important;
        border-radius: 6px !important;
        width: 28px !important;
        height: 28px !important;
        padding: 0 !important;
        margin: 0 2px !important;
    }
    
    .navbar-form-row .stNumberInput button:hover {
        background: #EDF2F7 !important;
        border-color: #CBD5E0 !important;
    }
    
    /* 紧凑表单样式 */
    .compact-form-container {
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(15px);
        border-radius: 16px;
        padding: 1rem;
        border: 1px solid rgba(255, 255, 255, 0.5);
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.06);
        margin-bottom: 1rem;
    }
    
    /* 快速记账按钮样式 */
    .quick-add-btn {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        color: white !important;
        border-radius: 12px !important;
        padding: 0.5rem 1.5rem !important;
        font-weight: 600 !important;
        border: none !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3) !important;
    }
    
    .quick-add-btn:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4) !important;
    }
    
    .expense-form-container {
        background: rgba(255, 255, 255, 0.9);
        backdrop-filter: blur(15px);
        border-radius: 20px;
        padding: 1.5rem;
        border: 1px solid rgba(255, 255, 255, 0.5);
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.06);
        margin-bottom: 1rem;
    }
    
    /* 评分星星样式 */
    .rating-stars {
        display: flex;
        gap: 0.25rem;
    }
    
    .rating-star {
        font-size: 1.5rem;
        cursor: pointer;
        transition: all 0.2s ease;
    }
    
    .rating-star:hover {
        transform: scale(1.2);
    }
    
    /* 类别预算卡片样式 */
    .category-budget-card {
        background: rgba(255, 255, 255, 0.85);
        backdrop-filter: blur(15px);
        border-radius: 16px;
        padding: 1rem;
        margin-bottom: 0.75rem;
        border: 1px solid rgba(255, 255, 255, 0.5);
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.04);
    }
    
    .category-budget-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 0.5rem;
    }
    
    .category-budget-name {
        font-weight: 600;
        color: #2d3748;
    }
    
    .category-budget-amounts {
        font-size: 0.85rem;
        color: #718096;
    }
    
    /* 类别预算警告样式 */
    .category-warning {
        background: rgba(255, 183, 178, 0.2);
        border-left: 4px solid #FFB7B2;
    }
    
    .category-danger {
        background: rgba(255, 107, 107, 0.15);
        border-left: 4px solid #FF6B6B;
    }
    
    </style>
    """, unsafe_allow_html=True)

# ==================== 功能模块 ====================
def show_budget_progress(df):
    """显示预算进度条（包含类别预算）"""
    # 加载完整预算设置
    budget_data = load_full_budget()
    monthly_budget = budget_data.get('monthly_budget', DEFAULT_MONTHLY_BUDGET)
    category_budgets = budget_data.get('category_budgets', DEFAULT_CATEGORY_BUDGETS.copy())
    
    # 获取本月数据
    today = date.today()
    this_month_start = date(today.year, today.month, 1)
    this_month_df = df[df['日期'] >= this_month_start]
    this_month_amount = this_month_df['金额'].sum() if not this_month_df.empty else 0
    
    # 计算总预算百分比
    percentage = (this_month_amount / monthly_budget) * 100 if monthly_budget > 0 else 0
    
    # 确定颜色
    if percentage <= 70:
        color = PROGRESS_COLORS['safe']
    elif percentage <= 90:
        color = PROGRESS_COLORS['warning']
    else:
        color = PROGRESS_COLORS['danger']
    
    # 限制显示的百分比最大为100%（超支时进度条填满）
    display_percentage = min(percentage, 100)
    
    # 显示进度条容器
    st.markdown(f"""
    <div class="budget-progress-container">
        <h3 style="margin: 0 0 1rem 0; color: #2d3748;">📊 本月总预算进度</h3>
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
    
    # 总预算超支警告
    if percentage > 100:
        overage = this_month_amount - monthly_budget
        st.markdown(f"""
        <div class="overbudget-warning">
            <div style="font-size: 1.1rem; font-weight: 700; color: #FF6B6B;">
                ⚠️ 总预算超支！
            </div>
            <div style="margin-top: 0.5rem; color: #FF6B6B;">
                超支金额: ¥{overage:.2f}
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # 显示类别预算进度
    if not this_month_df.empty:
        st.subheader("📂 类别预算进度")
        
        # 按类别统计本月消费
        category_spending = this_month_df.groupby('类别')['金额'].sum().reset_index()
        category_spending.columns = ['类别', '消费金额']
        
        # 跟踪哪些类别超支了
        overbudget_categories = []
        
        # 显示每个类别的预算进度
        for category in DEFAULT_CATEGORIES:
            category_spent = float(category_spending[category_spending['类别'] == category]['消费金额'].iloc[0]) if not category_spending[category_spending['类别'] == category].empty else 0.0
            category_budget = category_budgets.get(category, 0.0)
            
            if category_budget <= 0:
                continue  # 跳过没有预算的类别
            
            cat_percentage = (category_spent / category_budget) * 100
            
            # 确定颜色
            if cat_percentage <= 70:
                cat_color = PROGRESS_COLORS['safe']
                cat_class = ''
            elif cat_percentage <= 90:
                cat_color = PROGRESS_COLORS['warning']
                cat_class = 'category-warning'
            else:
                cat_color = PROGRESS_COLORS['danger']
                cat_class = 'category-danger'
                if cat_percentage > 100:
                    overbudget_categories.append({
                        'category': category,
                        'spent': category_spent,
                        'budget': category_budget,
                        'overage': category_spent - category_budget
                    })
            
            cat_display_percentage = min(cat_percentage, 100)
            
            # 显示类别预算卡片
            st.markdown(f"""
            <div class="category-budget-card {cat_class}">
                <div class="category-budget-header">
                    <span class="category-budget-name">{category}</span>
                    <span class="category-budget-amounts">
                        已用 ¥{category_spent:.2f} / 预算 ¥{category_budget:.2f}
                    </span>
                </div>
                <div class="progress-bar-wrapper">
                    <div class="progress-bar" style="width: {cat_display_percentage}%; background: {cat_color}; height: 16px;"></div>
                </div>
                <div style="display: flex; justify-content: space-between; margin-top: 0.25rem; font-size: 0.8rem;">
                    <span style="color: {cat_color}; font-weight: 600;">{cat_percentage:.1f}%</span>
                    <span style="color: #718096;">剩余: ¥{max(category_budget - category_spent, 0):.2f}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        # 显示类别超支汇总警告
        if overbudget_categories:
            st.markdown("<div style='margin-top: 1rem;'></div>", unsafe_allow_html=True)
            st.warning("⚠️ 以下类别已超支：")
            for item in overbudget_categories:
                st.error(f"**{item['category']}**: 已用 ¥{item['spent']:.2f} / 预算 ¥{item['budget']:.2f}，超支 ¥{item['overage']:.2f}")
    
    return monthly_budget

def show_compact_add_form():
    """显示紧凑的添加记录表单（使用expander）"""
    
    # 初始化会话状态
    if 'show_quick_add' not in st.session_state:
        st.session_state.show_quick_add = False
    
    # 使用expander来折叠/展开表单
    with st.expander("➕ 快速记账", expanded=st.session_state.show_quick_add):
        # 核心字段（第一行）
        col1, col2, col3, col4, col5 = st.columns([1.5, 1.5, 1, 1, 1])
        
        with col1:
            date_val = st.date_input("日期", value=date.today(), key="quick_add_date", label_visibility="collapsed")
        
        with col2:
            category = st.selectbox("类别", options=DEFAULT_CATEGORIES, key="quick_add_category", label_visibility="collapsed")
        
        with col3:
            amount = st.number_input("金额", min_value=0.01, step=0.01, format="%.2f", key="quick_add_amount", label_visibility="collapsed")
        
        with col4:
            currency = st.selectbox("币种", options=DEFAULT_CURRENCIES, index=0, key="quick_add_currency", label_visibility="collapsed")
        
        with col5:
            payment_method = st.selectbox("支付方式", options=DEFAULT_PAYMENT_METHODS, key="quick_add_payment", label_visibility="collapsed")
        
        # 可选字段（第二行，使用展开器）
        with st.expander("📍 更多选项（地点、评分、感受、备注）", expanded=False):
            col_opt1, col_opt2, col_opt3 = st.columns(3)
            
            with col_opt1:
                location = st.text_input("消费地点", key="quick_add_location", placeholder="例如：星巴克、超市")
                rating = st.selectbox(
                    "消费评分",
                    options=RATING_OPTIONS,
                    format_func=lambda x: RATING_LABELS[x],
                    index=2,
                    key="quick_add_rating"
                )
                # 保存到会话状态
                if 'quick_add_location_val' not in st.session_state:
                    st.session_state.quick_add_location_val = ""
                st.session_state.quick_add_location_val = location
                st.session_state.quick_add_rating_val = rating
            
            with col_opt2:
                feeling = st.text_area("消费感受", key="quick_add_feeling", height=60, placeholder="记录消费体验...")
                st.session_state.quick_add_feeling_val = feeling
            
            with col_opt3:
                note = st.text_input("备注", key="quick_add_note", placeholder="其他备注信息")
                st.session_state.quick_add_note_val = note
        
        # 保存按钮
        col_btn1, col_btn2, col_btn3 = st.columns([2, 1, 2])
        
        with col_btn2:
            if st.button("💾 保存", type="primary", key="quick_save_btn", use_container_width=True):
                if amount <= 0:
                    st.error("请输入有效的金额！")
                else:
                    # 从会话状态获取可选字段的值
                    location = st.session_state.get('quick_add_location_val', "")
                    rating = st.session_state.get('quick_add_rating_val', 3)
                    feeling = st.session_state.get('quick_add_feeling_val', "")
                    note = st.session_state.get('quick_add_note_val', "")
                    
                    try:
                        add_expense(
                            date_val=date_val,
                            category=category,
                            amount=amount,
                            currency=currency,
                            payment_method=payment_method,
                            location=location,
                            rating=rating,
                            feeling=feeling,
                            note=note
                        )
                        st.success(f"✅ {category}: {currency} {amount:.2f}")
                        # 清除会话状态
                        for key in ['quick_add_location_val', 'quick_add_rating_val', 'quick_add_feeling_val', 'quick_add_note_val']:
                            if key in st.session_state:
                                del st.session_state[key]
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
    
    # 格式化显示 - 包含新字段
    display_columns = ['日期', '类别', '金额', '币种', '支付方式', '地点', '评分', '感受', '备注']
    display_df = filtered_df[['id'] + display_columns].copy()
    display_df['金额'] = display_df.apply(lambda row: f"{row['币种']} {row['金额']:.2f}", axis=1)
    display_df['评分'] = display_df['评分'].apply(lambda x: RATING_LABELS.get(int(x), RATING_LABELS[3]) if pd.notna(x) else RATING_LABELS[3])
    
    st.dataframe(
        display_df[display_columns],
        use_container_width=True,
        hide_index=True,
        column_config={
            "日期": st.column_config.DateColumn("日期", format="YYYY-MM-DD"),
            "金额": st.column_config.TextColumn("金额"),
            "类别": st.column_config.TextColumn("类别"),
            "币种": st.column_config.TextColumn("币种"),
            "支付方式": st.column_config.TextColumn("支付方式"),
            "地点": st.column_config.TextColumn("地点"),
            "评分": st.column_config.TextColumn("评分"),
            "感受": st.column_config.TextColumn("感受"),
            "备注": st.column_config.TextColumn("备注")
        }
    )
    
    # 编辑/删除功能
    st.subheader("✏️ 编辑/删除记录")
    
    # 选择要操作的记录
    record_options = [
        f"[{row['id']}] {row['日期']} - {row['类别']}: {row['币种']} {row['金额']:.2f}"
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
                col1, col2, col3 = st.columns(3)
                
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
                    edit_currency = st.selectbox(
                        "币种",
                        options=DEFAULT_CURRENCIES,
                        index=DEFAULT_CURRENCIES.index(original_record['币种']) if '币种' in original_record.index and original_record['币种'] in DEFAULT_CURRENCIES else 0,
                        key=f"edit_currency_{record_id}"
                    )
                
                with col2:
                    edit_payment = st.selectbox(
                        "支付方式",
                        options=DEFAULT_PAYMENT_METHODS,
                        index=DEFAULT_PAYMENT_METHODS.index(original_record['支付方式']) if original_record['支付方式'] in DEFAULT_PAYMENT_METHODS else 0,
                        key=f"edit_payment_{record_id}"
                    )
                    edit_location = st.text_input(
                        "消费地点",
                        value=str(original_record['地点']) if '地点' in original_record.index and pd.notna(original_record['地点']) else "",
                        key=f"edit_location_{record_id}"
                    )
                    edit_rating = st.selectbox(
                        "消费评分",
                        options=RATING_OPTIONS,
                        format_func=lambda x: RATING_LABELS[x],
                        index=int(original_record['评分']) - 1 if '评分' in original_record.index and pd.notna(original_record['评分']) and int(original_record['评分']) in RATING_OPTIONS else 2,
                        key=f"edit_rating_{record_id}"
                    )
                
                with col3:
                    edit_feeling = st.text_area(
                        "消费感受",
                        value=str(original_record['感受']) if '感受' in original_record.index and pd.notna(original_record['感受']) else "",
                        key=f"edit_feeling_{record_id}",
                        height=80
                    )
                    edit_note = st.text_input(
                        "备注",
                        value=str(original_record['备注']) if pd.notna(original_record['备注']) else "",
                        key=f"edit_note_{record_id}"
                    )
                
                col_update, col_delete, col_cancel = st.columns(3)
                
                with col_update:
                    update_submitted = st.form_submit_button("💾 更新记录", use_container_width=True)
                
                with col_delete:
                    delete_submitted = st.form_submit_button("🗑️ 删除记录", use_container_width=True)
            
            if update_submitted:
                try:
                    update_expense(
                        expense_id=record_id,
                        date_val=edit_date,
                        category=edit_category,
                        amount=edit_amount,
                        currency=edit_currency,
                        payment_method=edit_payment,
                        location=edit_location,
                        rating=edit_rating,
                        feeling=edit_feeling,
                        note=edit_note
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
    
    # 初始化会话状态
    if 'show_more_options' not in st.session_state:
        st.session_state.show_more_options = False
    if 'show_budget_settings' not in st.session_state:
        st.session_state.show_budget_settings = False
    if 'form_submit_success' not in st.session_state:
        st.session_state.form_submit_success = False
    if 'form_submit_error' not in st.session_state:
        st.session_state.form_submit_error = False
    if 'success_message' not in st.session_state:
        st.session_state.success_message = ""
    
    # 加载数据用于统计
    df = load_data()
    today = date.today()
    this_month_start = date(today.year, today.month, 1)
    this_month_df = df[df['日期'] >= this_month_start]
    this_month_amount = this_month_df['金额'].sum() if not this_month_df.empty else 0
    today_df = df[df['日期'] == today]
    today_amount = today_df['金额'].sum() if not today_df.empty else 0
    
    # 预算数据
    budget_data = load_full_budget()
    total_budget = budget_data.get('monthly_budget', DEFAULT_MONTHLY_BUDGET)
    remaining = max(total_budget - this_month_amount, 0)
    
    # 生成下拉选项的HTML
    category_options = "\n".join([f'<option value="{cat}">{cat}</option>' for cat in DEFAULT_CATEGORIES])
    currency_options = "\n".join([f'<option value="{curr}">{curr}</option>' for curr in DEFAULT_CURRENCIES])
    payment_options = "\n".join([f'<option value="{pm}">{pm}</option>' for pm in DEFAULT_PAYMENT_METHODS])
    rating_options = "\n".join([f'<option value="{r}">{RATING_LABELS[r]}</option>' for r in RATING_OPTIONS])
    
    # 今天的日期字符串
    today_str = today.strftime('%Y-%m-%d')
    
    # 剩余预算颜色
    remaining_color = "white" if remaining > 0 else "#FFB7B2"
    
    # 纯HTML导航栏 - 真正固定在页面顶部
    navbar_html = f"""
    <div class="pure-html-navbar" id="pure-navbar">
        <!-- 第一行：标题 + 统计 + 设置按钮 -->
        <div class="navbar-header">
            <div>
                <div class="navbar-title">💰 每日消费</div>
                <div class="navbar-date">{today.strftime('%Y年%m月%d日')}</div>
            </div>
            
            <div class="navbar-stats">
                <div class="stat-item">
                    <span class="stat-label">今日</span>
                    <span class="stat-value">¥{today_amount:.0f}</span>
                </div>
                <div class="stat-item">
                    <span class="stat-label">本月</span>
                    <span class="stat-value">¥{this_month_amount:.0f}</span>
                </div>
                <div class="stat-item">
                    <span class="stat-label">预算</span>
                    <span class="stat-value">¥{total_budget:.0f}</span>
                </div>
                <div class="stat-item">
                    <span class="stat-label">剩余</span>
                    <span class="stat-value" style="color: {remaining_color} !important;">¥{remaining:.0f}</span>
                </div>
            </div>
            
            <button type="button" class="settings-btn" id="navbar-settings-btn">
                ⚙️ 设置
            </button>
        </div>
        
        <!-- 第二行：记账表单 -->
        <form class="navbar-form" id="navbar-form">
            <!-- 日期 -->
            <div class="form-group">
                <label class="form-label">日期</label>
                <input type="date" class="form-date" id="nav-date" value="{today_str}">
            </div>
            
            <!-- 类别 -->
            <div class="form-group">
                <label class="form-label">类别</label>
                <select class="form-select" id="nav-category">
                    {category_options}
                </select>
            </div>
            
            <!-- 金额 -->
            <div class="form-group">
                <label class="form-label">金额</label>
                <input type="number" class="form-input form-amount" id="nav-amount" 
                       min="0.01" step="0.01" placeholder="金额" value="">
            </div>
            
            <!-- 币种 -->
            <div class="form-group">
                <label class="form-label">币种</label>
                <select class="form-select form-currency" id="nav-currency">
                    {currency_options}
                </select>
            </div>
            
            <!-- 支付方式 -->
            <div class="form-group">
                <label class="form-label">支付方式</label>
                <select class="form-select form-payment" id="nav-payment">
                    {payment_options}
                </select>
            </div>
            
            <!-- 更多按钮 -->
            <button type="button" class="form-btn btn-more" id="nav-more-btn">
                📎 更多
            </button>
            
            <!-- 保存按钮 -->
            <button type="submit" class="form-btn btn-save" id="nav-save-btn">
                💾 保存
            </button>
            
            <!-- 更多选项区域 -->
            <div class="more-options" id="nav-more-options">
                <!-- 地点 -->
                <div class="form-group">
                    <label class="form-label">消费地点</label>
                    <input type="text" class="form-input form-location" id="nav-location" 
                           placeholder="消费地点（可选）">
                </div>
                
                <!-- 评分 -->
                <div class="form-group">
                    <label class="form-label">消费评分</label>
                    <select class="form-select form-rating" id="nav-rating">
                        {rating_options}
                    </select>
                </div>
                
                <!-- 感受 -->
                <div class="form-group">
                    <label class="form-label">消费感受</label>
                    <input type="text" class="form-input form-feeling" id="nav-feeling" 
                           placeholder="消费感受（可选）">
                </div>
                
                <!-- 备注 -->
                <div class="form-group">
                    <label class="form-label">备注</label>
                    <input type="text" class="form-input form-note" id="nav-note" 
                           placeholder="备注（可选）">
                </div>
            </div>
        </form>
    </div>
    
    <!-- 页面内容占位符 -->
    <div class="navbar-placeholder"></div>
    
    <script>
    // 导航栏JavaScript逻辑
    (function() {{
        // 显示消息提示
        function showToast(message, isSuccess) {{
            var toast = document.createElement('div');
            toast.className = 'toast-message ' + (isSuccess ? 'toast-success' : 'toast-error');
            toast.textContent = message;
            document.body.appendChild(toast);
            
            setTimeout(function() {{
                toast.remove();
            }}, 3000);
        }}
        
        // 清除表单
        function clearForm() {{
            document.getElementById('nav-date').value = '{today_str}';
            document.getElementById('nav-category').selectedIndex = 0;
            document.getElementById('nav-amount').value = '';
            document.getElementById('nav-currency').selectedIndex = 0;
            document.getElementById('nav-payment').selectedIndex = 0;
            document.getElementById('nav-location').value = '';
            document.getElementById('nav-rating').selectedIndex = 2; // 默认3星
            document.getElementById('nav-feeling').value = '';
            document.getElementById('nav-note').value = '';
        }}
        
        // 获取表单数据
        function getFormData() {{
            return {{
                date: document.getElementById('nav-date').value,
                category: document.getElementById('nav-category').value,
                amount: parseFloat(document.getElementById('nav-amount').value) || 0,
                currency: document.getElementById('nav-currency').value,
                payment: document.getElementById('nav-payment').value,
                location: document.getElementById('nav-location').value,
                rating: parseInt(document.getElementById('nav-rating').value) || 3,
                feeling: document.getElementById('nav-feeling').value,
                note: document.getElementById('nav-note').value
            }};
        }}
        
        // 更多选项切换
        var moreBtn = document.getElementById('nav-more-btn');
        var moreOptions = document.getElementById('nav-more-options');
        var isMoreOpen = false;
        
        if (moreBtn && moreOptions) {{
            moreBtn.addEventListener('click', function() {{
                isMoreOpen = !isMoreOpen;
                if (isMoreOpen) {{
                    moreOptions.classList.add('show');
                    moreBtn.textContent = '📎 收起';
                }} else {{
                    moreOptions.classList.remove('show');
                    moreBtn.textContent = '📎 更多';
                }}
            }});
        }}
        
        // 设置按钮 - 触发隐藏的Streamlit按钮
        var settingsBtn = document.getElementById('navbar-settings-btn');
        if (settingsBtn) {{
            settingsBtn.addEventListener('click', function() {{
                // 查找并点击隐藏的Streamlit设置按钮
                var hiddenBtn = document.querySelector('[data-testid="stButton"][key*="budget_settings_trigger"] button');
                if (hiddenBtn) {{
                    hiddenBtn.click();
                }} else {{
                    showToast('设置面板已切换', true);
                }}
            }});
        }}
        
        // 表单提交处理
        var form = document.getElementById('navbar-form');
        if (form) {{
            form.addEventListener('submit', function(e) {{
                e.preventDefault();
                
                var formData = getFormData();
                
                // 验证金额
                if (!formData.amount || formData.amount <= 0) {{
                    showToast('❌ 请输入有效的金额！', false);
                    document.getElementById('nav-amount').focus();
                    return;
                }}
                
                // 构建表单数据对象
                var submitData = {{
                    date: formData.date,
                    category: formData.category,
                    amount: formData.amount,
                    currency: formData.currency,
                    payment: formData.payment,
                    location: formData.location,
                    rating: formData.rating,
                    feeling: formData.feeling,
                    note: formData.note
                }};
                
                // 将数据存储到隐藏的输入框
                var hiddenInput = document.getElementById('hidden-form-data');
                if (hiddenInput) {{
                    hiddenInput.value = JSON.stringify(submitData);
                    
                    // 触发输入框的change事件
                    var event = new Event('change', {{ bubbles: true }});
                    hiddenInput.dispatchEvent(event);
                    
                    // 点击隐藏的提交按钮
                    var submitBtn = document.querySelector('[data-testid="stButton"][key*="hidden_submit_trigger"] button');
                    if (submitBtn) {{
                        submitBtn.click();
                    }}
                }}
                
                // 显示成功提示
                showToast('✅ ' + formData.category + ': ' + formData.currency + ' ' + formData.amount.toFixed(2), true);
                
                // 清除表单
                clearForm();
            }});
        }}
    }})();
    </script>
    """
    
    # 注入纯HTML导航栏
    st.markdown(navbar_html, unsafe_allow_html=True)
    
    # 隐藏的通信组件 - 用于接收JavaScript传递的数据
    # 使用st.text_input存储JSON格式的表单数据
    with st.container():
        st.markdown('<div class="hidden-communication">', unsafe_allow_html=True)
        
        # 隐藏的输入框 - 用于接收JavaScript传递的数据
        hidden_data = st.text_input(
            "隐藏的表单数据",
            value="",
            key="hidden_form_data",
            label_visibility="collapsed"
        )
        
        # 隐藏的提交触发按钮
        submit_trigger = st.button(
            "隐藏提交按钮",
            key="hidden_submit_trigger",
            on_click=None
        )
        
        # 隐藏的设置面板切换按钮
        settings_trigger = st.button(
            "隐藏设置按钮",
            key="budget_settings_trigger",
            on_click=None
        )
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # 处理表单提交
    form_submitted = False
    
    # 检查隐藏按钮是否被点击
    if submit_trigger and hidden_data:
        try:
            import json
            form_data = json.loads(hidden_data)
            
            # 验证数据
            if 'amount' in form_data and form_data['amount'] > 0:
                # 保存记录
                add_expense(
                    date_val=form_data.get('date', today_str),
                    category=form_data.get('category', DEFAULT_CATEGORIES[0]),
                    amount=float(form_data.get('amount', 0)),
                    currency=form_data.get('currency', DEFAULT_CURRENCY),
                    payment_method=form_data.get('payment', DEFAULT_PAYMENT_METHODS[0]),
                    location=form_data.get('location', ""),
                    rating=int(form_data.get('rating', 3)),
                    feeling=form_data.get('feeling', ""),
                    note=form_data.get('note', "")
                )
                
                form_submitted = True
                st.session_state.form_submit_success = True
                st.session_state.success_message = f"✅ {form_data.get('category')}: {form_data.get('currency')} {form_data.get('amount'):.2f}"
                
                # 刷新页面
                st.rerun()
                
        except Exception as e:
            st.error(f"处理表单数据失败：{str(e)}")
    
    # 处理设置按钮点击
    if settings_trigger:
        st.session_state.show_budget_settings = not st.session_state.get('show_budget_settings', False)
        st.rerun()
    
    # 显示成功提示（刷新后显示一次）
    if st.session_state.get('form_submit_success', False):
        st.success(st.session_state.get('success_message', "✅ 记录已保存！"))
        st.session_state.form_submit_success = False
        st.session_state.success_message = ""
    
    # 预算设置区域（使用expander）
    if st.session_state.get('show_budget_settings', False):
        with st.expander("⚙️ 预算设置", expanded=True):
            col_total, col_info = st.columns([1, 1])
            
            with col_total:
                new_total_budget = st.number_input(
                    "月度总预算 (元)",
                    min_value=0.0,
                    value=float(total_budget),
                    step=100.0,
                    format="%.2f",
                    key="total_budget_input_nav"
                )
            
            with col_info:
                st.markdown("""
                <div style="
                    background: rgba(102, 126, 234, 0.1);
                    padding: 0.75rem;
                    border-radius: 12px;
                    border-left: 4px solid #667eea;
                    font-size: 0.85rem;
                ">
                    <strong>💡 提示</strong><br>
                    设置类别预算可精细监控消费。<br>
                    超过90%警告，超过100%超支提醒。
                </div>
                """, unsafe_allow_html=True)
            
            # 类别预算设置（紧凑的四列布局）
            st.markdown("**📂 类别预算**")
            
            col_cat1, col_cat2, col_cat3, col_cat4 = st.columns(4)
            current_category_budgets = budget_data.get('category_budgets', DEFAULT_CATEGORY_BUDGETS.copy())
            new_category_budgets = {}
            
            for i, category in enumerate(DEFAULT_CATEGORIES):
                col_index = i % 4
                if col_index == 0:
                    col = col_cat1
                elif col_index == 1:
                    col = col_cat2
                elif col_index == 2:
                    col = col_cat3
                else:
                    col = col_cat4
                
                with col:
                    default_value = current_category_budgets.get(category, DEFAULT_CATEGORY_BUDGETS.get(category, 0.0))
                    new_category_budgets[category] = st.number_input(
                        category,
                        min_value=0.0,
                        value=float(default_value),
                        step=50.0,
                        format="%.0f",
                        key=f"cat_budget_nav_{category}",
                        label_visibility="collapsed"
                    )
                    st.caption(f"{category}")
            
            # 保存按钮
            col_save1, col_save2, col_save3 = st.columns([1, 1, 1])
            with col_save2:
                if st.button("💾 保存预算", type="primary", key="save_budget_nav", use_container_width=True):
                    save_budget(new_total_budget)
                    save_category_budgets(new_category_budgets)
                    st.success("✅ 预算已保存！")
                    st.session_state.show_budget_settings = False
                    st.rerun()
    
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
