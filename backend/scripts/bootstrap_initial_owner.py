import sys
import argparse
import os

from sqlalchemy import select
from app.core.database import SessionLocal, engine
from app.core.config import get_settings
from app.models.db_models import BusinessProfileModel, UserBusinessMembershipModel
import firebase_admin
from firebase_admin import auth

def main():
    parser = argparse.ArgumentParser(description="Securely bootstrap the initial Firebase owner for an existing business profile.")
    parser.add_argument("--firebase-uid", type=str, required=True, help="The Firebase UID of the intended legitimate owner.")
    parser.add_argument("--business-id", type=str, required=False, help="The business ID to claim. If omitted, and only 1 exists, it uses it.")
    parser.add_argument("--execute", action="store_true", help="Execute the change. Without this, it runs in dry-run mode.")
    parser.add_argument("--production-override", action="store_true", help="Deliberate flag required to run against production environments.")

    args = parser.parse_args()
    settings = get_settings()

    # Safety Check: Production Environment Override
    if settings.app_env.lower() == "production" and not args.production_override:
        print("ERROR: Application environment is 'production'. Please supply --production-override to proceed.", file=sys.stderr)
        sys.exit(1)

    # Safety Check: Database Dialect must be PostgreSQL
    if engine.dialect.name != "postgresql":
        print(f"ERROR: Database dialect is '{engine.dialect.name}'. This script can only be run against a PostgreSQL database.", file=sys.stderr)
        sys.exit(1)

    # Safety Check: Database Identity
    if settings.app_env.lower() == "production" and str(engine.url.database) != str(settings.db_name):
        print(f"ERROR: Expected database '{settings.db_name}' in production, got '{engine.url.database}'.", file=sys.stderr)
        sys.exit(1)

    db = SessionLocal()
    try:
        if not args.execute:
            print("=== DRY-RUN MODE: No changes will be committed ===")
        else:
            print("=== EXECUTE MODE: Changes will be committed ===")

        print(f"Target Firebase UID: {args.firebase_uid}")

        # Transaction safety
        # Since testing might use autocommit=False already, we use subtransactions if nested, or just try
        # Check if active transaction exists, else start one
        if not db.in_transaction():
            db.begin()
        
        try:
            # Verify Firebase UID using Admin SDK
            if not firebase_admin._apps:
                firebase_admin.initialize_app()
            firebase_user = auth.get_user(args.firebase_uid)
            print(f"Verified Firebase UID: {firebase_user.uid} exists.")
        except auth.UserNotFoundError:
            print(f"ERROR: Firebase UID {args.firebase_uid} does not exist in Firebase.", file=sys.stderr)
            db.rollback()
            sys.exit(1)
        except Exception as e:
            print(f"ERROR: Failed to verify Firebase UID: {e}", file=sys.stderr)
            db.rollback()
            sys.exit(1)

        # 1. Identify Target Business
        if args.business_id:
            business = db.execute(
                select(BusinessProfileModel).where(BusinessProfileModel.business_id == args.business_id)
            ).scalar_one_or_none()
        else:
            businesses = db.execute(select(BusinessProfileModel).where(BusinessProfileModel.is_sample_profile == True)).scalars().all()
            if len(businesses) == 0:
                print("ERROR: No legacy sample business profiles found in the database.")
                db.rollback()
                sys.exit(1)
            elif len(businesses) > 1:
                print(f"ERROR: Multiple ({len(businesses)}) sample business profiles found. Please specify --business-id explicitly.")
                db.rollback()
                sys.exit(1)
            else:
                business = businesses[0]
        
        if not business:
            print(f"ERROR: Business profile not found.")
            db.rollback()
            sys.exit(1)

        if not business.is_sample_profile:
            print(f"ERROR: Target business '{business.business_id}' is not a legacy sample profile. Refusing to bootstrap.", file=sys.stderr)
            db.rollback()
            sys.exit(1)
            
        print(f"Target Business Identity: {business.business_id} ({business.business_name})")

        # 2. Check Existing Memberships
        existing_owner = db.execute(
            select(UserBusinessMembershipModel).where(
                UserBusinessMembershipModel.business_id == business.business_id,
                UserBusinessMembershipModel.role == "owner"
            )
        ).scalar_one_or_none()

        if existing_owner:
            if existing_owner.firebase_uid == args.firebase_uid:
                print(f"SUCCESS (Idempotent): The business '{business.business_name}' is already owned by {args.firebase_uid}.")
                db.rollback() # No changes needed
                sys.exit(0)
            else:
                print(f"ERROR (Conflict): The business is already owned by a different UID ({existing_owner.firebase_uid}). Refusing to override.")
                db.rollback()
                sys.exit(1)
        
        # Check if this exact membership already exists (but not owner, e.g. admin)
        existing_membership = db.execute(
            select(UserBusinessMembershipModel).where(
                UserBusinessMembershipModel.business_id == business.business_id,
                UserBusinessMembershipModel.firebase_uid == args.firebase_uid
            )
        ).scalar_one_or_none()
        
        if existing_membership:
            print(f"ERROR: UID {args.firebase_uid} already has a '{existing_membership.role}' membership. Please update role manually instead of bootstrapping.")
            db.rollback()
            sys.exit(1)

        # 3. Create the New Ownership Mapping
        new_membership = UserBusinessMembershipModel(
            firebase_uid=args.firebase_uid,
            business_id=business.business_id,
            role="owner",
            status="active"
        )
        
        print(f"ACTION: Will create 'owner' membership for UID '{args.firebase_uid}' on business '{business.business_id}'.")
        
        if args.execute:
            db.add(new_membership)
            db.commit()
            print("Commit initiated.")
        else:
            db.rollback()
            print("DRY-RUN: Rolled back transaction. No records were created.")

    except Exception as e:
        print(f"ERROR: Unexpected exception occurred: {e}", file=sys.stderr)
        db.rollback()
        sys.exit(1)
    finally:
        db.close()
    
    if args.execute:
        print("=== EXECUTE MODE: Changes committed successfully ===")
        sys.exit(0)
    else:
        sys.exit(0)
    
if __name__ == "__main__":
    main()
