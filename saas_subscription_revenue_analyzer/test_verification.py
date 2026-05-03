#!/usr/bin/env python3
"""
SaaS 订阅收入分析工具 - 逐项验证测试
用于验证核心指标和异常检测的计算是否正确
"""

import sys
from datetime import datetime
from sample_data import generate_sample_subscriptions
from statistics import RevenueStatistics
from anomaly_detector import AnomalyDetector, Anomaly


class TestResult:
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.errors = []
    
    def add_pass(self, test_name: str):
        self.passed += 1
        print(f"  [✓] 通过: {test_name}")
    
    def add_fail(self, test_name: str, expected: str, actual: str):
        self.failed += 1
        error_msg = f"[✗] 失败: {test_name}\n      期望: {expected}\n      实际: {actual}"
        self.errors.append(error_msg)
        print(f"  {error_msg}")
    
    def add_info(self, message: str):
        print(f"  [i] {message}")
    
    def print_summary(self):
        print("\n" + "=" * 70)
        print("测试结果汇总")
        print("=" * 70)
        print(f"  总计: {self.passed + self.failed} 项")
        print(f"  通过: {self.passed} 项")
        print(f"  失败: {self.failed} 项")
        
        if self.errors:
            print("\n  失败详情:")
            for error in self.errors:
                print(f"    {error}")
        
        print("=" * 70)
        return self.failed == 0


def assert_float_equal(test_name: str, actual: float, expected: float, result: TestResult, tolerance: float = 0.01):
    if abs(actual - expected) < tolerance:
        result.add_pass(test_name)
    else:
        result.add_fail(test_name, f"{expected:.4f}", f"{actual:.4f}")


def assert_int_equal(test_name: str, actual: int, expected: int, result: TestResult):
    if actual == expected:
        result.add_pass(test_name)
    else:
        result.add_fail(test_name, str(expected), str(actual))


def test_core_metrics(stats: RevenueStatistics, result: TestResult):
    print("\n【一、核心指标验证】")
    print("-" * 70)
    
    expected_mrr = 6488.0
    expected_active_customers = 12
    expected_arpu = 6488.0 / 12  # ≈ 540.6667
    expected_churn_rate_30d = 2.0 / 16.0  # 12.5%
    expected_renewal_rate_30d = 0.0 / 2.0  # 0%
    
    mrr = stats.calculate_mrr()
    assert_float_equal("MRR (月度经常性收入)", mrr, expected_mrr, result)
    
    active_customers = stats.get_active_customers_count()
    assert_int_equal("活跃客户数量", active_customers, expected_active_customers, result)
    
    arpu = stats.calculate_arpu()
    assert_float_equal("ARPU (每用户平均收入)", arpu, expected_arpu, result)
    
    churn_rate = stats.calculate_churn_rate(30)
    assert_float_equal("30天客户流失率", churn_rate, expected_churn_rate_30d, result)
    
    renewal_rate = stats.calculate_renewal_rate(30)
    assert_float_equal("30天客户续费率", renewal_rate, expected_renewal_rate_30d, result)
    
    result.add_info(f"详细计算:")
    result.add_info(f"  MRR = 基础版(¥297) + 专业版(¥1,196) + 企业版(¥4,995) = ¥{mrr:,.2f}")
    result.add_info(f"  ARPU = MRR(¥{mrr:,.2f}) / 活跃客户({active_customers}) = ¥{arpu:,.2f}")
    result.add_info(f"  30天流失率 = 流失数(2) / 期初活跃数(16) = {churn_rate:.1%}")
    result.add_info(f"  30天续费率 = 续订数(0) / 到期数(2) = {renewal_rate:.1%}")


def test_plan_distribution(stats: RevenueStatistics, result: TestResult):
    print("\n【二、套餐收入占比验证】")
    print("-" * 70)
    
    plan_distribution = stats.calculate_plan_revenue_distribution()
    
    basic = plan_distribution.get("基础版", {})
    pro = plan_distribution.get("专业版", {})
    enterprise = plan_distribution.get("企业版", {})
    
    assert_int_equal("基础版客户数量", basic.get("count", 0), 3, result)
    assert_float_equal("基础版收入金额", basic.get("revenue", 0), 297.0, result)
    assert_float_equal("基础版收入占比", basic.get("percentage", 0), 297.0/6488.0, result)
    
    assert_int_equal("专业版客户数量", pro.get("count", 0), 4, result)
    assert_float_equal("专业版收入金额", pro.get("revenue", 0), 1196.0, result)
    assert_float_equal("专业版收入占比", pro.get("percentage", 0), 1196.0/6488.0, result)
    
    assert_int_equal("企业版客户数量", enterprise.get("count", 0), 5, result)
    assert_float_equal("企业版收入金额", enterprise.get("revenue", 0), 4995.0, result)
    assert_float_equal("企业版收入占比", enterprise.get("percentage", 0), 4995.0/6488.0, result)
    
    result.add_info(f"详细分布:")
    result.add_info(f"  基础版: {basic.get('count', 0)}个客户, ¥{basic.get('revenue', 0):,.0f}, 占比 {basic.get('percentage', 0):.1%}")
    result.add_info(f"  专业版: {pro.get('count', 0)}个客户, ¥{pro.get('revenue', 0):,.0f}, 占比 {pro.get('percentage', 0):.1%}")
    result.add_info(f"  企业版: {enterprise.get('count', 0)}个客户, ¥{enterprise.get('revenue', 0):,.0f}, 占比 {enterprise.get('percentage', 0):.1%}")


def test_source_distribution(subscriptions, stats: RevenueStatistics, result: TestResult):
    print("\n【三、客户来源分布验证】")
    print("-" * 70)
    
    from collections import defaultdict
    source_counts = defaultdict(int)
    active_subs = [sub for sub in subscriptions if sub.is_active()]
    
    for sub in active_subs:
        source_counts[sub.customer_source] += 1
    
    expected_baidu = 4
    expected_referral = 2
    expected_organic = 1
    expected_sales = 5
    
    assert_int_equal("百度推广来源客户数", source_counts.get("百度推广", 0), expected_baidu, result)
    assert_int_equal("推荐来源客户数", source_counts.get("推荐", 0), expected_referral, result)
    assert_int_equal("官网注册来源客户数", source_counts.get("官网注册", 0), expected_organic, result)
    assert_int_equal("销售团队来源客户数", source_counts.get("销售团队", 0), expected_sales, result)
    
    total = len(active_subs)
    result.add_info(f"详细分布 (总计 {total} 个活跃客户):")
    for source, count in sorted(source_counts.items(), key=lambda x: -x[1]):
        percentage = count / total * 100
        result.add_info(f"  {source}: {count}个 ({percentage:.1f}%)")


def test_high_value_expiring_soon(detector: AnomalyDetector, result: TestResult):
    print("\n【四、异常检测验证 - 大客户即将到期未续费】")
    print("-" * 70)
    
    anomalies = detector.detect_high_value_customers_expiring_soon(
        days_threshold=7,
        fee_threshold=200.0
    )
    
    expected_count = 3
    assert_int_equal("高危异常数量", len(anomalies), expected_count, result)
    
    high_value_customers = set()
    for anomaly in anomalies:
        if anomaly.severity == "high":
            customer = anomaly.details.get("customer", "")
            high_value_customers.add(customer)
            result.add_info(f"  检测到: {customer} ({anomaly.details.get('plan', '')}, ¥{anomaly.details.get('monthly_fee', 0):,.0f})")
    
    expected_customers = {"南京网络科技", "滴滴出行", "拼多多"}
    if high_value_customers == expected_customers:
        result.add_pass("大客户名单验证")
    else:
        result.add_fail("大客户名单验证", str(expected_customers), str(high_value_customers))
    
    result.add_info(f"触发条件: 月费≥¥200, 7天内到期, 付款状态≠已付款")


def test_payment_failures(detector: AnomalyDetector, result: TestResult):
    print("\n【五、异常检测验证 - 付款失败集中出现】")
    print("-" * 70)
    
    anomalies = detector.detect_payment_failures_concentration(
        failure_threshold=2,
        days_threshold=7
    )
    
    general_anomalies = [a for a in anomalies if a.anomaly_type == "付款失败集中出现"]
    source_anomalies = [a for a in anomalies if a.anomaly_type == "特定来源付款失败集中"]
    
    expected_general = 1
    expected_source = 1
    
    assert_int_equal("付款失败集中异常数", len(general_anomalies), expected_general, result)
    assert_int_equal("特定来源付款失败异常数", len(source_anomalies), expected_source, result)
    
    if general_anomalies:
        count = general_anomalies[0].details.get("count", 0)
        assert_int_equal("付款失败客户数", count, 3, result)
        result.add_info(f"  检测到 {count} 个付款失败的订阅")
    
    if source_anomalies:
        source = source_anomalies[0].details.get("source", "")
        count = source_anomalies[0].details.get("count", 0)
        if source == "百度推广" and count == 2:
            result.add_pass("特定来源付款失败验证")
            result.add_info(f"  来源 '百度推广' 有 {count} 个付款失败")
        else:
            result.add_fail("特定来源付款失败验证", "百度推广(2个)", f"{source}({count}个)")
    
    result.add_info(f"触发条件: ≥2个付款失败触发集中警告")


def test_high_churn_sources(detector: AnomalyDetector, result: TestResult):
    print("\n【六、异常检测验证 - 来源客户流失率偏高】")
    print("-" * 70)
    
    anomalies = detector.detect_high_churn_sources(
        churn_threshold=0.3,
        days=30
    )
    
    expected_count = 1
    assert_int_equal("高流失率来源异常数", len(anomalies), expected_count, result)
    
    if anomalies:
        source = anomalies[0].details.get("source", "")
        churn_rate = anomalies[0].details.get("churn_rate", 0)
        
        if source == "百度推广":
            result.add_pass("高流失率来源验证")
        else:
            result.add_fail("高流失率来源验证", "百度推广", source)
        
        expected_churn_rate = 2.0 / 6.0  # 百度推广期初6个，流失2个
        assert_float_equal("百度推广流失率", churn_rate, expected_churn_rate, result, tolerance=0.01)
        
        result.add_info(f"  来源 '{source}' 流失率: {churn_rate:.1%}")
        result.add_info(f"  详细计算: 流失数(2) / 期初活跃数(6) = {churn_rate:.1%}")
    
    result.add_info(f"触发条件: 流失率≥30%")


def test_expired_not_canceled(detector: AnomalyDetector, result: TestResult):
    print("\n【七、异常检测验证 - 订阅已过期但未取消】")
    print("-" * 70)
    
    anomalies = detector.detect_expired_subscriptions_not_canceled(
        days_overdue=3
    )
    
    expected_count = 2
    assert_int_equal("过期未取消异常数", len(anomalies), expected_count, result)
    
    expired_customers = set()
    for anomaly in anomalies:
        customer = anomaly.details.get("customer", "")
        days_overdue = anomaly.details.get("days_overdue", 0)
        expired_customers.add(customer)
        result.add_info(f"  检测到: {customer} - 已过期 {days_overdue} 天")
    
    expected_customers = {"成都软件开发工作室", "腾讯科技"}
    if expired_customers == expected_customers:
        result.add_pass("过期未取消客户名单验证")
    else:
        result.add_fail("过期未取消客户名单验证", str(expected_customers), str(expired_customers))
    
    result.add_info(f"触发条件: 过期≥3天且无取消时间")


def test_all_anomalies_summary(detector: AnomalyDetector, result: TestResult):
    print("\n【八、异常检测汇总验证】")
    print("-" * 70)
    
    all_anomalies = detector.detect_all_anomalies()
    anomalies_by_severity = detector.get_anomalies_by_severity(all_anomalies)
    
    high_count = len(anomalies_by_severity.get("high", []))
    medium_count = len(anomalies_by_severity.get("medium", []))
    total_count = len(all_anomalies)
    
    expected_high = 3
    expected_medium = 5
    expected_total = 8
    
    assert_int_equal("高危异常总数", high_count, expected_high, result)
    assert_int_equal("中危异常总数", medium_count, expected_medium, result)
    assert_int_equal("异常总计", total_count, expected_total, result)
    
    result.add_info(f"异常汇总:")
    result.add_info(f"  高危异常: {high_count} 项 (大客户即将到期未续费)")
    result.add_info(f"  中危异常: {medium_count} 项")
    result.add_info(f"    - 付款失败集中出现: 1项")
    result.add_info(f"    - 特定来源付款失败集中: 1项")
    result.add_info(f"    - 来源客户流失率偏高: 1项")
    result.add_info(f"    - 订阅已过期但未取消: 2项")
    result.add_info(f"  总计: {total_count} 项异常")


def main():
    print("=" * 70)
    print("SaaS 订阅收入分析工具 - 逐项验证测试")
    print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)
    
    print("\n>>> 加载示例数据...")
    subscriptions = generate_sample_subscriptions()
    print(f"    已加载 {len(subscriptions)} 条订阅记录")
    
    stats = RevenueStatistics(subscriptions)
    detector = AnomalyDetector(subscriptions)
    result = TestResult()
    
    test_core_metrics(stats, result)
    test_plan_distribution(stats, result)
    test_source_distribution(subscriptions, stats, result)
    test_high_value_expiring_soon(detector, result)
    test_payment_failures(detector, result)
    test_high_churn_sources(detector, result)
    test_expired_not_canceled(detector, result)
    test_all_anomalies_summary(detector, result)
    
    success = result.print_summary()
    
    if success:
        print("\n🎉 所有验证测试通过！")
        return 0
    else:
        print("\n❌ 部分验证测试失败，请检查计算逻辑！")
        return 1


if __name__ == "__main__":
    sys.exit(main())
