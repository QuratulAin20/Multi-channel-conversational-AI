from nodes.qualification import missing_required
from state import LeadProfile

def test_missing_required_fields():
    lead = LeadProfile(customer_id="c1", vehicle_of_interest="RAV4")
    assert missing_required(lead) == ["timeframe"]

def test_fully_qualified():
    lead = LeadProfile(customer_id="c1", vehicle_of_interest="RAV4", timeframe="this week")
    assert missing_required(lead) == []


