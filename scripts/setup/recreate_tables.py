#!/usr/bin/env python3
"""
Script to recreate database tables with updated schema
"""
import database
import models

def recreate_tables():
    """Drop and recreate all tables"""
    try:
        # Drop all tables
        models.Base.metadata.drop_all(bind=database.engine)
        print("Dropped all existing tables")
        
        # Create all tables with new schema
        models.Base.metadata.create_all(bind=database.engine)
        print("Created all tables with updated schema")
        
    except Exception as e:
        print(f"Error recreating tables: {e}")

if __name__ == "__main__":
    recreate_tables()
