import pytest
from sqlalchemy.exc import IntegrityError
from app.models.db_models import BusinessProfileModel, UserBusinessMembershipModel, ProductModel

def test_business_profile_generates_uuid(db_session):
    profile = BusinessProfileModel(
        merchant_name="Test Merchant",
        business_name="Test Business",
        industry="Retail",
        business_type="B2C",
        location="Test City",
        email="test@example.com"
    )
    db_session.add(profile)
    db_session.commit()
    
    assert profile.business_id is not None
    assert len(profile.business_id) == 32  # UUID hex length

def test_user_business_membership_uniqueness(db_session):
    profile = BusinessProfileModel(
        merchant_name="Test Merchant",
        business_name="Test Business",
        industry="Retail",
        business_type="B2C",
        location="Test City",
        email="test@example.com"
    )
    db_session.add(profile)
    db_session.commit()

    membership1 = UserBusinessMembershipModel(
        firebase_uid="user123",
        business_id=profile.business_id,
        role="admin"
    )
    db_session.add(membership1)
    db_session.commit()

    # Attempting to add the same user to the same business should fail
    membership2 = UserBusinessMembershipModel(
        firebase_uid="user123",
        business_id=profile.business_id,
        role="member"
    )
    db_session.add(membership2)
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()

def test_child_model_requires_business_id(db_session):
    # Attempting to create a product without a business_id should fail
    product = ProductModel(
        id="prod_123",
        sku="SKU123",
        name="Test Product",
        category="Test",
        description="Test"
    )
    db_session.add(product)
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()

def test_child_model_foreign_key_integrity(db_session):
    # Attempting to create a product with a non-existent business_id should fail
    product = ProductModel(
        id="prod_123",
        business_id="non_existent_business_id",
        sku="SKU123",
        name="Test Product",
        category="Test",
        description="Test"
    )
    db_session.add(product)
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()
