import { BigQuery } from '@google-cloud/bigquery';
import path from 'path';
import fs from 'fs';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// Initialize BigQuery client.
// On Cloud Run: ADC picks up the service account identity automatically.
// Locally: fall back to service-account.json if GOOGLE_APPLICATION_CREDENTIALS is not set.
const SA_PATH = path.join(__dirname, 'service-account.json');
const bigquery = new BigQuery({
  projectId: 'ops-excellence',
  ...(fs.existsSync(SA_PATH) && !process.env.GOOGLE_APPLICATION_CREDENTIALS
    ? { keyFilename: SA_PATH }
    : {}),
});

/**
 * Get list of unique sellers from GET_MERCHANT_LISTINGS_ALL_DATA
 * @returns {Array} Array of sellers with { id, name, totalAsins }
 */
export async function getSellers() {
  const query = `
    SELECT 
      seller_id,
      store_name,
      COUNT(DISTINCT asin1) as total_asins
    FROM \`ops-excellence.amazon_sp_data.GET_MERCHANT_LISTINGS_ALL_DATA\`
    WHERE store_name IS NOT NULL 
      AND store_name != ''
      AND seller_id IS NOT NULL
    GROUP BY seller_id, store_name
    ORDER BY store_name
  `;

  try {
    const [rows] = await bigquery.query({ query });
    
    return rows.map((row, index) => ({
      id: row.seller_id || `seller-${index}`,
      name: row.store_name,
      totalAsins: parseInt(row.total_asins) || 0
    }));
  } catch (error) {
    console.error('BigQuery getSellers error:', error);
    throw new Error('Failed to fetch sellers from BigQuery');
  }
}

/**
 * Get full listing data for a specific seller
 * @param {string} storeName - The store name to filter by
 * @returns {Array} Array of listing data
 */
export async function getSellerListings(storeName) {
  const query = `
    SELECT 
      seller_id,
      store_name,
      \`listing-id\`,
      \`item-name\`,
      \`item-description\`,
      \`seller-sku\`,
      price,
      quantity,
      \`open-date\`,
      \`image-url\`,
      asin1,
      asin2,
      asin3,
      status,
      \`product-id-type\`,
      \`zshop-shipping-fee\`,
      \`zshop-category1\`,
      \`product-id\`
    FROM \`ops-excellence.amazon_sp_data.GET_MERCHANT_LISTINGS_ALL_DATA\`
    WHERE store_name = @storeName
      AND asin1 IS NOT NULL
    ORDER BY \`item-name\`
  `;

  const options = {
    query: query,
    params: { storeName: storeName }
  };

  try {
    const [rows] = await bigquery.query(options);
    
    return rows.map(row => ({
      sellerId: row.seller_id || '',
      storeName: row.store_name || '',
      listingId: row['listing-id'] || '',
      itemName: row['item-name'] || '',
      itemDescription: row['item-description'] || '',
      sellerSku: row['seller-sku'] || '',
      price: row.price || '',
      quantity: row.quantity || 0,
      openDate: row['open-date'] ? formatDate(row['open-date']) : '',
      imageUrl: row['image-url'] || '',
      category: row['zshop-category1'] || '',
      subcategory: '',
      asin1: row.asin1 || '',
      asin2: row.asin2 || '',
      asin3: row.asin3 || '',
      status: row.status || 'Active',
      listingLink: row.asin1 ? `https://www.amazon.in/dp/${row.asin1}` : '',
      productIdType: row['product-id-type'] || '',
      zshopShippingFee: row['zshop-shipping-fee'] || '',
      zshopCategory: row['zshop-category1'] || '',
      productId: row['product-id'] || ''
    }));
  } catch (error) {
    console.error('BigQuery getSellerListings error:', error);
    throw new Error('Failed to fetch seller listings from BigQuery');
  }
}

/**
 * Get claims/allocation data from Resource_Allocation table
 * @returns {Array} Array of claims data
 */
export async function getClaimsData() {
  const query = `
    SELECT 
      asin1 as asin,
      store_name,
      \`listing-id\`,
      \`item-name\`,
      Claimed_Status,
      Email_id,
      Last_Claim_Timestamp,
      start_date,
      end_date,
      status
    FROM \`ops-excellence.Listro_Listing.Resource_Allocation\`
    WHERE asin1 IS NOT NULL
    ORDER BY Last_Claim_Timestamp DESC
  `;

  try {
    const [rows] = await bigquery.query({ query });
    
    return rows.map(row => ({
      asin: row.asin || '',
      storeName: row.store_name || '',
      listingId: row['listing-id'] || '',
      itemName: row['item-name'] || '',
      claimedStatus: row.Claimed_Status || 'Unclaimed',
      claimedBy: row.Email_id || '-',
      lastClaim: row.Last_Claim_Timestamp ? formatDateTime(row.Last_Claim_Timestamp) : '-',
      startTime: row.start_date ? formatDateTime(row.start_date) : '-',
      endTime: row.end_date ? formatDateTime(row.end_date) : '-',
      status: row.status || 'Active'
    }));
  } catch (error) {
    console.error('BigQuery getClaimsData error:', error);
    throw new Error('Failed to fetch claims data from BigQuery');
  }
}

/**
 * Claim a listing by inserting/updating in Resource_Allocation table
 * @param {string} asin - The ASIN to claim
 * @param {string} email - The user's email
 * @param {Object} listingData - Additional listing data (storeName, listingId, itemName)
 * @returns {Object} Result object
 */
export async function claimListing(asin, email, listingData = {}) {
  const timestamp = new Date().toISOString();
  
  // First check if already claimed
  const checkQuery = `
    SELECT Claimed_Status, Email_id
    FROM \`ops-excellence.Listro_Listing.Resource_Allocation\`
    WHERE asin1 = @asin
    LIMIT 1
  `;

  try {
    const [checkRows] = await bigquery.query({
      query: checkQuery,
      params: { asin }
    });

    if (checkRows.length > 0) {
      const existing = checkRows[0];
      if (existing.Claimed_Status === 'Claimed' && existing.Email_id !== email) {
        return {
          success: false,
          message: `This listing is already claimed by ${existing.Email_id}`
        };
      }
    }

    // Insert or update the claim
    const upsertQuery = `
      MERGE \`ops-excellence.Listro_Listing.Resource_Allocation\` AS target
      USING (SELECT 
        @asin AS asin1,
        @storeName AS store_name,
        @listingId AS listing_id,
        @itemName AS item_name
      ) AS source
      ON target.asin1 = source.asin1
      WHEN MATCHED THEN
        UPDATE SET
          Claimed_Status = 'Claimed',
          Email_id = @claimedBy,
          Last_Claim_Timestamp = @timestamp,
          start_date = @timestamp
      WHEN NOT MATCHED THEN
        INSERT (asin1, store_name, \`listing-id\`, \`item-name\`, Claimed_Status, Email_id, Last_Claim_Timestamp, start_date, status)
        VALUES (source.asin1, source.store_name, source.listing_id, source.item_name, 'Claimed', @claimedBy, @timestamp, @timestamp, 'Active')
    `;

    await bigquery.query({
      query: upsertQuery,
      params: {
        asin,
        storeName: listingData.storeName || '',
        listingId: listingData.listingId || '',
        itemName: listingData.itemName || '',
        claimedBy: email,
        timestamp
      }
    });

    return {
      success: true,
      message: 'Listing claimed successfully'
    };
  } catch (error) {
    console.error('BigQuery claimListing error:', error);
    return {
      success: false,
      message: 'Failed to claim listing'
    };
  }
}

/**
 * Release a claim by updating the Resource_Allocation table
 * @param {string} asin - The ASIN to release
 * @param {string} email - The user's email
 * @returns {Object} Result object
 */
export async function releaseClaim(asin, email) {
  const timestamp = new Date().toISOString();
  
  const updateQuery = `
    UPDATE \`ops-excellence.Listro_Listing.Resource_Allocation\`
    SET 
      Claimed_Status = 'Unclaimed',
      Email_id = '-',
      end_date = @timestamp
    WHERE asin1 = @asin 
      AND Email_id = @email
      AND Claimed_Status = 'Claimed'
  `;

  try {
    await bigquery.query({
      query: updateQuery,
      params: { asin, email, timestamp }
    });

    return {
      success: true,
      message: 'Claim released successfully'
    };
  } catch (error) {
    console.error('BigQuery releaseClaim error:', error);
    return {
      success: false,
      message: 'Failed to release claim'
    };
  }
}

/**
 * Helper function to format date
 */
function formatDate(date) {
  if (!date) return '';
  const d = new Date(date);
  if (isNaN(d.getTime())) return '';
  return d.toLocaleDateString('en-IN');
}

/**
 * Helper function to format datetime to IST
 */
function formatDateTime(datetime) {
  if (!datetime) return '';
  const d = new Date(datetime);
  if (isNaN(d.getTime())) return '';
  
  return d.toLocaleString('en-IN', {
    timeZone: 'Asia/Kolkata',
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    hour12: true
  });
}

export default {
  getSellers,
  getSellerListings,
  getClaimsData,
  claimListing,
  releaseClaim
};
