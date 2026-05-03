from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Subscription:
    customer_name: str
    plan_type: str
    start_date: datetime
    renewal_date: Optional[datetime]
    monthly_fee: float
    payment_status: str
    cancel_date: Optional[datetime]
    customer_source: str
    
    def is_active(self, as_of: datetime = None) -> bool:
        if as_of is None:
            as_of = datetime.now()
        
        if self.cancel_date and self.cancel_date <= as_of:
            return False
        
        if self.renewal_date:
            return as_of <= self.renewal_date
        
        return True
    
    def is_renewal_soon(self, days_threshold: int = 7, as_of: datetime = None) -> bool:
        if as_of is None:
            as_of = datetime.now()
        
        if not self.renewal_date:
            return False
        
        if not self.is_active(as_of):
            return False
        
        days_until_renewal = (self.renewal_date - as_of).days
        return 0 <= days_until_renewal <= days_threshold
