const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:7000';

/**
 * Get all sellers from BigQuery
 */
export async function getSellers() {
  try {
    const response = await fetch(`${API_BASE_URL}/api/sellers`);
    const data = await response.json();
    
    if (data.success) {
      return { success: true, sellers: data.data };
    } else {
      return { success: false, error: data.error };
    }
  } catch (error) {
    console.error('Error fetching sellers:', error);
    return { success: false, error: 'Failed to fetch sellers' };
  }
}

/**
 * Get all listings for a specific seller
 */
export async function getSellerListings(sellerName) {
  try {
    const response = await fetch(`${API_BASE_URL}/api/sellers/${encodeURIComponent(sellerName)}/listings`);
    const data = await response.json();
    
    if (data.success) {
      return { success: true, listings: data.data };
    } else {
      return { success: false, error: data.error };
    }
  } catch (error) {
    console.error('Error fetching seller listings:', error);
    return { success: false, error: 'Failed to fetch listings' };
  }
}

/**
 * Get all claims data
 */
export async function getClaimsData() {
  try {
    const response = await fetch(`${API_BASE_URL}/api/claims`);
    const data = await response.json();
    
    if (data.success) {
      return { success: true, claims: data.data };
    } else {
      return { success: false, error: data.error };
    }
  } catch (error) {
    console.error('Error fetching claims data:', error);
    return { success: false, error: 'Failed to fetch claims' };
  }
}

/**
 * Claim a listing
 */
export async function claimListing(asin, email, listingData = {}) {
  try {
    const response = await fetch(`${API_BASE_URL}/api/claims`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ 
        asin, 
        email,
        storeName: listingData.storeName,
        listingId: listingData.listingId,
        itemName: listingData.itemName
      })
    });
    
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error claiming listing:', error);
    return { success: false, error: 'Failed to claim listing' };
  }
}

/**
 * Release a claim
 */
export async function releaseClaim(asin, email) {
  try {
    const response = await fetch(`${API_BASE_URL}/api/claims/${encodeURIComponent(asin)}`, {
      method: 'DELETE',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ email })
    });
    
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error releasing claim:', error);
    return { success: false, error: 'Failed to release claim' };
  }
}

/**
 * Batch claim multiple listings
 */
export async function claimMultipleListings(asins, email, listingsMap = {}) {
  try {
    const results = await Promise.all(
      asins.map(asin => {
        const listingData = listingsMap[asin] || {};
        return claimListing(asin, email, listingData);
      })
    );
    
    const successful = results.filter(r => r.success).length;
    return {
      success: successful === asins.length,
      total: asins.length,
      successful,
      failed: asins.length - successful
    };
  } catch (error) {
    console.error('Error claiming multiple listings:', error);
    return { success: false, error: 'Failed to claim listings' };
  }
}
