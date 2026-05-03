from datetime import datetime
from typing import List, Dict, Any
from models import Subscription
from statistics import RevenueStatistics
from anomaly_detector import AnomalyDetector, Anomaly


class ReportGenerator:
    def __init__(self, subscriptions: List[Subscription]):
        self.subscriptions = subscriptions
        self.stats = RevenueStatistics(subscriptions)
        self.detector = AnomalyDetector(subscriptions)
    
    def generate_text_report(self, as_of: datetime = None) -> str:
        if as_of is None:
            as_of = datetime.now()
        
        report = []
        report.append("=" * 70)
        report.append("SaaS 订阅收入分析报告")
        report.append(f"生成时间: {as_of.strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("=" * 70)
        report.append("")
        
        report.append("【一、核心收入指标】")
        report.append("-" * 70)
        mrr = self.stats.calculate_mrr(as_of)
        arpu = self.stats.calculate_arpu(as_of)
        active_customers = self.stats.get_active_customers_count(as_of)
        churned_30d = self.stats.get_churned_customers_count(30, as_of)
        churn_rate_30d = self.stats.calculate_churn_rate(30, as_of)
        renewal_rate_30d = self.stats.calculate_renewal_rate(30, as_of)
        
        report.append(f"  月度经常性收入 (MRR):    ¥{mrr:,.2f}")
        report.append(f"  每用户平均收入 (ARPU):    ¥{arpu:,.2f}")
        report.append(f"  活跃客户数量:              {active_customers} 个")
        report.append("")
        report.append(f"  30天流失客户数:            {churned_30d} 个")
        report.append(f"  30天客户流失率:            {churn_rate_30d:.1%}")
        report.append(f"  30天客户续费率:            {renewal_rate_30d:.1%}")
        report.append("")
        
        report.append("【二、套餐收入占比】")
        report.append("-" * 70)
        plan_distribution = self.stats.calculate_plan_revenue_distribution(as_of)
        
        if plan_distribution:
            for plan, data in plan_distribution.items():
                report.append(f"  {plan}:")
                report.append(f"    客户数量:    {data['count']} 个")
                report.append(f"    收入金额:    ¥{data['revenue']:,.2f}")
                report.append(f"    收入占比:    {data['percentage']:.1%}")
                report.append("")
        else:
            report.append("  暂无活跃套餐数据")
            report.append("")
        
        report.append("【三、客户来源分布（活跃客户）】")
        report.append("-" * 70)
        source_distribution = self._get_source_distribution(as_of)
        
        if source_distribution:
            total = sum(source_distribution.values())
            for source, count in source_distribution.items():
                percentage = (count / total) if total > 0 else 0
                report.append(f"  {source}: {count} 个 ({percentage:.1%})")
            report.append("")
        else:
            report.append("  暂无客户来源数据")
            report.append("")
        
        report.append("【四、异常检测】")
        report.append("-" * 70)
        
        anomalies = self.detector.detect_all_anomalies(as_of=as_of)
        anomalies_by_severity = self.detector.get_anomalies_by_severity(anomalies)
        
        if not anomalies:
            report.append("  未检测到异常")
            report.append("")
        else:
            for severity in ["high", "medium", "low"]:
                severity_anomalies = anomalies_by_severity.get(severity, [])
                if severity_anomalies:
                    severity_name = {
                        "high": "【高危】",
                        "medium": "【中危】",
                        "low": "【低危】"
                    }.get(severity, severity)
                    
                    report.append(f"  {severity_name} (共 {len(severity_anomalies)} 项):")
                    report.append("")
                    
                    for i, anomaly in enumerate(severity_anomalies, 1):
                        report.append(f"    {i}. [{anomaly.anomaly_type}]")
                        report.append(f"       {anomaly.description}")
                        
                        if anomaly.details:
                            report.append(f"       详情: {self._format_details(anomaly.details)}")
                        report.append("")
        
        report.append("=" * 70)
        report.append("报告结束")
        report.append("=" * 70)
        
        return "\n".join(report)
    
    def generate_dict_report(self, as_of: datetime = None) -> Dict[str, Any]:
        if as_of is None:
            as_of = datetime.now()
        
        anomalies = self.detector.detect_all_anomalies(as_of=as_of)
        anomalies_by_severity = self.detector.get_anomalies_by_severity(anomalies)
        
        report_dict = {
            "report_info": {
                "generated_at": as_of.isoformat(),
                "total_subscriptions": len(self.subscriptions)
            },
            "core_metrics": {
                "mrr": self.stats.calculate_mrr(as_of),
                "arpu": self.stats.calculate_arpu(as_of),
                "active_customers": self.stats.get_active_customers_count(as_of),
                "churned_30d": self.stats.get_churned_customers_count(30, as_of),
                "churn_rate_30d": self.stats.calculate_churn_rate(30, as_of),
                "renewal_rate_30d": self.stats.calculate_renewal_rate(30, as_of)
            },
            "plan_distribution": self.stats.calculate_plan_revenue_distribution(as_of),
            "source_distribution": self._get_source_distribution(as_of),
            "anomalies": {
                "total_count": len(anomalies),
                "by_severity": {
                    "high": self._anomalies_to_dicts(anomalies_by_severity.get("high", [])),
                    "medium": self._anomalies_to_dicts(anomalies_by_severity.get("medium", [])),
                    "low": self._anomalies_to_dicts(anomalies_by_severity.get("low", []))
                }
            }
        }
        
        return report_dict
    
    def _get_source_distribution(self, as_of: datetime) -> Dict[str, int]:
        from collections import defaultdict
        
        source_counts = defaultdict(int)
        active_subs = [sub for sub in self.subscriptions if sub.is_active(as_of)]
        
        for sub in active_subs:
            source_counts[sub.customer_source] += 1
        
        return dict(source_counts)
    
    def _format_details(self, details: Dict) -> str:
        formatted = []
        for key, value in details.items():
            if isinstance(value, list):
                formatted.append(f"{key}: {len(value)} 项")
            elif isinstance(value, float):
                formatted.append(f"{key}: {value:.2f}")
            else:
                formatted.append(f"{key}: {value}")
        return "; ".join(formatted)
    
    def _anomalies_to_dicts(self, anomalies: List[Anomaly]) -> List[Dict]:
        return [
            {
                "type": anomaly.anomaly_type,
                "severity": anomaly.severity,
                "description": anomaly.description,
                "details": anomaly.details
            }
            for anomaly in anomalies
        ]
