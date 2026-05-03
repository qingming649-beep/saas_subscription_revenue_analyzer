from datetime import datetime, timedelta
from typing import List, Dict, Optional
from collections import defaultdict
from models import Subscription


class RevenueStatistics:
    def __init__(self, subscriptions: List[Subscription]):
        self.subscriptions = subscriptions
    
    def calculate_mrr(self, as_of: datetime = None) -> float:
        if as_of is None:
            as_of = datetime.now()
        
        active_subscriptions = [
            sub for sub in self.subscriptions 
            if sub.is_active(as_of)
        ]
        
        mrr = sum(sub.monthly_fee for sub in active_subscriptions)
        return mrr
    
    def calculate_arpu(self, as_of: datetime = None) -> float:
        if as_of is None:
            as_of = datetime.now()
        
        active_subscriptions = [
            sub for sub in self.subscriptions 
            if sub.is_active(as_of)
        ]
        
        if not active_subscriptions:
            return 0.0
        
        total_mrr = sum(sub.monthly_fee for sub in active_subscriptions)
        return total_mrr / len(active_subscriptions)
    
    def calculate_churn_rate(self, days: int = 30, as_of: datetime = None) -> float:
        if as_of is None:
            as_of = datetime.now()
        
        start_date = as_of - timedelta(days=days)
        
        active_at_start = [
            sub for sub in self.subscriptions
            if self._was_active(sub, start_date)
        ]
        
        churned = [
            sub for sub in active_at_start
            if not sub.is_active(as_of) and (
                sub.cancel_date and start_date <= sub.cancel_date <= as_of
            )
        ]
        
        if not active_at_start:
            return 0.0
        
        return len(churned) / len(active_at_start)
    
    def calculate_renewal_rate(self, days: int = 30, as_of: datetime = None) -> float:
        if as_of is None:
            as_of = datetime.now()
        
        start_date = as_of - timedelta(days=days)
        
        renewals_due = [
            sub for sub in self.subscriptions
            if sub.renewal_date and start_date <= sub.renewal_date <= as_of
        ]
        
        renewed = [
            sub for sub in renewals_due
            if sub.payment_status == "已付款" and sub.is_active(as_of)
        ]
        
        if not renewals_due:
            return 0.0
        
        return len(renewed) / len(renewals_due)
    
    def calculate_plan_revenue_distribution(self, as_of: datetime = None) -> Dict[str, Dict]:
        if as_of is None:
            as_of = datetime.now()
        
        active_subscriptions = [
            sub for sub in self.subscriptions 
            if sub.is_active(as_of)
        ]
        
        plan_data = defaultdict(lambda: {"count": 0, "revenue": 0.0})
        
        for sub in active_subscriptions:
            plan_data[sub.plan_type]["count"] += 1
            plan_data[sub.plan_type]["revenue"] += sub.monthly_fee
        
        total_revenue = sum(data["revenue"] for data in plan_data.values())
        
        result = {}
        for plan, data in plan_data.items():
            result[plan] = {
                "count": data["count"],
                "revenue": data["revenue"],
                "percentage": (data["revenue"] / total_revenue) if total_revenue > 0 else 0.0
            }
        
        return result
    
    def calculate_source_churn_rate(self, days: int = 30, as_of: datetime = None) -> Dict[str, float]:
        if as_of is None:
            as_of = datetime.now()
        
        start_date = as_of - timedelta(days=days)
        
        source_data = defaultdict(lambda: {"active_at_start": 0, "churned": 0})
        
        for sub in self.subscriptions:
            if self._was_active(sub, start_date):
                source_data[sub.customer_source]["active_at_start"] += 1
                
                if not sub.is_active(as_of) and (
                    sub.cancel_date and start_date <= sub.cancel_date <= as_of
                ):
                    source_data[sub.customer_source]["churned"] += 1
        
        result = {}
        for source, data in source_data.items():
            if data["active_at_start"] > 0:
                result[source] = data["churned"] / data["active_at_start"]
            else:
                result[source] = 0.0
        
        return result
    
    def get_active_customers_count(self, as_of: datetime = None) -> int:
        if as_of is None:
            as_of = datetime.now()
        
        return sum(1 for sub in self.subscriptions if sub.is_active(as_of))
    
    def get_churned_customers_count(self, days: int = 30, as_of: datetime = None) -> int:
        if as_of is None:
            as_of = datetime.now()
        
        start_date = as_of - timedelta(days=days)
        
        churned = [
            sub for sub in self.subscriptions
            if sub.cancel_date and start_date <= sub.cancel_date <= as_of
        ]
        
        return len(churned)
    
    def _was_active(self, sub: Subscription, as_of: datetime) -> bool:
        if sub.cancel_date and sub.cancel_date <= as_of:
            return False
        
        if sub.start_date > as_of:
            return False
        
        if sub.renewal_date and sub.renewal_date < as_of:
            return False
        
        return True
