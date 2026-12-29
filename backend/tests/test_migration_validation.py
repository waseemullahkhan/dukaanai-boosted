import pytest
from datetime import datetime, timezone, timedelta
import json
import sys
import os
from sqlalchemy import create_engine, Column, Integer, String, JSON, DateTime, Float, Boolean
from sqlalchemy.orm import declarative_base, sessionmaker

# Add the scripts directory to path to import normalize/validate functions safely
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'scripts')))
from migrate_to_pg import _normalize_value, perform_comprehensive_validation, _check_sequence_state

Base = declarative_base()

class DummyModel(Base):
    __tablename__ = 'dummy'
    id = Column(Integer, primary_key=True)
    name = Column(String)
    plan = Column(JSON) # To trigger JSON normalization
    dt = Column(DateTime)
    price = Column(Float)
    is_active = Column(Boolean)

@pytest.fixture
def setup_dbs():
    """Provides isolated, mocked in-memory SQLite databases for testing the validation logic."""
    engine1 = create_engine('sqlite:///:memory:')
    engine2 = create_engine('sqlite:///:memory:')
    Base.metadata.create_all(engine1)
    Base.metadata.create_all(engine2)
    S1 = sessionmaker(bind=engine1)()
    S2 = sessionmaker(bind=engine2)()
    return S1, S2

def test_normalize_value():
    """Test normalization of various complex types."""
    # JSON parsing semantic equivalence
    assert _normalize_value('{"a": 1}', 'plan', JSON) == {"a": 1}
    assert _normalize_value({"a": 1}, 'plan', JSON) == {"a": 1}
    
    # Invalid JSON should not be swallowed; it should be returned as raw string
    assert _normalize_value('{"invalid}', 'plan', JSON) == '{"invalid}'
    
    # DateTime normalization (timezone application and millisecond rounding)
    d1 = datetime(2023, 1, 1, 12, 0, 0, 500123, tzinfo=timezone.utc)
    # The normalization converts to UTC timestamp rounded to 3 decimal places
    assert _normalize_value(d1, 'dt', DateTime) == round(d1.timestamp(), 3)
    
    # Float rounding for safe matching
    assert _normalize_value(1.234567, 'price', Float) == 1.23457
    
    # Boolean normalization
    assert _normalize_value(1, 'is_active', Boolean) is True
    assert _normalize_value(0, 'is_active', Boolean) is False

def test_validation_timestamp_precision(setup_dbs):
    """Test detection of genuinely different timestamps while ignoring microsecond noise."""
    s1, s2 = setup_dbs
    d_base = datetime(2023, 1, 1, 12, 0, 0, 500000, tzinfo=timezone.utc)
    d_close = d_base + timedelta(microseconds=100) # Negligible difference (<1ms)
    d_far = d_base + timedelta(milliseconds=200)   # Meaningful difference
    
    s1.add(DummyModel(id=1, name="Match", dt=d_base))
    s2.add(DummyModel(id=1, name="Match", dt=d_close))
    s1.commit()
    s2.commit()
    # Should pass because difference is rounded out in ms conversion
    assert perform_comprehensive_validation(s1, s2, [("dummy", DummyModel)]) is True
    
    s1.add(DummyModel(id=2, name="Diff", dt=d_base))
    s2.add(DummyModel(id=2, name="Diff", dt=d_far))
    s1.commit()
    s2.commit()
    # Should fail because difference is 200ms
    assert perform_comprehensive_validation(s1, s2, [("dummy", DummyModel)]) is False

def test_validation_naive_vs_aware(setup_dbs):
    """Test equating naive (assumed UTC) and explicit UTC timestamps."""
    s1, s2 = setup_dbs
    d_aware = datetime(2023, 1, 1, 12, 0, 0, tzinfo=timezone.utc)
    d_naive = datetime(2023, 1, 1, 12, 0, 0)
    
    s1.add(DummyModel(id=1, name="Match", dt=d_aware))
    s2.add(DummyModel(id=1, name="Match", dt=d_naive))
    s1.commit()
    s2.commit()
    assert perform_comprehensive_validation(s1, s2, [("dummy", DummyModel)]) is True

def test_sequence_state_logic():
    """Test sequence next_val calculation taking is_called into account."""
    # Empty table (max_id=0), next_val=1
    ok, _ = _check_sequence_state('test_seq', max_id=0, last_val=1, is_called=False)
    assert ok is True
    
    # Populated table (max_id=5), last_val=5, is_called=True -> next=6. Safe.
    ok, _ = _check_sequence_state('test_seq', max_id=5, last_val=5, is_called=True)
    assert ok is True
    
    # Populated table (max_id=5), last_val=6, is_called=False -> next=6. Safe.
    ok, _ = _check_sequence_state('test_seq', max_id=5, last_val=6, is_called=False)
    assert ok is True
    
    # Dangerous: Populated table (max_id=5), last_val=4, is_called=True -> next=5. Collision!
    ok, _ = _check_sequence_state('test_seq', max_id=5, last_val=4, is_called=True)
    assert ok is False
    
    # Dangerous: Populated table (max_id=5), last_val=5, is_called=False -> next=5. Collision!
    ok, _ = _check_sequence_state('test_seq', max_id=5, last_val=5, is_called=False)
    assert ok is False

def test_validation_invalid_json(setup_dbs):
    """Test detection of invalid JSON data corruption."""
    s1, s2 = setup_dbs
    s1.add(DummyModel(id=1, name="JSON", plan={"valid": True}))
    s2.add(DummyModel(id=1, name="JSON", plan='{"valid": True, oops'))
    s1.commit()
    s2.commit()
    assert perform_comprehensive_validation(s1, s2, [("dummy", DummyModel)]) is False

def test_validation_numeric_mismatch(setup_dbs):
    """Test detection of numeric mismatch beyond rounding."""
    s1, s2 = setup_dbs
    s1.add(DummyModel(id=1, name="Num", price=10.000))
    s2.add(DummyModel(id=1, name="Num", price=10.010))
    s1.commit()
    s2.commit()
    assert perform_comprehensive_validation(s1, s2, [("dummy", DummyModel)]) is False

def test_validation_empty_tables(setup_dbs):
    """Test that validating empty tables works without crashing."""
    s1, s2 = setup_dbs
    assert perform_comprehensive_validation(s1, s2, [("dummy", DummyModel)]) is True
