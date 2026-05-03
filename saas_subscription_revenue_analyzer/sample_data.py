from datetime import datetime, timedelta
from typing import List
from models import Subscription


def generate_sample_subscriptions() -> List[Subscription]:
    now = datetime.now()
    
    subscriptions = [
        # 基础套餐 - 正常用户
        Subscription(
            customer_name="北京科技有限公司",
            plan_type="基础版",
            start_date=datetime(2025, 1, 15),
            renewal_date=now + timedelta(days=2),
            monthly_fee=99.0,
            payment_status="已付款",
            cancel_date=None,
            customer_source="百度推广"
        ),
        Subscription(
            customer_name="上海咨询服务公司",
            plan_type="基础版",
            start_date=datetime(2024, 11, 20),
            renewal_date=now + timedelta(days=15),
            monthly_fee=99.0,
            payment_status="已付款",
            cancel_date=None,
            customer_source="推荐"
        ),
        Subscription(
            customer_name="广州贸易商行",
            plan_type="基础版",
            start_date=datetime(2025, 2, 10),
            renewal_date=now + timedelta(days=30),
            monthly_fee=99.0,
            payment_status="已付款",
            cancel_date=None,
            customer_source="官网注册"
        ),
        
        # 专业版 - 中等价格
        Subscription(
            customer_name="深圳创新科技",
            plan_type="专业版",
            start_date=datetime(2024, 9, 1),
            renewal_date=now + timedelta(days=1),
            monthly_fee=299.0,
            payment_status="已付款",
            cancel_date=None,
            customer_source="百度推广"
        ),
        Subscription(
            customer_name="杭州数字传媒",
            plan_type="专业版",
            start_date=datetime(2025, 3, 5),
            renewal_date=now + timedelta(days=20),
            monthly_fee=299.0,
            payment_status="已付款",
            cancel_date=None,
            customer_source="推荐"
        ),
        Subscription(
            customer_name="成都软件开发工作室",
            plan_type="专业版",
            start_date=datetime(2024, 8, 15),
            renewal_date=now - timedelta(days=5),
            monthly_fee=299.0,
            payment_status="已付款",
            cancel_date=None,
            customer_source="谷歌广告"
        ),
        Subscription(
            customer_name="武汉设计工作室",
            plan_type="专业版",
            start_date=datetime(2024, 12, 1),
            renewal_date=now + timedelta(days=10),
            monthly_fee=299.0,
            payment_status="付款失败",
            cancel_date=None,
            customer_source="百度推广"
        ),
        Subscription(
            customer_name="南京网络科技",
            plan_type="专业版",
            start_date=datetime(2025, 1, 20),
            renewal_date=now + timedelta(days=5),
            monthly_fee=299.0,
            payment_status="付款失败",
            cancel_date=None,
            customer_source="百度推广"
        ),
        
        # 企业版 - 大客户
        Subscription(
            customer_name="阿里巴巴集团",
            plan_type="企业版",
            start_date=datetime(2023, 6, 1),
            renewal_date=now + timedelta(days=3),
            monthly_fee=999.0,
            payment_status="已付款",
            cancel_date=None,
            customer_source="销售团队"
        ),
        Subscription(
            customer_name="腾讯科技",
            plan_type="企业版",
            start_date=datetime(2024, 1, 15),
            renewal_date=now - timedelta(days=10),
            monthly_fee=999.0,
            payment_status="已付款",
            cancel_date=None,
            customer_source="销售团队"
        ),
        Subscription(
            customer_name="字节跳动",
            plan_type="企业版",
            start_date=datetime(2024, 5, 1),
            renewal_date=now + timedelta(days=25),
            monthly_fee=999.0,
            payment_status="已付款",
            cancel_date=None,
            customer_source="销售团队"
        ),
        Subscription(
            customer_name="京东集团",
            plan_type="企业版",
            start_date=datetime(2024, 3, 10),
            renewal_date=now + timedelta(days=12),
            monthly_fee=999.0,
            payment_status="付款失败",
            cancel_date=None,
            customer_source="销售团队"
        ),
        
        # 已取消的订阅（流失客户）
        Subscription(
            customer_name="美团点评",
            plan_type="专业版",
            start_date=datetime(2024, 4, 1),
            renewal_date=None,
            monthly_fee=299.0,
            payment_status="已取消",
            cancel_date=now - timedelta(days=15),
            customer_source="百度推广"
        ),
        Subscription(
            customer_name="小米科技",
            plan_type="企业版",
            start_date=datetime(2024, 2, 20),
            renewal_date=None,
            monthly_fee=999.0,
            payment_status="已取消",
            cancel_date=now - timedelta(days=30),
            customer_source="推荐"
        ),
        Subscription(
            customer_name="华为技术",
            plan_type="专业版",
            start_date=datetime(2024, 7, 1),
            renewal_date=None,
            monthly_fee=299.0,
            payment_status="已取消",
            cancel_date=now - timedelta(days=45),
            customer_source="谷歌广告"
        ),
        Subscription(
            customer_name="网易科技",
            plan_type="基础版",
            start_date=datetime(2024, 6, 15),
            renewal_date=None,
            monthly_fee=99.0,
            payment_status="已取消",
            cancel_date=now - timedelta(days=60),
            customer_source="百度推广"
        ),
        Subscription(
            customer_name="百度在线",
            plan_type="专业版",
            start_date=datetime(2024, 10, 1),
            renewal_date=None,
            monthly_fee=299.0,
            payment_status="已取消",
            cancel_date=now - timedelta(days=5),
            customer_source="百度推广"
        ),
        
        # 即将到期且未续费的大客户
        Subscription(
            customer_name="滴滴出行",
            plan_type="企业版",
            start_date=datetime(2024, 8, 1),
            renewal_date=now + timedelta(days=5),
            monthly_fee=999.0,
            payment_status="未付款",
            cancel_date=None,
            customer_source="销售团队"
        ),
        Subscription(
            customer_name="拼多多",
            plan_type="企业版",
            start_date=datetime(2024, 9, 15),
            renewal_date=now + timedelta(days=2),
            monthly_fee=999.0,
            payment_status="未付款",
            cancel_date=None,
            customer_source="销售团队"
        ),
    ]
    
    return subscriptions
