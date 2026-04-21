#!/usr/bin/env python3
"""
JSON 数据迁移到 SQLite 数据库脚本
用于将原有的 JSON 文件数据迁移到 SQLite 数据库
"""

import json
import sys
from pathlib import Path
from datetime import date, datetime

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from sqlalchemy.orm import Session
from backend.app.database import SessionLocal, init_db, Base, engine
from backend.app.models_db import Ledger, Expense, Budget
from backend.app.config import settings

def load_ledgers_from_json(data_dir: Path) -> list:
    """从 JSON 文件加载账本数据"""
    ledgers_file = data_dir / "ledgers.json"
    if not ledgers_file.exists():
        return []
    
    try:
        with open(ledgers_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"加载账本文件失败: {e}")
        return []

def load_expenses_from_json(data_dir: Path, ledger_id: str) -> list:
    """从 JSON 文件加载消费记录"""
    data_file = data_dir / f"ledger_{ledger_id}.json"
    if not data_file.exists():
        return []
    
    try:
        with open(data_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"加载账本 {ledger_id} 数据失败: {e}")
        return []

def load_budget_from_json(data_dir: Path, ledger_id: str) -> dict:
    """从 JSON 文件加载预算数据"""
    budget_file = data_dir / f"budget_{ledger_id}.json"
    if not budget_file.exists():
        return {}
    
    try:
        with open(budget_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"加载账本 {ledger_id} 预算失败: {e}")
        return {}

def parse_date(date_str) -> date:
    """解析日期字符串"""
    if isinstance(date_str, date):
        return date_str
    if isinstance(date_str, str):
        try:
            return date.fromisoformat(date_str)
        except ValueError:
            try:
                from datetime import datetime
                return datetime.strptime(date_str, "%Y-%m-%d").date()
            except ValueError:
                return date.today()
    return date.today()

def migrate_data():
    """执行数据迁移"""
    print("=" * 50)
    print("开始数据迁移: JSON -> SQLite")
    print("=" * 50)
    
    data_dir = Path(settings.DATA_DIR)
    
    if not data_dir.exists():
        print(f"数据目录 {data_dir} 不存在，跳过数据迁移")
        print("将创建全新的数据库")
        init_db()
        return True
    
    print(f"数据目录: {data_dir}")
    
    ledgers = load_ledgers_from_json(data_dir)
    print(f"发现 {len(ledgers)} 个账本")
    
    if not ledgers:
        print("未发现账本数据，跳过迁移")
        init_db()
        return True
    
    init_db()
    
    session: Session = SessionLocal()
    
    try:
        existing_ledgers = session.query(Ledger).all()
        if existing_ledgers:
            print(f"数据库中已存在 {len(existing_ledgers)} 个账本，跳过迁移")
            session.close()
            return True
        
        ledger_id_mapping = {}
        
        for ledger_data in ledgers:
            ledger_id = ledger_data.get('id', str(ledger_data.get('name', 'unknown')))[:8]
            ledger_name = ledger_data.get('name', '未命名账本')
            is_default = 1 if ledger_data.get('is_default') else 0
            
            created_at = None
            if 'created_at' in ledger_data:
                try:
                    created_at = datetime.fromisoformat(ledger_data['created_at'])
                except ValueError:
                    created_at = datetime.now()
            
            ledger = Ledger(
                id=ledger_id,
                name=ledger_name,
                is_default=is_default,
                created_at=created_at
            )
            session.add(ledger)
            ledger_id_mapping[ledger_data.get('id')] = ledger_id
            
            print(f"  - 导入账本: {ledger_name} (ID: {ledger_id})")
            
            budget_data = load_budget_from_json(data_dir, ledger_data.get('id'))
            if budget_data:
                budget = Budget(
                    ledger_id=ledger_id,
                    monthly_budget=budget_data.get('monthly_budget', settings.DEFAULT_MONTHLY_BUDGET),
                    category_budgets=budget_data.get('category_budgets', settings.DEFAULT_CATEGORY_BUDGETS.copy())
                )
                session.add(budget)
                print(f"    导入预算设置")
            
            expenses = load_expenses_from_json(data_dir, ledger_data.get('id'))
            print(f"    发现 {len(expenses)} 条消费记录")
            
            for exp_data in expenses:
                exp_date = parse_date(exp_data.get('日期', date.today()))
                
                expense = Expense(
                    ledger_id=ledger_id,
                    date=exp_date,
                    category=exp_data.get('类别', '其他支出'),
                    amount=float(exp_data.get('金额', 0)),
                    currency=exp_data.get('币种', settings.DEFAULT_CURRENCY),
                    payment_method=exp_data.get('支付方式', '其他'),
                    location=exp_data.get('地点', ''),
                    rating=int(exp_data.get('评分', 3)),
                    feeling=exp_data.get('感受', ''),
                    note=exp_data.get('备注', '')
                )
                session.add(expense)
        
        session.commit()
        print("=" * 50)
        print("数据迁移完成!")
        print("=" * 50)
        return True
        
    except Exception as e:
        session.rollback()
        print(f"数据迁移失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        session.close()

if __name__ == "__main__":
    migrate_data()
