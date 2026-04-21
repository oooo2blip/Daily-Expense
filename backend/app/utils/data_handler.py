import json
import uuid
from datetime import date, datetime
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple

import pandas as pd

from ..config import settings, ensure_data_dir


class DataHandler:
    def __init__(self):
        self.data_dir = ensure_data_dir()
        self.ledgers_file = self.data_dir / "ledgers.json"

    def _get_ledger_data_file(self, ledger_id: str) -> Path:
        return self.data_dir / f"ledger_{ledger_id}.json"

    def _get_ledger_budget_file(self, ledger_id: str) -> Path:
        return self.data_dir / f"budget_{ledger_id}.json"

    # ==================== 账本管理 ====================
    def load_ledgers(self) -> List[Dict[str, Any]]:
        if not self.ledgers_file.exists():
            default_ledgers = [{
                'id': settings.DEFAULT_LEDGER_ID,
                'name': '默认账本',
                'created_at': datetime.now().isoformat(),
                'is_default': True
            }]
            self.save_ledgers(default_ledgers)
            return default_ledgers

        try:
            with open(self.ledgers_file, 'r', encoding='utf-8') as f:
                ledgers = json.load(f)
                if not any(l['id'] == settings.DEFAULT_LEDGER_ID for l in ledgers):
                    default_ledger = {
                        'id': settings.DEFAULT_LEDGER_ID,
                        'name': '默认账本',
                        'created_at': datetime.now().isoformat(),
                        'is_default': True
                    }
                    ledgers.insert(0, default_ledger)
                    self.save_ledgers(ledgers)
                return ledgers
        except Exception:
            default_ledgers = [{
                'id': settings.DEFAULT_LEDGER_ID,
                'name': '默认账本',
                'created_at': datetime.now().isoformat(),
                'is_default': True
            }]
            self.save_ledgers(default_ledgers)
            return default_ledgers

    def save_ledgers(self, ledgers: List[Dict[str, Any]]):
        with open(self.ledgers_file, 'w', encoding='utf-8') as f:
            json.dump(ledgers, f, ensure_ascii=False, indent=2)

    def create_ledger(self, name: str) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
        ledgers = self.load_ledgers()

        if any(l['name'] == name for l in ledgers):
            return None, "账本名称已存在"

        new_ledger_id = str(uuid.uuid4())[:8]
        new_ledger = {
            'id': new_ledger_id,
            'name': name,
            'created_at': datetime.now().isoformat(),
            'is_default': False
        }

        ledgers.append(new_ledger)
        self.save_ledgers(ledgers)

        empty_df = pd.DataFrame(columns=[
            'id', '日期', '类别', '金额', '币种', '支付方式',
            '地点', '评分', '感受', '备注'
        ])
        self.save_data(empty_df, new_ledger_id)

        return new_ledger, None

    def delete_ledger(self, ledger_id: str) -> Tuple[bool, Optional[str]]:
        if ledger_id == settings.DEFAULT_LEDGER_ID:
            return False, "默认账本不可删除"

        ledgers = self.load_ledgers()
        ledger_to_delete = next((l for l in ledgers if l['id'] == ledger_id), None)

        if not ledger_to_delete:
            return False, "账本不存在"

        ledgers = [l for l in ledgers if l['id'] != ledger_id]
        self.save_ledgers(ledgers)

        data_file = self._get_ledger_data_file(ledger_id)
        budget_file = self._get_ledger_budget_file(ledger_id)

        if data_file.exists():
            data_file.unlink()
        if budget_file.exists():
            budget_file.unlink()

        return True, None

    # ==================== 消费数据管理 ====================
    def load_data(self, ledger_id: str = None) -> pd.DataFrame:
        if ledger_id is None:
            ledger_id = settings.DEFAULT_LEDGER_ID

        data_file = self._get_ledger_data_file(ledger_id)
        default_columns = [
            'id', '日期', '类别', '金额', '币种', '支付方式',
            '地点', '评分', '感受', '备注'
        ]

        if not data_file.exists():
            return pd.DataFrame(columns=default_columns)

        try:
            with open(data_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if not data:
                    return pd.DataFrame(columns=default_columns)
                df = pd.DataFrame(data)

                if '金额' in df.columns:
                    df['金额'] = pd.to_numeric(df['金额'], errors='coerce')
                if '日期' in df.columns:
                    df['日期'] = pd.to_datetime(df['日期']).dt.date
                if '币种' not in df.columns:
                    df['币种'] = settings.DEFAULT_CURRENCY
                if '地点' not in df.columns:
                    df['地点'] = ''
                if '评分' not in df.columns:
                    df['评分'] = 3
                if '感受' not in df.columns:
                    df['感受'] = ''
                if '评分' in df.columns:
                    df['评分'] = pd.to_numeric(df['评分'], errors='coerce').fillna(3).astype(int)

                return df
        except Exception:
            return pd.DataFrame(columns=default_columns)

    def save_data(self, df: pd.DataFrame, ledger_id: str = None):
        if ledger_id is None:
            ledger_id = settings.DEFAULT_LEDGER_ID

        df_save = df.copy()

        if not df_save.empty and '日期' in df_save.columns:
            df_save['日期'] = df_save['日期'].apply(
                lambda x: x.isoformat() if hasattr(x, 'isoformat') else str(x)
            )

        data_file = self._get_ledger_data_file(ledger_id)
        data = df_save.to_dict('records')

        with open(data_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def add_expense(
        self,
        date_val: date,
        category: str,
        amount: float,
        currency: str,
        payment_method: str,
        location: str,
        rating: int,
        feeling: str,
        note: str,
        ledger_id: str = None
    ) -> int:
        df = self.load_data(ledger_id)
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
        self.save_data(df, ledger_id)
        return new_id

    def update_expense(
        self,
        expense_id: int,
        updates: Dict[str, Any],
        ledger_id: str = None
    ) -> bool:
        df = self.load_data(ledger_id)

        if expense_id not in df['id'].values:
            return False

        for key, value in updates.items():
            if key in df.columns and value is not None:
                df.loc[df['id'] == expense_id, key] = value

        self.save_data(df, ledger_id)
        return True

    def delete_expense(self, expense_id: int, ledger_id: str = None) -> bool:
        df = self.load_data(ledger_id)

        if expense_id not in df['id'].values:
            return False

        df = df[df['id'] != expense_id]
        self.save_data(df, ledger_id)
        return True

    # ==================== 预算管理 ====================
    def load_full_budget(self, ledger_id: str = None) -> Dict[str, Any]:
        if ledger_id is None:
            ledger_id = settings.DEFAULT_LEDGER_ID

        budget_file = self._get_ledger_budget_file(ledger_id)

        if not budget_file.exists():
            return {
                'monthly_budget': settings.DEFAULT_MONTHLY_BUDGET,
                'category_budgets': settings.DEFAULT_CATEGORY_BUDGETS.copy(),
                'last_updated': date.today().isoformat()
            }

        try:
            with open(budget_file, 'r', encoding='utf-8') as f:
                budget_data = json.load(f)
                if 'category_budgets' not in budget_data:
                    budget_data['category_budgets'] = settings.DEFAULT_CATEGORY_BUDGETS.copy()
                else:
                    for category in settings.DEFAULT_CATEGORIES:
                        if category not in budget_data['category_budgets']:
                            budget_data['category_budgets'][category] = settings.DEFAULT_CATEGORY_BUDGETS.get(category, 0.0)
                if 'monthly_budget' not in budget_data:
                    budget_data['monthly_budget'] = settings.DEFAULT_MONTHLY_BUDGET
                return budget_data
        except Exception:
            return {
                'monthly_budget': settings.DEFAULT_MONTHLY_BUDGET,
                'category_budgets': settings.DEFAULT_CATEGORY_BUDGETS.copy(),
                'last_updated': date.today().isoformat()
            }

    def save_full_budget(self, budget_data: Dict[str, Any], ledger_id: str = None):
        if ledger_id is None:
            ledger_id = settings.DEFAULT_LEDGER_ID

        budget_file = self._get_ledger_budget_file(ledger_id)
        budget_data['last_updated'] = date.today().isoformat()

        with open(budget_file, 'w', encoding='utf-8') as f:
            json.dump(budget_data, f, ensure_ascii=False, indent=2)

    # ==================== 统计分析 ====================
    def get_overview_stats(self, ledger_id: str = None) -> Dict[str, Any]:
        df = self.load_data(ledger_id)
        budget_data = self.load_full_budget(ledger_id)

        today = date.today()
        this_month_start = date(today.year, today.month, 1)

        today_df = df[df['日期'] == today]
        this_month_df = df[df['日期'] >= this_month_start]

        today_amount = today_df['金额'].sum() if not today_df.empty else 0
        today_count = len(today_df)

        this_month_amount = this_month_df['金额'].sum() if not this_month_df.empty else 0
        this_month_count = len(this_month_df)

        total_amount = df['金额'].sum() if not df.empty else 0
        total_count = len(df)

        days_with_spending = df['日期'].nunique() if not df.empty else 0
        avg_per_day = total_amount / days_with_spending if days_with_spending > 0 else 0

        total_budget = budget_data.get('monthly_budget', settings.DEFAULT_MONTHLY_BUDGET)
        remaining = max(total_budget - this_month_amount, 0)
        budget_percentage = (this_month_amount / total_budget) * 100 if total_budget > 0 else 0

        return {
            '今日消费': float(today_amount),
            '今日笔数': today_count,
            '本月消费': float(this_month_amount),
            '本月笔数': this_month_count,
            '累计消费': float(total_amount),
            '累计笔数': total_count,
            '日均消费': float(avg_per_day),
            '总预算': float(total_budget),
            '剩余预算': float(remaining),
            '预算使用率': float(budget_percentage)
        }

    def get_category_stats(self, ledger_id: str = None) -> List[Dict[str, Any]]:
        df = self.load_data(ledger_id)

        if df.empty:
            return []

        category_df = df.groupby('类别')['金额'].agg(['sum', 'count']).reset_index()
        category_df.columns = ['类别', '总金额', '消费次数']
        category_df = category_df.sort_values('总金额', ascending=False)

        return category_df.to_dict('records')

    def get_payment_stats(self, ledger_id: str = None) -> List[Dict[str, Any]]:
        df = self.load_data(ledger_id)

        if df.empty:
            return []

        payment_df = df.groupby('支付方式')['金额'].agg(['sum', 'count']).reset_index()
        payment_df.columns = ['支付方式', '总金额', '消费次数']

        return payment_df.to_dict('records')

    def get_daily_stats(
        self,
        start_date: date = None,
        end_date: date = None,
        ledger_id: str = None
    ) -> List[Dict[str, Any]]:
        df = self.load_data(ledger_id)

        if df.empty:
            return []

        df_analysis = df.copy()
        df_analysis['日期'] = pd.to_datetime(df_analysis['日期'])

        if start_date:
            df_analysis = df_analysis[df_analysis['日期'].dt.date >= start_date]
        if end_date:
            df_analysis = df_analysis[df_analysis['日期'].dt.date <= end_date]

        daily_stats = df_analysis.groupby('日期').agg({
            '金额': 'sum',
            'id': 'count'
        }).reset_index()

        daily_stats.columns = ['日期', '消费金额', '消费笔数']
        daily_stats['日期'] = daily_stats['日期'].dt.date

        return daily_stats.to_dict('records')

    def get_monthly_stats(
        self,
        ledger_id: str = None
    ) -> List[Dict[str, Any]]:
        df = self.load_data(ledger_id)

        if df.empty:
            return []

        df_analysis = df.copy()
        df_analysis['日期'] = pd.to_datetime(df_analysis['日期'])
        df_analysis['月份'] = df_analysis['日期'].dt.to_period('M')

        monthly_stats = df_analysis.groupby('月份')['金额'].sum().reset_index()
        monthly_stats['月份'] = monthly_stats['月份'].astype(str)
        monthly_stats.columns = ['月份', '消费金额']

        return monthly_stats.to_dict('records')


data_handler = DataHandler()
