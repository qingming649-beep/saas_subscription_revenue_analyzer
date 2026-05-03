from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from collections import defaultdict
from models import Subscription
from statistics import RevenueStatistics


class Anomaly:
    def __init__(self, anomaly_type: str, severity: str, description: str, details: Dict = None):
        self.anomaly_type = anomaly_type
        self.severity = severity
        self.description = description
        self.details = details or {}


class AnomalyDetector:
    def __init__(self, subscriptions: List[Subscription]):
        self.subscriptions = subscriptions
        self.stats = RevenueStatistics(subscriptions)
    
    def detect_high_value_customers_expiring_soon(
        self, 
        days_threshold: int = 7, 
        fee_threshold: float = 200.0,
        as_of: datetime = None
    ) -> List[Anomaly]:
        if as_of is None:
            as_of = datetime.now()
        
        anomalies = []
        
        for sub in self.subscriptions:
            if sub.monthly_fee >= fee_threshold and sub.is_renewal_soon(days_threshold, as_of):
                if sub.payment_status != "已付款":
                    days_until = (sub.renewal_date - as_of).days if sub.renewal_date else 0
                    anomaly = Anomaly(
                        anomaly_type="大客户即将到期未续费",
                        severity="high",
                        description=f"高价值客户 '{sub.customer_name}' ({sub.plan_type}) 将于 {days_until} 天后到期，但尚未续费",
                        details={
                            "customer": sub.customer_name,
                            "plan": sub.plan_type,
                            "monthly_fee": sub.monthly_fee,
                            "renewal_date": sub.renewal_date.isoformat() if sub.renewal_date else None,
                            "payment_status": sub.payment_status,
                            "source": sub.customer_source
                        }
                    )
                    anomalies.append(anomaly)
        
        return anomalies
    
    def detect_payment_failures_concentration(
        self,
        failure_threshold: int = 2,
        days_threshold: int = 7,
        as_of: datetime = None
    ) -> List[Anomaly]:
        if as_of is None:
            as_of = datetime.now()
        
        anomalies = []
        
        payment_failures = [
            sub for sub in self.subscriptions
            if sub.payment_status == "付款失败" and sub.is_active(as_of)
        ]
        
        if len(payment_failures) >= failure_threshold:
            anomaly = Anomaly(
                anomaly_type="付款失败集中出现",
                severity="medium" if len(payment_failures) < 5 else "high",
                description=f"发现 {len(payment_failures)} 个付款失败的订阅，需要关注",
                details={
                    "count": len(payment_failures),
                    "affected_customers": [
                        {
                            "customer": sub.customer_name,
                            "plan": sub.plan_type,
                            "monthly_fee": sub.monthly_fee,
                            "source": sub.customer_source
                        }
                        for sub in payment_failures
                    ]
                }
            )
            anomalies.append(anomaly)
            
            source_failures = defaultdict(list)
            for sub in payment_failures:
                source_failures[sub.customer_source].append(sub)
            
            for source, failures in source_failures.items():
                if len(failures) >= 2:
                    anomaly = Anomaly(
                        anomaly_type="特定来源付款失败集中",
                        severity="medium",
                        description=f"来源 '{source}' 有 {len(failures)} 个付款失败的订阅",
                        details={
                            "source": source,
                            "count": len(failures),
                            "affected_customers": [sub.customer_name for sub in failures]
                        }
                    )
                    anomalies.append(anomaly)
        
        return anomalies
    
    def detect_high_churn_sources(
        self,
        churn_threshold: float = 0.3,
        days: int = 30,
        as_of: datetime = None
    ) -> List[Anomaly]:
        if as_of is None:
            as_of = datetime.now()
        
        anomalies = []
        
        source_churn_rates = self.stats.calculate_source_churn_rate(days, as_of)
        overall_churn_rate = self.stats.calculate_churn_rate(days, as_of)
        
        for source, churn_rate in source_churn_rates.items():
            if churn_rate >= churn_threshold:
                anomaly = Anomaly(
                    anomaly_type="来源客户流失率偏高",
                    severity="high" if churn_rate >= 0.5 else "medium",
                    description=f"来源 '{source}' 的流失率为 {churn_rate:.1%}，超过阈值 {churn_threshold:.1%}",
                    details={
                        "source": source,
                        "churn_rate": churn_rate,
                        "overall_churn_rate": overall_churn_rate,
                        "threshold": churn_threshold
                    }
                )
                anomalies.append(anomaly)
        
        return anomalies
    
    def detect_expired_subscriptions_not_canceled(
        self,
        days_overdue: int = 3,
        as_of: datetime = None
    ) -> List[Anomaly]:
        if as_of is None:
            as_of = datetime.now()
        
        anomalies = []
        
        for sub in self.subscriptions:
            if sub.renewal_date and sub.renewal_date < as_of:
                days_overdue_count = (as_of - sub.renewal_date).days
                if days_overdue_count >= days_overdue and not sub.cancel_date:
                    anomaly = Anomaly(
                        anomaly_type="订阅已过期但未取消",
                        severity="medium",
                        description=f"客户 '{sub.customer_name}' 的订阅已过期 {days_overdue_count} 天，但尚未取消",
                        details={
                            "customer": sub.customer_name,
                            "plan": sub.plan_type,
                            "monthly_fee": sub.monthly_fee,
                            "renewal_date": sub.renewal_date.isoformat() if sub.renewal_date else None,
                            "days_overdue": days_overdue_count,
                            "payment_status": sub.payment_status
                        }
                    )
                    anomalies.append(anomaly)
        
        return anomalies
    
    def detect_all_anomalies(
        self,
        days_threshold: int = 7,
        fee_threshold: float = 200.0,
        failure_threshold: int = 2,
        churn_threshold: float = 0.3,
        churn_days: int = 30,
        as_of: datetime = None
    ) -> List[Anomaly]:
        if as_of is None:
            as_of = datetime.now()
        
        anomalies = []
        
        anomalies.extend(self.detect_high_value_customers_expiring_soon(
            days_threshold=days_threshold,
            fee_threshold=fee_threshold,
            as_of=as_of
        ))
        
        anomalies.extend(self.detect_payment_failures_concentration(
            failure_threshold=failure_threshold,
            days_threshold=days_threshold,
            as_of=as_of
        ))
        
        anomalies.extend(self.detect_high_churn_sources(
            churn_threshold=churn_threshold,
            days=churn_days,
            as_of=as_of
        ))
        
        anomalies.extend(self.detect_expired_subscriptions_not_canceled(
            days_overdue=3,
            as_of=as_of
        ))
        
        return anomalies
    
    def get_anomalies_by_severity(self, anomalies: List[Anomaly]) -> Dict[str, List[Anomaly]]:
        result = {
            "high": [],
            "medium": [],
            "low": []
        }
        
        for anomaly in anomalies:
            if anomaly.severity in result:
                result[anomaly.severity].append(anomaly)
        
        return result
