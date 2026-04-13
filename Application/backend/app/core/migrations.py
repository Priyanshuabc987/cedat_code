"""Database migration utilities."""
import logging
from sqlalchemy import text, inspect, JSON
from sqlalchemy.exc import SQLAlchemyError
from app.database import engine, SessionLocal

logger = logging.getLogger(__name__)


def add_missing_columns():
    """Add missing columns to existing tables if they don't exist."""
    db = None
    try:
        inspector = inspect(engine)
        
        # Check if events table exists and add is_featured column if missing
        if 'events' in inspector.get_table_names():
            columns = [col['name'] for col in inspector.get_columns('events')]
            
            if 'is_featured' not in columns:
                logger.info("Adding 'is_featured' column to events table...")
                db = SessionLocal()
                try:
                    # SQLite uses INTEGER for boolean, MySQL uses BOOLEAN/TINYINT
                    if 'sqlite' in str(engine.url):
                        db.execute(text("ALTER TABLE events ADD COLUMN is_featured INTEGER DEFAULT 0 NOT NULL"))
                    else:
                        db.execute(text("ALTER TABLE events ADD COLUMN is_featured BOOLEAN DEFAULT 0 NOT NULL"))
                    db.commit()
                    logger.info("Successfully added 'is_featured' column to events table.")
                except Exception as e:
                    logger.warning(f"Could not add 'is_featured' column (may already exist or database doesn't support ALTER): {str(e)}")
                    if db:
                        db.rollback()
                finally:
                    if db:
                        db.close()
                        db = None
            else:
                logger.info("'is_featured' column already exists in events table.")
        
        logger.info("Database migration check completed.")
    except Exception as e:
        logger.error(f"Error during migration: {str(e)}", exc_info=True)
        if db:
            try:
                db.rollback()
            except:
                pass
            finally:
                try:
                    db.close()
                except:
                    pass


def add_registration_enhancements():
    """Add QR code enhancements and registration metadata fields."""
    db = None
    try:
        inspector = inspect(engine)
        
        if 'event_registrations' in inspector.get_table_names():
            columns = [col['name'] for col in inspector.get_columns('event_registrations')]
            
            # Add member_role field
            if 'member_role' not in columns:
                logger.info("Adding 'member_role' column to event_registrations table...")
                db = SessionLocal()
                try:
                    if 'sqlite' in str(engine.url):
                        db.execute(text("ALTER TABLE event_registrations ADD COLUMN member_role VARCHAR(255)"))
                    else:
                        db.execute(text("ALTER TABLE event_registrations ADD COLUMN member_role VARCHAR(255)"))
                    db.commit()
                    logger.info("Successfully added 'member_role' column.")
                except Exception as e:
                    logger.warning(f"Could not add 'member_role' column: {str(e)}")
                    if db:
                        db.rollback()
                finally:
                    if db:
                        db.close()
                        db = None
            
            # Add registration_metadata JSON field (renamed from 'metadata' - SQLAlchemy reserved)
            if 'registration_metadata' not in columns:
                logger.info("Adding 'registration_metadata' column to event_registrations table...")
                db = SessionLocal()
                try:
                    if 'sqlite' in str(engine.url):
                        db.execute(text("ALTER TABLE event_registrations ADD COLUMN registration_metadata TEXT"))
                    else:
                        db.execute(text("ALTER TABLE event_registrations ADD COLUMN registration_metadata JSON"))
                    db.commit()
                    logger.info("Successfully added 'registration_metadata' column.")
                except Exception as e:
                    logger.warning(f"Could not add 'registration_metadata' column: {str(e)}")
                    if db:
                        db.rollback()
                finally:
                    if db:
                        db.close()
                        db = None
            
            # Add QR scan tracking fields
            if 'qr_scanned_at' not in columns:
                logger.info("Adding 'qr_scanned_at' column to event_registrations table...")
                db = SessionLocal()
                try:
                    if 'sqlite' in str(engine.url):
                        db.execute(text("ALTER TABLE event_registrations ADD COLUMN qr_scanned_at DATETIME"))
                    else:
                        db.execute(text("ALTER TABLE event_registrations ADD COLUMN qr_scanned_at DATETIME"))
                    db.commit()
                    logger.info("Successfully added 'qr_scanned_at' column.")
                except Exception as e:
                    logger.warning(f"Could not add 'qr_scanned_at' column: {str(e)}")
                    if db:
                        db.rollback()
                finally:
                    if db:
                        db.close()
                        db = None
            
            if 'scan_count' not in columns:
                logger.info("Adding 'scan_count' column to event_registrations table...")
                db = SessionLocal()
                try:
                    if 'sqlite' in str(engine.url):
                        db.execute(text("ALTER TABLE event_registrations ADD COLUMN scan_count INTEGER DEFAULT 0"))
                    else:
                        db.execute(text("ALTER TABLE event_registrations ADD COLUMN scan_count INTEGER DEFAULT 0"))
                    db.commit()
                    logger.info("Successfully added 'scan_count' column.")
                except Exception as e:
                    logger.warning(f"Could not add 'scan_count' column: {str(e)}")
                    if db:
                        db.rollback()
                finally:
                    if db:
                        db.close()
                        db = None
            
            # Add event_badge field
            if 'event_badge' not in columns:
                logger.info("Adding 'event_badge' column to event_registrations table...")
                db = SessionLocal()
                try:
                    if 'sqlite' in str(engine.url):
                        db.execute(text("ALTER TABLE event_registrations ADD COLUMN event_badge VARCHAR(100)"))
                    else:
                        db.execute(text("ALTER TABLE event_registrations ADD COLUMN event_badge VARCHAR(100)"))
                    db.commit()
                    logger.info("Successfully added 'event_badge' column.")
                except Exception as e:
                    logger.warning(f"Could not add 'event_badge' column: {str(e)}")
                    if db:
                        db.rollback()
                finally:
                    if db:
                        db.close()
                        db = None
        
        logger.info("Registration enhancements migration check completed.")
    except Exception as e:
        logger.error(f"Error during registration enhancements migration: {str(e)}", exc_info=True)
        if db:
            try:
                db.rollback()
            except:
                pass
            finally:
                try:
                    db.close()
                except:
                    pass


def add_event_categories():
    """Add category and theme fields to events table."""
    db = None
    try:
        inspector = inspect(engine)
        
        if 'events' in inspector.get_table_names():
            columns = [col['name'] for col in inspector.get_columns('events')]
            
            # Add category field
            if 'category' not in columns:
                logger.info("Adding 'category' column to events table...")
                db = SessionLocal()
                try:
                    if 'sqlite' in str(engine.url):
                        db.execute(text("ALTER TABLE events ADD COLUMN category VARCHAR(100)"))
                    else:
                        db.execute(text("ALTER TABLE events ADD COLUMN category VARCHAR(100)"))
                    db.commit()
                    logger.info("Successfully added 'category' column.")
                except Exception as e:
                    logger.warning(f"Could not add 'category' column: {str(e)}")
                    if db:
                        db.rollback()
                finally:
                    if db:
                        db.close()
                        db = None
            
            # Add theme field
            if 'theme' not in columns:
                logger.info("Adding 'theme' column to events table...")
                db = SessionLocal()
                try:
                    if 'sqlite' in str(engine.url):
                        db.execute(text("ALTER TABLE events ADD COLUMN theme VARCHAR(100)"))
                    else:
                        db.execute(text("ALTER TABLE events ADD COLUMN theme VARCHAR(100)"))
                    db.commit()
                    logger.info("Successfully added 'theme' column.")
                except Exception as e:
                    logger.warning(f"Could not add 'theme' column: {str(e)}")
                    if db:
                        db.rollback()
                finally:
                    if db:
                        db.close()
                        db = None
        
        logger.info("Event categories migration check completed.")
    except Exception as e:
        logger.error(f"Error during event categories migration: {str(e)}", exc_info=True)
        if db:
            try:
                db.rollback()
            except:
                pass
            finally:
                try:
                    db.close()
                except:
                    pass


def add_member_privacy_fields():
    """Add privacy and verification fields to members table."""
    db = None
    try:
        inspector = inspect(engine)
        
        if 'members' in inspector.get_table_names():
            columns = [col['name'] for col in inspector.get_columns('members')]
            
            # Add public_profile_enabled
            if 'public_profile_enabled' not in columns:
                logger.info("Adding 'public_profile_enabled' column to members table...")
                db = SessionLocal()
                try:
                    if 'sqlite' in str(engine.url):
                        db.execute(text("ALTER TABLE members ADD COLUMN public_profile_enabled INTEGER DEFAULT 1"))
                    else:
                        db.execute(text("ALTER TABLE members ADD COLUMN public_profile_enabled BOOLEAN DEFAULT 1"))
                    db.commit()
                    logger.info("Successfully added 'public_profile_enabled' column.")
                except Exception as e:
                    logger.warning(f"Could not add 'public_profile_enabled' column: {str(e)}")
                    if db:
                        db.rollback()
                finally:
                    if db:
                        db.close()
                        db = None
            
            # Add show_in_aggregates
            if 'show_in_aggregates' not in columns:
                logger.info("Adding 'show_in_aggregates' column to members table...")
                db = SessionLocal()
                try:
                    if 'sqlite' in str(engine.url):
                        db.execute(text("ALTER TABLE members ADD COLUMN show_in_aggregates INTEGER DEFAULT 1"))
                    else:
                        db.execute(text("ALTER TABLE members ADD COLUMN show_in_aggregates BOOLEAN DEFAULT 1"))
                    db.commit()
                    logger.info("Successfully added 'show_in_aggregates' column.")
                except Exception as e:
                    logger.warning(f"Could not add 'show_in_aggregates' column: {str(e)}")
                    if db:
                        db.rollback()
                finally:
                    if db:
                        db.close()
                        db = None
            
            # Add verification fields
            if 'verification_score' not in columns:
                logger.info("Adding 'verification_score' column to members table...")
                db = SessionLocal()
                try:
                    if 'sqlite' in str(engine.url):
                        db.execute(text("ALTER TABLE members ADD COLUMN verification_score INTEGER DEFAULT 0"))
                    else:
                        db.execute(text("ALTER TABLE members ADD COLUMN verification_score INTEGER DEFAULT 0"))
                    db.commit()
                    logger.info("Successfully added 'verification_score' column.")
                except Exception as e:
                    logger.warning(f"Could not add 'verification_score' column: {str(e)}")
                    if db:
                        db.rollback()
                finally:
                    if db:
                        db.close()
                        db = None
            
            if 'is_verified' not in columns:
                logger.info("Adding 'is_verified' column to members table...")
                db = SessionLocal()
                try:
                    if 'sqlite' in str(engine.url):
                        db.execute(text("ALTER TABLE members ADD COLUMN is_verified INTEGER DEFAULT 0"))
                    else:
                        db.execute(text("ALTER TABLE members ADD COLUMN is_verified BOOLEAN DEFAULT 0"))
                    db.commit()
                    logger.info("Successfully added 'is_verified' column.")
                except Exception as e:
                    logger.warning(f"Could not add 'is_verified' column: {str(e)}")
                    if db:
                        db.rollback()
                finally:
                    if db:
                        db.close()
                        db = None
            
            if 'email_domain_type' not in columns:
                logger.info("Adding 'email_domain_type' column to members table...")
                db = SessionLocal()
                try:
                    if 'sqlite' in str(engine.url):
                        db.execute(text("ALTER TABLE members ADD COLUMN email_domain_type VARCHAR(50)"))
                    else:
                        db.execute(text("ALTER TABLE members ADD COLUMN email_domain_type VARCHAR(50)"))
                    db.commit()
                    logger.info("Successfully added 'email_domain_type' column.")
                except Exception as e:
                    logger.warning(f"Could not add 'email_domain_type' column: {str(e)}")
                    if db:
                        db.rollback()
                finally:
                    if db:
                        db.close()
                        db = None
        
        logger.info("Member privacy fields migration check completed.")
    except Exception as e:
        logger.error(f"Error during member privacy fields migration: {str(e)}", exc_info=True)
        if db:
            try:
                db.rollback()
            except:
                pass
            finally:
                try:
                    db.close()
                except:
                    pass


def add_profile_photo_url():
    """Add profile_photo_url field to members table."""
    db = None
    try:
        inspector = inspect(engine)
        
        if 'members' in inspector.get_table_names():
            columns = [col['name'] for col in inspector.get_columns('members')]
            
            if 'profile_photo_url' not in columns:
                logger.info("Adding 'profile_photo_url' column to members table...")
                db = SessionLocal()
                try:
                    if 'sqlite' in str(engine.url):
                        db.execute(text("ALTER TABLE members ADD COLUMN profile_photo_url VARCHAR(500)"))
                    else:
                        db.execute(text("ALTER TABLE members ADD COLUMN profile_photo_url VARCHAR(500)"))
                    db.commit()
                    logger.info("Successfully added 'profile_photo_url' column.")
                except Exception as e:
                    logger.warning(f"Could not add 'profile_photo_url' column: {str(e)}")
                    if db:
                        db.rollback()
                finally:
                    if db:
                        db.close()
                        db = None
            else:
                logger.info("'profile_photo_url' column already exists in members table.")
        
        logger.info("Profile photo URL migration check completed.")
    except Exception as e:
        logger.error(f"Error during profile photo URL migration: {str(e)}", exc_info=True)
        if db:
            try:
                db.rollback()
            except:
                pass
            finally:
                try:
                    db.close()
                except:
                    pass


def fix_enum_columns():
    """Fix ENUM columns for community_role and functional_role to ensure proper size."""
    db = None
    try:
        inspector = inspect(engine)
        
        if 'members' in inspector.get_table_names():
            # Check current column type
            columns = inspector.get_columns('members')
            community_role_col = next((col for col in columns if col['name'] == 'community_role'), None)
            functional_role_col = next((col for col in columns if col['name'] == 'functional_role'), None)
            
            if 'mysql' in str(engine.url) or 'pymysql' in str(engine.url):
                db = SessionLocal()
                try:
                    # Fix community_role
                    if community_role_col:
                        logger.info("Checking community_role column type...")
                        result = db.execute(text("SHOW COLUMNS FROM members WHERE Field = 'community_role'"))
                        row = result.fetchone()
                        if row:
                            logger.info(f"Current community_role type: {row[1]}")
                            current_type = str(row[1])
                            expected_values = ['Investor', 'Startup Founder', 'Institution', 'Government', 'Ecosystem Enabler', 'Aspiring Entrepreneur', 'Student']
                            # Check if all expected values are present
                            needs_update = 'varchar' in current_type.lower() or 'char' in current_type.lower()
                            if not needs_update:
                                for val in expected_values:
                                    if val not in current_type:
                                        needs_update = True
                                        break
                            
                            if needs_update:
                                logger.info("Modifying community_role to ENUM with correct values...")
                                # First, update existing data to match new enum values
                                # Map old values to new values
                                value_mapping = {
                                    'INVESTOR': 'Investor',
                                    'STARTUP_FOUNDER': 'Startup Founder',
                                    'INSTITUTION': 'Institution',
                                    'GOVERNMENT': 'Government',
                                    'ECOSYSTEM_ENABLER': 'Ecosystem Enabler',
                                    'ASPIRING_ENTREPRENEUR': 'Aspiring Entrepreneur',
                                    'STUDENT': 'Student'
                                }
                                
                                # Update existing data
                                for old_val, new_val in value_mapping.items():
                                    db.execute(text(f"""
                                        UPDATE members 
                                        SET community_role = :new_val 
                                        WHERE community_role = :old_val
                                    """), {"old_val": old_val, "new_val": new_val})
                                
                                db.commit()
                                logger.info("Updated existing community_role data to new format.")
                                
                                # Now modify the enum definition
                                db.execute(text("""
                                    ALTER TABLE members 
                                    MODIFY COLUMN community_role ENUM(
                                        'Investor', 
                                        'Startup Founder', 
                                        'Institution', 
                                        'Government', 
                                        'Ecosystem Enabler', 
                                        'Aspiring Entrepreneur', 
                                        'Student'
                                    ) NOT NULL
                                """))
                                db.commit()
                                logger.info("Successfully modified community_role column.")
                    
                    # Fix functional_role
                    if functional_role_col:
                        logger.info("Checking functional_role column type...")
                        result = db.execute(text("SHOW COLUMNS FROM members WHERE Field = 'functional_role'"))
                        row = result.fetchone()
                        if row:
                            logger.info(f"Current functional_role type: {row[1]}")
                            current_type = str(row[1])
                            # Check if enum values don't match - update if needed
                            expected_values = ['Tech', 'Marketing', 'Sales', 'Operations', 'Product', 'Strategy', 'Legal', 'Finance', 'Research', 'Other']
                            # Always update if values don't match (check if any expected value is missing)
                            needs_update = 'varchar' in current_type.lower() or 'char' in current_type.lower()
                            if not needs_update:
                                # Check if all expected values are present
                                for val in expected_values:
                                    if val not in current_type:
                                        needs_update = True
                                        break
                            
                            if needs_update:
                                logger.info("Modifying functional_role to ENUM with correct values...")
                                db.execute(text("""
                                    ALTER TABLE members 
                                    MODIFY COLUMN functional_role ENUM(
                                        'Tech',
                                        'Marketing',
                                        'Sales',
                                        'Operations',
                                        'Product',
                                        'Strategy',
                                        'Legal',
                                        'Finance',
                                        'Research',
                                        'Other'
                                    ) NOT NULL
                                """))
                                db.commit()
                                logger.info("Successfully modified functional_role column.")
                except Exception as e:
                    logger.warning(f"Could not modify enum columns (may already be correct): {str(e)}")
                    if db:
                        db.rollback()
                finally:
                    if db:
                        db.close()
                        db = None
    except Exception as e:
        logger.error(f"Error during enum column fix: {str(e)}", exc_info=True)
        if db:
            try:
                db.rollback()
            except:
                pass
            finally:
                try:
                    db.close()
                except:
                    pass


def add_pending_approval_registration():
    """Add PENDING_APPROVAL status and make qr_code nullable for pending registrations."""
    db = None
    try:
        inspector = inspect(engine)
        if 'event_registrations' not in inspector.get_table_names():
            return

        is_sqlite = 'sqlite' in str(engine.url)
        is_mysql = 'mysql' in str(engine.url) or 'pymysql' in str(engine.url)

        # 1) qr_code: allow NULL (pending registrations have no QR until approved)
        if is_mysql:
            db = SessionLocal()
            try:
                db.execute(text(
                    "ALTER TABLE event_registrations MODIFY COLUMN qr_code VARCHAR(255) NULL"
                ))
                db.commit()
                logger.info("Set event_registrations.qr_code to nullable.")
            except Exception as e:
                logger.warning(f"Could not set qr_code nullable (may already be): {e}")
                if db:
                    db.rollback()
            finally:
                if db:
                    db.close()
                    db = None
        else:
            # SQLite does not support MODIFY COLUMN; manual migration may be required.
            logger.info(
                "SQLite: qr_code NULL change not applied via ALTER. "
                "If the column is NOT NULL, recreate the table or apply a manual migration."
            )

        # 2) attendance_status: extend ENUM with 'pending_approval' on MySQL; VARCHAR on SQLite needs no change
        if is_mysql:
            db = SessionLocal()
            try:
                db.execute(text("""
                    ALTER TABLE event_registrations
                    MODIFY COLUMN attendance_status ENUM(
                        'registered', 'attended', 'cancelled', 'pending_approval'
                    ) NOT NULL
                """))
                db.commit()
                logger.info("Extended attendance_status ENUM with 'pending_approval'.")
            except Exception as e:
                logger.warning(f"Could not extend attendance_status ENUM (may already include it): {e}")
                if db:
                    db.rollback()
            finally:
                if db:
                    db.close()

        logger.info("add_pending_approval_registration migration check completed.")
    except Exception as e:
        logger.error(f"Error during add_pending_approval_registration: {e}", exc_info=True)
        if db:
            try:
                db.rollback()
            except Exception:
                pass
            finally:
                try:
                    db.close()
                except Exception:
                    pass


def add_external_registration_url():
    """Add external_registration_url field to events table."""
    db = None
    try:
        inspector = inspect(engine)
        
        if 'events' in inspector.get_table_names():
            columns = [col['name'] for col in inspector.get_columns('events')]
            
            if 'external_registration_url' not in columns:
                logger.info("Adding 'external_registration_url' column to events table...")
                db = SessionLocal()
                try:
                    if 'sqlite' in str(engine.url):
                        db.execute(text("ALTER TABLE events ADD COLUMN external_registration_url VARCHAR(500)"))
                    else:
                        db.execute(text("ALTER TABLE events ADD COLUMN external_registration_url VARCHAR(500)"))
                    db.commit()
                    logger.info("Successfully added 'external_registration_url' column.")
                except Exception as e:
                    logger.warning(f"Could not add 'external_registration_url' column: {str(e)}")
                    if db:
                        db.rollback()
                finally:
                    if db:
                        db.close()
                        db = None
            else:
                logger.info("'external_registration_url' column already exists in events table.")
        
        logger.info("External registration URL migration check completed.")
    except Exception as e:
        logger.error(f"Error during external registration URL migration: {str(e)}", exc_info=True)
        if db:
            try:
                db.rollback()
            except:
                pass
            finally:
                try:
                    db.close()
                except:
                    pass


def update_member_registration_fields():
    """Add about_yourself field and make functional_role, company_name, designation nullable."""
    db = None
    try:
        inspector = inspect(engine)
        
        if 'members' in inspector.get_table_names():
            columns = [col['name'] for col in inspector.get_columns('members')]
            is_sqlite = 'sqlite' in str(engine.url)
            is_mysql = 'mysql' in str(engine.url) or 'pymysql' in str(engine.url)
            
            # Add about_yourself column
            if 'about_yourself' not in columns:
                logger.info("Adding 'about_yourself' column to members table...")
                db = SessionLocal()
                try:
                    if is_sqlite:
                        db.execute(text("ALTER TABLE members ADD COLUMN about_yourself TEXT"))
                    else:
                        db.execute(text("ALTER TABLE members ADD COLUMN about_yourself TEXT"))
                    db.commit()
                    logger.info("Successfully added 'about_yourself' column.")
                except Exception as e:
                    logger.warning(f"Could not add 'about_yourself' column: {str(e)}")
                    if db:
                        db.rollback()
                finally:
                    if db:
                        db.close()
                        db = None
            else:
                logger.info("'about_yourself' column already exists in members table.")
            
            # Make functional_role nullable (MySQL only, SQLite doesn't support MODIFY COLUMN easily)
            if is_mysql:
                db = SessionLocal()
                try:
                    # Check if functional_role is currently NOT NULL
                    result = db.execute(text("SHOW COLUMNS FROM members WHERE Field = 'functional_role'"))
                    row = result.fetchone()
                    if row and 'NULL' not in str(row[2]):
                        logger.info("Making 'functional_role' column nullable...")
                        db.execute(text("ALTER TABLE members MODIFY COLUMN functional_role VARCHAR(50) NULL"))
                        db.commit()
                        logger.info("Successfully made 'functional_role' nullable.")
                    else:
                        logger.info("'functional_role' column is already nullable.")
                except Exception as e:
                    logger.warning(f"Could not make 'functional_role' nullable: {str(e)}")
                    if db:
                        db.rollback()
                finally:
                    if db:
                        db.close()
                        db = None
            
            # Make company_name nullable
            if is_mysql:
                db = SessionLocal()
                try:
                    result = db.execute(text("SHOW COLUMNS FROM members WHERE Field = 'company_name'"))
                    row = result.fetchone()
                    if row and 'NULL' not in str(row[2]):
                        logger.info("Making 'company_name' column nullable...")
                        db.execute(text("ALTER TABLE members MODIFY COLUMN company_name VARCHAR(255) NULL"))
                        db.commit()
                        logger.info("Successfully made 'company_name' nullable.")
                    else:
                        logger.info("'company_name' column is already nullable.")
                except Exception as e:
                    logger.warning(f"Could not make 'company_name' nullable: {str(e)}")
                    if db:
                        db.rollback()
                finally:
                    if db:
                        db.close()
                        db = None
            
            # Make designation nullable
            if is_mysql:
                db = SessionLocal()
                try:
                    result = db.execute(text("SHOW COLUMNS FROM members WHERE Field = 'designation'"))
                    row = result.fetchone()
                    if row and 'NULL' not in str(row[2]):
                        logger.info("Making 'designation' column nullable...")
                        db.execute(text("ALTER TABLE members MODIFY COLUMN designation VARCHAR(255) NULL"))
                        db.commit()
                        logger.info("Successfully made 'designation' nullable.")
                    else:
                        logger.info("'designation' column is already nullable.")
                except Exception as e:
                    logger.warning(f"Could not make 'designation' nullable: {str(e)}")
                    if db:
                        db.rollback()
                finally:
                    if db:
                        db.close()
                        db = None
            
            # Convert empty strings to NULL for optional fields (do this last)
            db = SessionLocal()
            try:
                logger.info("Converting empty strings to NULL for optional fields...")
                # Update functional_role empty strings to NULL
                db.execute(text("UPDATE members SET functional_role = NULL WHERE functional_role = ''"))
                # Update company_name empty strings to NULL
                db.execute(text("UPDATE members SET company_name = NULL WHERE company_name = ''"))
                # Update designation empty strings to NULL
                db.execute(text("UPDATE members SET designation = NULL WHERE designation = ''"))
                db.commit()
                logger.info("Successfully converted empty strings to NULL.")
            except Exception as e:
                logger.warning(f"Could not convert empty strings to NULL: {str(e)}")
                if db:
                    db.rollback()
            finally:
                if db:
                    db.close()
                    db = None
        
        logger.info("Member registration fields migration check completed.")
    except Exception as e:
        logger.error(f"Error during member registration fields migration: {str(e)}", exc_info=True)
        if db:
            try:
                db.rollback()
            except:
                pass
            finally:
                try:
                    db.close()
                except:
                    pass


def add_gallery_images_table():
    """Create gallery_images table if it does not exist."""
    db = None
    try:
        inspector = inspect(engine)
        if "gallery_images" in inspector.get_table_names():
            logger.info("'gallery_images' table already exists.")
            return

        db = SessionLocal()
        try:
            if "sqlite" in str(engine.url):
                db.execute(text("""
                    CREATE TABLE IF NOT EXISTS gallery_images (
                        id VARCHAR(36) PRIMARY KEY,
                        image_url VARCHAR(500) NOT NULL,
                        display_order INTEGER DEFAULT 0 NOT NULL,
                        created_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL
                    )
                """))
            else:
                db.execute(text("""
                    CREATE TABLE IF NOT EXISTS gallery_images (
                        id VARCHAR(36) PRIMARY KEY,
                        image_url VARCHAR(500) NOT NULL,
                        display_order INT DEFAULT 0 NOT NULL,
                        created_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL
                    )
                """))
            db.commit()
            logger.info("Successfully created 'gallery_images' table.")
        except Exception as e:
            logger.warning(f"Could not create 'gallery_images' table: {str(e)}")
            if db:
                db.rollback()
        finally:
            if db:
                db.close()
                db = None
    except Exception as e:
        logger.error(f"Error during gallery_images table migration: {str(e)}", exc_info=True)
        if db:
            try:
                db.rollback()
            except:
                pass
            finally:
                try:
                    db.close()
                except:
                    pass


def add_content_settings_table():
    """Create content_settings table and default events subheading."""
    db = None
    try:
        inspector = inspect(engine)
        if "content_settings" not in inspector.get_table_names():
            db = SessionLocal()
            try:
                if "sqlite" in str(engine.url):
                    db.execute(text("""
                        CREATE TABLE IF NOT EXISTS content_settings (
                            key VARCHAR(100) PRIMARY KEY,
                            value VARCHAR(1000) NOT NULL,
                            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL
                        )
                    """))
                else:
                    db.execute(text("""
                        CREATE TABLE IF NOT EXISTS content_settings (
                            `key` VARCHAR(100) PRIMARY KEY,
                            value VARCHAR(1000) NOT NULL,
                            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL
                        )
                    """))
                db.commit()
                logger.info("Successfully created 'content_settings' table.")
            except Exception as e:
                logger.warning(f"Could not create 'content_settings' table: {str(e)}")
                if db:
                    db.rollback()
            finally:
                if db:
                    db.close()
                    db = None

        db = SessionLocal()
        try:
            db.execute(text("""
                INSERT INTO content_settings (`key`, value)
                SELECT :key_name, :key_value
                WHERE NOT EXISTS (
                    SELECT 1 FROM content_settings WHERE `key` = :key_name
                )
            """), {
                "key_name": "events_page_subheading",
                "key_value": "Dynamic Ecosystem of Nexus Communities",
            })
            db.commit()
            logger.info("Ensured default events subheading content setting exists.")

            db.execute(text("""
                INSERT INTO content_settings (`key`, value)
                SELECT :key_name, :key_value
                WHERE NOT EXISTS (
                    SELECT 1 FROM content_settings WHERE `key` = :key_name
                )
            """), {
                "key_name": "events_page_heading",
                "key_value": "Startup Ecosystem Meetups & Events",
            })
            db.commit()
            logger.info("Ensured default events heading content setting exists.")
        except Exception as e:
            logger.warning(f"Could not seed default content setting: {str(e)}")
            if db:
                db.rollback()
        finally:
            if db:
                db.close()
                db = None
    except Exception as e:
        logger.error(f"Error during content settings migration: {str(e)}", exc_info=True)
        if db:
            try:
                db.rollback()
            except:
                pass
            finally:
                try:
                    db.close()
                except:
                    pass


def run_migrations():
    """Run all pending migrations."""
    logger.info("Running database migrations...")
    add_missing_columns()
    add_registration_enhancements()
    add_event_categories()
    add_member_privacy_fields()
    add_profile_photo_url()
    fix_enum_columns()  # Fix ENUM columns
    add_pending_approval_registration()
    add_external_registration_url()
    update_member_registration_fields()  # Add about_yourself and make fields nullable
    add_gallery_images_table()
    add_content_settings_table()
    logger.info("Migrations completed.")

