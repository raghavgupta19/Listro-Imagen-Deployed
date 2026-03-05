"""
BigQuery Logger for IMAGEN Data
================================
Inserts image generation data into ops-excellence.Listro_Listing.IMAGEN_Data table
"""

import logging
from google.cloud import bigquery
from google.oauth2 import service_account
from datetime import datetime
import os

logger = logging.getLogger(__name__)

# Configuration
PROJECT_ID = "ops-excellence"
DATASET_ID = "Listro_Listing"
TABLE_ID = "IMAGEN_Data"
SERVICE_ACCOUNT_PATH = os.path.join(
    os.path.dirname(__file__),
    "../service-account.json"
)

# Global BigQuery client
_bq_client = None


def get_bigquery_client():
    """Get or initialize BigQuery client.
    
    On Cloud Run: uses ADC (service account identity automatically).
    Locally:      falls back to service-account.json if GOOGLE_APPLICATION_CREDENTIALS
                  is not already set.
    """
    global _bq_client
    
    if _bq_client is None:
        try:
            if (
                os.path.exists(SERVICE_ACCOUNT_PATH)
                and not os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
            ):
                # Local dev: explicit key file
                credentials = service_account.Credentials.from_service_account_file(
                    SERVICE_ACCOUNT_PATH
                )
                _bq_client = bigquery.Client(credentials=credentials, project=PROJECT_ID)
                logger.info("✅ BigQuery client initialized (service-account.json)")
            else:
                # Cloud Run / GOOGLE_APPLICATION_CREDENTIALS already set → use ADC
                _bq_client = bigquery.Client(project=PROJECT_ID)
                logger.info("✅ BigQuery client initialized (ADC)")
        except Exception as e:
            logger.error(f"❌ Failed to initialize BigQuery client: {e}")
            raise
    
    return _bq_client


def insert_imagen_data(
    email,
    seller_name,
    sku,
    gcs_link,
    status="",
    timestamp=None
):
    """
    Insert image generation data into BigQuery table.
    
    Args:
        email (str): Email of logged-in user
        seller_name (str): Name of seller (NA for Prism images)
        sku (str): SKU of seller (NA for Prism images)
        gcs_link (str): GCS URL of generated image
        status (str): Status (Approved/empty). Defaults to empty string
        timestamp (datetime): When image was generated (defaults to now)
    
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        if timestamp is None:
            timestamp = datetime.utcnow()
        
        # Normalize NA values
        seller_name = seller_name if seller_name and seller_name.strip() else "NA"
        sku = sku if sku and sku.strip() else "NA"
        
        # Get BigQuery client
        client = get_bigquery_client()
        
        # Get the next RowNo by querying max current value
        try:
            max_row_query = f"""
            SELECT COALESCE(MAX(RowNo), 0) as max_row FROM `{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}`
            """
            max_result = client.query(max_row_query).result()
            max_row = list(max_result)[0]['max_row']
            next_row_no = max_row + 1
        except Exception as e:
            logger.warning(f"⚠️  Could not get max RowNo: {e}, using 1")
            next_row_no = 1
        
        # Use SQL INSERT with auto-generated RowNo
        # Escape single quotes in strings
        email_escaped = email.replace("'", "\\'") if email else ""
        seller_escaped = seller_name.replace("'", "\\'") if seller_name else ""
        sku_escaped = sku.replace("'", "\\'") if sku else ""
        gcs_link_escaped = gcs_link.replace("'", "\\'") if gcs_link else ""
        status_escaped = status.replace("'", "\\'") if status else ""
        
        query = f"""
        INSERT INTO `{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}` 
          (RowNo, Email, Seller_Name, SKU, GCS_Link, Status, Timestamp)
        VALUES 
          ({next_row_no}, '{email_escaped}', '{seller_escaped}', '{sku_escaped}', '{gcs_link_escaped}', '{status_escaped}', TIMESTAMP_ADD(CURRENT_TIMESTAMP(), INTERVAL 330 MINUTE))
        """
        
        client.query(query).result()
        
        logger.info(f"✅ Image data inserted into BigQuery")
        logger.info(f"   RowNo: {next_row_no}")
        logger.info(f"   Email: {email}")
        logger.info(f"   Seller: {seller_name}")
        logger.info(f"   SKU: {sku}")
        logger.info(f"   GCS Link: {gcs_link}")
        logger.info(f"   Status: {status if status else '(empty)'}")
        return True
    
    except Exception as e:
        logger.error(f"❌ BigQuery insert failed: {e}")
        return False


def update_imagen_status(email, gcs_link, status):
    """
    Update the status of an image (e.g., when approved).
    
    Args:
        email (str): Email of user
        gcs_link (str): GCS URL to identify the row
        status (str): New status (Approved/Unapproved)
    
    Returns:
        bool: True if successful
    """
    try:
        client = get_bigquery_client()
        
        query = f"""
        UPDATE `{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}`
        SET Status = @status, Timestamp = TIMESTAMP_ADD(CURRENT_TIMESTAMP(), INTERVAL 330 MINUTE)
        WHERE Email = @email AND GCS_Link = @gcs_link
        """
        
        job_config = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("status", "STRING", status),
                bigquery.ScalarQueryParameter("email", "STRING", email),
                bigquery.ScalarQueryParameter("gcs_link", "STRING", gcs_link),
            ]
        )
        
        client.query(query, job_config=job_config).result()
        logger.info(f"✅ Updated status to '{status}' for {gcs_link}")
        return True
    
    except Exception as e:
        logger.error(f"❌ BigQuery update failed: {e}")
        return False
