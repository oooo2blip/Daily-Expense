import uuid
from datetime import date, datetime
from typing import List, Dict, Any, Optional, Tuple

import pandas as pd
from sqlalchemy import func, and_
from sqlalchemy.orm import Session

from ..config import settings
from ..database import SessionLocal, init_db
from ..models_db import Ledger as LedgerModel, Expense as ExpenseModel, Budget as BudgetModel


class DataHandler:
    def __init__(self):
        init_db()
        self._ensure_default_ledger()

    def _get_session(self) -> Session:
        return SessionLocal()

    def _ensure_default_ledger(self):
        session = self._get_session()
        try:
            default_ledger = session.query(LedgerModel).filter(
                LedgerModel.id == settings.DEFAULT_LEDGER_ID
            ).first()

            if not default_ledger:
                default_ledger = LedgerModel(
                    id=settings.DEFAULT_LEDGER_ID,
                    name='默认账本',
                    is_default=1
                )
                session.add(default_ledger)
                session.commit()

                default_budget = BudgetModel(
                    ledger_id=settings.DEFAULT_LEDGER_ID,
                    monthly_budget=settings.DEFAULT_MONTHLY_BUDGET,
                    category_budgets=settings.DEFAULT_CATEGORY_BUDGETS.copy()
                )
                session.add(default_budget)
                session.commit()
        except Exception as e:
            session.rollback()
            print(f"Error ensuring default ledger: {e}")
        finally:
            session.close()

    def _ledger_to_dict(self, ledger: LedgerModel) -> Dict[str, Any]:
        return {
            'id': ledger.id,
            'name': ledger.name,
            'created_at': ledger.created_at.isoformat() if ledger.created_at else datetime.now().isoformat(),
            'is_default': bool(ledger.is_default)
        }

    def _expense_to_dict(self, expense: ExpenseModel) -> Dict[str, Any]:
        return {
            'id': expense.id,
            '日期': expense.date.isoformat() if expense.date else '',
            '类别': expense.category,
            '金额': float(expense.amount) if expense.amount else 0.0,
            '币种': expense.currency,
            '支付方式': expense.payment_method,
            '地点': expense.location,
            '评分': expense.rating,
            '感受': expense.feeling,
            '备注': expense.note
        }

    def _budget_to_dict(self, budget: BudgetModel) -> Dict[str, Any]:
        category_budgets = budget.category_budgets or {}

        for category in settings.DEFAULT_CATEGORIES:
            if category not in category_budgets:
                category_budgets[category] = settings.DEFAULT_CATEGORY_BUDGETS.get(category, 0.0)

        return {
            'monthly_budget': float(budget.monthly_budget) if budget.monthly_budget else settings.DEFAULT_MONTHLY_BUDGET,
            'category_budgets': category_budgets,
            'last_updated': budget.last_updated.isoformat() if budget.last_updated else date.today().isoformat()
        }

    def load_ledgers(self) -> List[Dict[str, Any]]:
        session = self._get_session()
        try:
            ledgers = session.query(LedgerModel).order_by(LedgerModel.created_at).all()
            return [self._ledger_to_dict(l) for l in ledgers]
        finally:
            session.close()

    def save_ledgers(self, ledgers: List[Dict[str, Any]]):
        session = self._get_session()
        try:
            existing_ids = {l['id'] for l in ledgers}
            session.query(LedgerModel).filter(~LedgerModel.id.in_(existing_ids)).delete()

            for ledger_data in ledgers:
                ledger = session.query(LedgerModel).filter(
                    LedgerModel.id == ledger_data['id']
                ).first()

                if ledger:
                    ledger.name = ledger_data['name']
                    ledger.is_default = 1 if ledger_data.get('is_default') else 0
                else:
                    ledger = LedgerModel(
                        id=ledger_data['id'],
                        name=ledger_data['name'],
                        is_default=1 if ledger_data.get('is_default') else 0,
                        created_at=datetime.fromisoformat(ledger_data['created_at']) if 'created_at' in ledger_data else datetime.now()
                    )
                    session.add(ledger)

            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

    def create_ledger(self, name: str) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
        session = self._get_session()
        try:
            existing = session.query(LedgerModel).filter(LedgerModel.name == name).first()
            if existing:
                return None, "账本名称已存在"

            new_ledger_id = str(uuid.uuid4())[:8]
            new_ledger = LedgerModel(
                id=new_ledger_id,
                name=name,
                is_default=0
            )
            session.add(new_ledger)

            new_budget = BudgetModel(
                ledger_id=new_ledger_id,
                monthly_budget=settings.DEFAULT_MONTHLY_BUDGET,
                category_budgets=settings.DEFAULT_CATEGORY_BUDGETS.copy()
            )
            session.add(new_budget)

            session.commit()
            return self._ledger_to_dict(new_ledger), None
        except Exception as e:
            session.rollback()
            return None, str(e)
        finally:
            session.close()

    def delete_ledger(self, ledger_id: str) -> Tuple[bool, Optional[str]]:
        if ledger_id == settings.DEFAULT_LEDGER_ID:
            return False, "默认账本不可删除"

        session = self._get_session()
        try:
            ledger = session.query(LedgerModel).filter(
                LedgerModel.id == ledger_id
            ).first()

            if not ledger:
                return False, "账本不存在"

            session.delete(ledger)
            session.commit()
            return True, None
        except Exception as e:
            session.rollback()
            return False, str(e)
        finally:
            session.close()

    def load_data(self, ledger_id: str = None) -> pd.DataFrame:
        if ledger_id is None:
            ledger_id = settings.DEFAULT_LEDGER_ID

        session = self._get_session()
        try:
            expenses = session.query(ExpenseModel).filter(
                ExpenseModel.ledger_id == ledger_id
            ).order_by(ExpenseModel.id).all()

            if not expenses:
                return pd.DataFrame(columns=[
                    'id', '日期', '类别', '金额', '币种', '支付方式',
                    '地点', '评分', '感受', '备注'
                ])

            data = []
            for expense in expenses:
                data.append({
                    'id': expense.id,
                    '日期': expense.date,
                    '类别': expense.category,
                    '金额': expense.amount,
                    '币种': expense.currency,
                    '支付方式': expense.payment_method,
                    '地点': expense.location,
                    '评分': expense.rating,
                    '感受': expense.feeling,
                    '备注': expense.note
                })

            df = pd.DataFrame(data)
            return df
        finally:
            session.close()

    def save_data(self, df: pd.DataFrame, ledger_id: str = None):
        if ledger_id is None:
            ledger_id = settings.DEFAULT_LEDGER_ID

        session = self._get_session()
        try:
            session.query(ExpenseModel).filter(
                ExpenseModel.ledger_id == ledger_id
            ).delete()

            for _, row in df.iterrows():
                expense = ExpenseModel(
                    ledger_id=ledger_id,
                    date=row['日期'] if pd.notna(row['日期']) else date.today(),
                    category=row['类别'] if pd.notna(row['类别']) else '其他支出',
                    amount=float(row['金额']) if pd.notna(row['金额']) else 0.0,
                    currency=row.get('币种', settings.DEFAULT_CURRENCY) if pd.notna(row.get('币种')) else settings.DEFAULT_CURRENCY,
                    payment_method=row.get('支付方式', '其他') if pd.notna(row.get('支付方式')) else '其他',
                    location=row.get('地点', '') if pd.notna(row.get('地点')) else '',
                    rating=int(row.get('评分', 3)) if pd.notna(row.get('评分')) else 3,
                    feeling=row.get('感受', '') if pd.notna(row.get('感受')) else '',
                    note=row.get('备注', '') if pd.notna(row.get('备注')) else ''
                )
                session.add(expense)

            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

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
        if ledger_id is None:
            ledger_id = settings.DEFAULT_LEDGER_ID

        session = self._get_session()
        try:
            expense = ExpenseModel(
                ledger_id=ledger_id,
                date=date_val,
                category=category,
                amount=amount,
                currency=currency,
                payment_method=payment_method,
                location=location,
                rating=rating,
                feeling=feeling,
                note=note
            )
            session.add(expense)
            session.commit()
            return expense.id
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

    def update_expense(
        self,
        expense_id: int,
        updates: Dict[str, Any],
        ledger_id: str = None
    ) -> bool:
        if ledger_id is None:
            ledger_id = settings.DEFAULT_LEDGER_ID

        session = self._get_session()
        try:
            expense = session.query(ExpenseModel).filter(
                ExpenseModel.id == expense_id,
                ExpenseModel.ledger_id == ledger_id
            ).first()

            if not expense:
                return False

            field_mapping = {
                '日期': 'date',
                '类别': 'category',
                '金额': 'amount',
                '币种': 'currency',
                '支付方式': 'payment_method',
                '地点': 'location',
                '评分': 'rating',
                '感受': 'feeling',
                '备注': 'note'
            }

            for key, value in updates.items():
                if value is not None:
                    db_field = field_mapping.get(key)
                    if db_field and hasattr(expense, db_field):
                        setattr(expense, db_field, value)

            session.commit()
            return True
        except Exception as e:
            session.rollback()
            print(f"Error updating expense: {e}")
            return False
        finally:
            session.close()

    def delete_expense(self, expense_id: int, ledger_id: str = None) -> bool:
        if ledger_id is None:
            ledger_id = settings.DEFAULT_LEDGER_ID

        session = self._get_session()
        try:
            expense = session.query(ExpenseModel).filter(
                ExpenseModel.id == expense_id,
                ExpenseModel.ledger_id == ledger_id
            ).first()

            if not expense:
                return False

            session.delete(expense)
            session.commit()
            return True
        except Exception as e:
            session.rollback()
            return False
        finally:
            session.close()

    def load_full_budget(self, ledger_id: str = None) -> Dict[str, Any]:
        if ledger_id is None:
            ledger_id = settings.DEFAULT_LEDGER_ID

        session = self._get_session()
        try:
            budget = session.query(BudgetModel).filter(
                BudgetModel.ledger_id == ledger_id
            ).first()

            if not budget:
                return {
                    'monthly_budget': settings.DEFAULT_MONTHLY_BUDGET,
                    'category_budgets': settings.DEFAULT_CATEGORY_BUDGETS.copy(),
                    'last_updated': date.today().isoformat()
                }

            return self._budget_to_dict(budget)
        finally:
            session.close()

    def save_full_budget(self, budget_data: Dict[str, Any], ledger_id: str = None):
        if ledger_id is None:
            ledger_id = settings.DEFAULT_LEDGER_ID

        session = self._get_session()
        try:
            budget = session.query(BudgetModel).filter(
                BudgetModel.ledger_id == ledger_id
            ).first()

            if budget:
                if 'monthly_budget' in budget_data:
                    budget.monthly_budget = budget_data['monthly_budget']
                if 'category_budgets' in budget_data:
                    budget.category_budgets = budget_data['category_budgets']
            else:
                budget = BudgetModel(
                    ledger_id=ledger_id,
                    monthly_budget=budget_data.get('monthly_budget', settings.DEFAULT_MONTHLY_BUDGET),
                    category_budgets=budget_data.get('category_budgets', settings.DEFAULT_CATEGORY_BUDGETS.copy())
                )
                session.add(budget)

            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

    def get_overview_stats(self, ledger_id: str = None) -> Dict[str, Any]:
        if ledger_id is None:
            ledger_id = settings.DEFAULT_LEDGER_ID

        today = date.today()
        this_month_start = date(today.year, today.month, 1)

        session = self._get_session()
        try:
            today_query = session.query(
                func.sum(ExpenseModel.amount).label('total'),
                func.count(ExpenseModel.id).label('count')
            ).filter(
                ExpenseModel.ledger_id == ledger_id,
                ExpenseModel.date == today
            ).first()

            today_amount = float(today_query.total) if today_query.total else 0.0
            today_count = today_query.count if today_query.count else 0

            month_query = session.query(
                func.sum(ExpenseModel.amount).label('total'),
                func.count(ExpenseModel.id).label('count')
            ).filter(
                ExpenseModel.ledger_id == ledger_id,
                ExpenseModel.date >= this_month_start
            ).first()

            this_month_amount = float(month_query.total) if month_query.total else 0.0
            this_month_count = month_query.count if month_query.count else 0

            total_query = session.query(
                func.sum(ExpenseModel.amount).label('total'),
                func.count(ExpenseModel.id).label('count'),
                func.count(func.distinct(ExpenseModel.date)).label('days')
            ).filter(
                ExpenseModel.ledger_id == ledger_id
            ).first()

            total_amount = float(total_query.total) if total_query.total else 0.0
            total_count = total_query.count if total_query.count else 0
            days_with_spending = total_query.days if total_query.days else 0

            avg_per_day = total_amount / days_with_spending if days_with_spending > 0 else 0

            budget = self.load_full_budget(ledger_id)
            total_budget = budget.get('monthly_budget', settings.DEFAULT_MONTHLY_BUDGET)
            remaining = max(total_budget - this_month_amount, 0)
            budget_percentage = (this_month_amount / total_budget) * 100 if total_budget > 0 else 0

            return {
                '今日消费': today_amount,
                '今日笔数': today_count,
                '本月消费': this_month_amount,
                '本月笔数': this_month_count,
                '累计消费': total_amount,
                '累计笔数': total_count,
                '日均消费': avg_per_day,
                '总预算': total_budget,
                '剩余预算': remaining,
                '预算使用率': budget_percentage
            }
        finally:
            session.close()

    def get_category_stats(self, ledger_id: str = None) -> List[Dict[str, Any]]:
        if ledger_id is None:
            ledger_id = settings.DEFAULT_LEDGER_ID

        session = self._get_session()
        try:
            results = session.query(
                ExpenseModel.category,
                func.sum(ExpenseModel.amount).label('总金额'),
                func.count(ExpenseModel.id).label('消费次数')
            ).filter(
                ExpenseModel.ledger_id == ledger_id
            ).group_by(
                ExpenseModel.category
            ).order_by(
                func.sum(ExpenseModel.amount).desc()
            ).all()

            return [
                {
                    '类别': r.category,
                    '总金额': float(r.总金额) if r.总金额 else 0.0,
                    '消费次数': r.消费次数 if r.消费次数 else 0
                }
                for r in results
            ]
        finally:
            session.close()

    def get_payment_stats(self, ledger_id: str = None) -> List[Dict[str, Any]]:
        if ledger_id is None:
            ledger_id = settings.DEFAULT_LEDGER_ID

        session = self._get_session()
        try:
            results = session.query(
                ExpenseModel.payment_method,
                func.sum(ExpenseModel.amount).label('总金额'),
                func.count(ExpenseModel.id).label('消费次数')
            ).filter(
                ExpenseModel.ledger_id == ledger_id
            ).group_by(
                ExpenseModel.payment_method
            ).all()

            return [
                {
                    '支付方式': r.payment_method,
                    '总金额': float(r.总金额) if r.总金额 else 0.0,
                    '消费次数': r.消费次数 if r.消费次数 else 0
                }
                for r in results
            ]
        finally:
            session.close()

    def get_daily_stats(
        self,
        start_date: date = None,
        end_date: date = None,
        ledger_id: str = None
    ) -> List[Dict[str, Any]]:
        if ledger_id is None:
            ledger_id = settings.DEFAULT_LEDGER_ID

        session = self._get_session()
        try:
            query = session.query(
                ExpenseModel.date,
                func.sum(ExpenseModel.amount).label('消费金额'),
                func.count(ExpenseModel.id).label('消费笔数')
            ).filter(
                ExpenseModel.ledger_id == ledger_id
            )

            if start_date:
                query = query.filter(ExpenseModel.date >= start_date)
            if end_date:
                query = query.filter(ExpenseModel.date <= end_date)

            results = query.group_by(
                ExpenseModel.date
            ).order_by(
                ExpenseModel.date
            ).all()

            return [
                {
                    '日期': r.date,
                    '消费金额': float(r.消费金额) if r.消费金额 else 0.0,
                    '消费笔数': r.消费笔数 if r.消费笔数 else 0
                }
                for r in results
            ]
        finally:
            session.close()

    def get_monthly_stats(
        self,
        ledger_id: str = None
    ) -> List[Dict[str, Any]]:
        if ledger_id is None:
            ledger_id = settings.DEFAULT_LEDGER_ID

        session = self._get_session()
        try:
            from sqlalchemy import extract

            results = session.query(
                extract('year', ExpenseModel.date).label('year'),
                extract('month', ExpenseModel.date).label('month'),
                func.sum(ExpenseModel.amount).label('消费金额')
            ).filter(
                ExpenseModel.ledger_id == ledger_id
            ).group_by(
                'year', 'month'
            ).order_by(
                'year', 'month'
            ).all()

            return [
                {
                    '月份': f"{int(r.year)}-{int(r.month):02d}",
                    '消费金额': float(r.消费金额) if r.消费金额 else 0.0
                }
                for r in results
            ]
        finally:
            session.close()


data_handler = DataHandler()
