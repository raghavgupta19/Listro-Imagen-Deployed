import { google } from 'googleapis';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const SHEET_ID = process.env.GOOGLE_SHEET_ID || '1tpM-uO3dG-YmvK2uHBYiZaIXsrkEhJP1pxZC-WRoguo';
const RANGE = 'Users!A:C';
const LISTINGS_RANGE = 'Listings!A:Q'; // Columns A to Q for all listing data
const CLAIMS_RANGE = 'Claims!A:F'; // Columns for claim tracking

let sheetsClient = null;
let auth = null;

async function initializeAuth() {
  if (!auth) {
    const serviceAccountPath = path.join(__dirname, 'service-account.json');
    const scopes = [
      'https://www.googleapis.com/auth/spreadsheets.readonly',
      'https://www.googleapis.com/auth/spreadsheets'
    ];

    if (fs.existsSync(serviceAccountPath) && !process.env.GOOGLE_APPLICATION_CREDENTIALS) {
      // Local dev: use the service account JSON file explicitly
      const serviceAccount = JSON.parse(fs.readFileSync(serviceAccountPath, 'utf8'));
      auth = new google.auth.GoogleAuth({ credentials: serviceAccount, scopes });
    } else {
      // Cloud Run / GOOGLE_APPLICATION_CREDENTIALS set → ADC handles it
      auth = new google.auth.GoogleAuth({ scopes });
    }
  }
  return auth;
}

function initializeSheetsClient() {
  if (!sheetsClient) {
    sheetsClient = google.sheets({
      version: 'v4'
    });
  }
  return sheetsClient;
}

export async function getUserFromSheet(email) {
  try {
    const authClient = await initializeAuth();
    const sheets = initializeSheetsClient();
    
    const response = await sheets.spreadsheets.values.get({
      spreadsheetId: SHEET_ID,
      range: RANGE,
      auth: authClient
    });

    const rows = response.data.values;
    if (!rows || rows.length <= 1) return null;

    const user = rows.slice(1).find(row => 
      row[0] && row[0].toLowerCase() === email.toLowerCase()
    );

    return user ? { email: user[0], password: user[1], active: user[2] } : null;
  } catch (error) {
    console.error('Error fetching user:', error.message);
    return null;
  }
}

export async function verifyUserCredentials(email, password) {
  try {
    const user = await getUserFromSheet(email);

    if (!user) {
      return { valid: false, message: 'User not found' };
    }

    if (user.password !== password) {
      return { valid: false, message: 'Invalid password' };
    }

    const isActive = user.active === 'TRUE' || user.active === '1';
    if (!isActive) {
      return { valid: false, message: 'User account is inactive' };
    }

    return { valid: true };
  } catch (error) {
    console.error('Error verifying credentials:', error);
    return { valid: false, message: 'Verification failed' };
  }
}

/**
 * Get all listings for a specific seller
 */
export async function getSellerListings(sellerName) {
  try {
    const authClient = await initializeAuth();
    const sheets = initializeSheetsClient();
    
    const response = await sheets.spreadsheets.values.get({
      spreadsheetId: SHEET_ID,
      range: LISTINGS_RANGE,
      auth: authClient
    });

    const rows = response.data.values;
    if (!rows || rows.length <= 1) return [];

    // Filter listings by seller name
    const listings = rows.slice(1)
      .filter(row => row[1] && row[1].toLowerCase() === sellerName.toLowerCase())
      .map(row => ({
        sellerId: row[0] || '',
        storeName: row[1] || '',
        listingId: row[2] || '',
        itemName: row[3] || '',
        itemDescription: row[4] || '',
        sellerSku: row[5] || '',
        price: row[6] || '',
        quantity: row[7] || '',
        openDate: row[8] || '',
        imageUrl: row[9] || '',
        category: row[10] || '',
        subcategory: row[11] || '',
        asin1: row[12] || '',
        asin2: row[13] || '',
        asin3: row[14] || '',
        status: row[15] || '',
        listingLink: row[16] || ''
      }));

    return listings;
  } catch (error) {
    console.error('Error fetching seller listings:', error.message);
    return [];
  }
}

/**
 * Get claim information for ASINs
 */
export async function getClaimsData() {
  try {
    const authClient = await initializeAuth();
    const sheets = initializeSheetsClient();
    
    const response = await sheets.spreadsheets.values.get({
      spreadsheetId: SHEET_ID,
      range: CLAIMS_RANGE,
      auth: authClient
    });

    const rows = response.data.values;
    if (!rows || rows.length <= 1) return {};

    // Create a map of ASIN to claim data
    const claimsMap = {};
    rows.slice(1).forEach(row => {
      const asin = row[0];
      if (asin) {
        claimsMap[asin] = {
          claimedStatus: row[1] || 'Unclaimed',
          claimedBy: row[2] || '-',
          lastClaim: row[3] || '-',
          startTime: row[4] || '-',
          endTime: row[5] || '-'
        };
      }
    });

    return claimsMap;
  } catch (error) {
    console.error('Error fetching claims data:', error.message);
    return {};
  }
}

/**
 * Claim a listing (add/update claim in the sheet)
 */
export async function claimListing(asin, email) {
  try {
    const authClient = await initializeAuth();
    const sheets = initializeSheetsClient();
    
    // Get current claims
    const response = await sheets.spreadsheets.values.get({
      spreadsheetId: SHEET_ID,
      range: CLAIMS_RANGE,
      auth: authClient
    });

    const rows = response.data.values || [];
    const now = new Date();
    const istTime = new Intl.DateTimeFormat('en-IN', {
      timeZone: 'Asia/Kolkata',
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit',
      hour12: false
    }).format(now);

    // Check if ASIN already exists
    let rowIndex = -1;
    for (let i = 1; i < rows.length; i++) {
      if (rows[i][0] === asin) {
        rowIndex = i + 1; // +1 for 1-based indexing
        break;
      }
    }

    const claimData = [
      asin,
      'Claimed',
      email,
      istTime,
      istTime,
      '-' // End time is empty initially
    ];

    if (rowIndex > 0) {
      // Update existing row
      await sheets.spreadsheets.values.update({
        spreadsheetId: SHEET_ID,
        range: `Claims!A${rowIndex}:F${rowIndex}`,
        valueInputOption: 'RAW',
        resource: { values: [claimData] },
        auth: authClient
      });
    } else {
      // Append new row
      await sheets.spreadsheets.values.append({
        spreadsheetId: SHEET_ID,
        range: 'Claims!A:F',
        valueInputOption: 'RAW',
        resource: { values: [claimData] },
        auth: authClient
      });
    }

    return { success: true, message: 'Listing claimed successfully' };
  } catch (error) {
    console.error('Error claiming listing:', error.message);
    return { success: false, message: 'Failed to claim listing' };
  }
}

/**
 * Release a claim (update end time)
 */
export async function releaseClaim(asin, email) {
  try {
    const authClient = await initializeAuth();
    const sheets = initializeSheetsClient();
    
    const response = await sheets.spreadsheets.values.get({
      spreadsheetId: SHEET_ID,
      range: CLAIMS_RANGE,
      auth: authClient
    });

    const rows = response.data.values || [];
    const now = new Date();
    const istTime = new Intl.DateTimeFormat('en-IN', {
      timeZone: 'Asia/Kolkata',
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit',
      hour12: false
    }).format(now);

    // Find the claim
    let rowIndex = -1;
    for (let i = 1; i < rows.length; i++) {
      if (rows[i][0] === asin && rows[i][2] === email) {
        rowIndex = i + 1;
        break;
      }
    }

    if (rowIndex > 0) {
      // Update end time and status
      const updatedData = [
        asin,
        'Unclaimed',
        email,
        rows[rowIndex - 1][3], // Keep last claim
        rows[rowIndex - 1][4], // Keep start time
        istTime // Set end time
      ];

      await sheets.spreadsheets.values.update({
        spreadsheetId: SHEET_ID,
        range: `Claims!A${rowIndex}:F${rowIndex}`,
        valueInputOption: 'RAW',
        resource: { values: [updatedData] },
        auth: authClient
      });

      return { success: true, message: 'Claim released successfully' };
    }

    return { success: false, message: 'Claim not found' };
  } catch (error) {
    console.error('Error releasing claim:', error.message);
    return { success: false, message: 'Failed to release claim' };
  }
}

