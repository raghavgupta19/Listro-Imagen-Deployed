import express from 'express';
import cors from 'cors';
import dotenv from 'dotenv';
import { GoogleAuth } from 'google-auth-library';
import { verifyUserCredentials } from './sheets.js';
import { 
  getSellers,
  getSellerListings, 
  getClaimsData, 
  claimListing, 
  releaseClaim 
} from './bigquery.js';

// Load environment variables
dotenv.config();

// Initialize Google Auth for generating ID tokens
const auth = new GoogleAuth({
  scopes: 'https://www.googleapis.com/auth/cloud-platform'
});

// Initialize Express app
const app = express();
const PORT = process.env.PORT || 7000;

// Enable CORS - Allow all origins since services are now public
app.use(cors({
  origin: '*',
  methods: ['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'],
  credentials: false,
  optionsSuccessStatus: 200,
  allowedHeaders: ['Content-Type', 'Authorization']
}));
app.use(express.json());

/**
 * Authentication Middleware
 * Verifies ID token on protected endpoints
 */
const authenticateToken = async (req, res, next) => {
  const authHeader = req.headers['authorization'];
  const token = authHeader && authHeader.split(' ')[1]; // Bearer TOKEN

  if (!token) {
    return res.status(401).json({
      success: false,
      error: 'Authorization token required'
    });
  }

  try {
    // Verify the token
    const client = await auth.getClient();
    const ticket = await client.verifyIdToken({
      idToken: token,
      audience: process.env.SERVICE_URL || `https://listro-imagen-nodebackend-648176215467.asia-south1.run.app`
    });

    req.user = ticket.getPayload();
    next();
  } catch (error) {
    console.error('Token verification error:', error);
    return res.status(403).json({
      success: false,
      error: 'Invalid or expired token'
    });
  }
};

/**
 * Login Route
 * POST /auth/login
 * Body: { email, password }
 * Returns: { success: true, email } or { success: false, error: "message" }
 */
app.post('/auth/login', async (req, res) => {
  try {
    const { email, password } = req.body;

    if (!email || !password) {
      return res.status(400).json({
        success: false,
        error: 'Email and password are required'
      });
    }

    const result = await verifyUserCredentials(email, password);

    if (result.valid) {
      return res.json({
        success: true,
        email: email
      });
    } else {
      return res.status(401).json({
        success: false,
        error: result.message || 'Invalid credentials'
      });
    }
  } catch (error) {
    console.error('Login error:', error);
    res.status(500).json({
      success: false,
      error: 'Server error'
    });
  }
});

/**
 * Get ID Token Route
 * POST /auth/token
 * Body: { email, password }
 * Returns: { token, expiresIn }
 * Used by frontend to authenticate subsequent requests to private backend
 */
app.post('/auth/token', async (req, res) => {
  try {
    const { email, password } = req.body;

    if (!email || !password) {
      return res.status(400).json({
        success: false,
        error: 'Email and password are required'
      });
    }

    // Verify credentials first
    const result = await verifyUserCredentials(email, password);
    if (!result.valid) {
      return res.status(401).json({
        success: false,
        error: 'Invalid credentials'
      });
    }

    // Get the service account client
    const client = await auth.getClient();
    
    // Generate ID token for this service (self-referential for frontend auth)
    const serviceURL = process.env.SERVICE_URL || `https://listro-imagen-nodebackend-648176215467.asia-south1.run.app`;
    
    const idToken = await client.idTokenProvider.fetchIdToken(serviceURL);

    return res.json({
      success: true,
      token: idToken,
      expiresIn: 3600,
      email: email
    });
  } catch (error) {
    console.error('Token generation error:', error);
    res.status(500).json({
      success: false,
      error: 'Failed to generate token'
    });
  }
});

/**
 * Get Sellers List Route
 * GET /api/sellers
 * Returns: Array of seller objects with { id, name, totalAsins }
 */
app.get('/api/sellers', async (req, res) => {
  try {
    const sellers = await getSellers();

    return res.json({
      success: true,
      data: sellers,
      count: sellers.length
    });
  } catch (error) {
    console.error('Get sellers error:', error);
    res.status(500).json({
      success: false,
      error: 'Failed to fetch sellers'
    });
  }
});

/**
 * Get Seller Listings Route
 * GET /api/sellers/:sellerName/listings
 * Returns: Array of listing objects
 */
app.get('/api/sellers/:sellerName/listings', async (req, res) => {
  try {
    const { sellerName } = req.params;

    if (!sellerName) {
      return res.status(400).json({
        success: false,
        error: 'Seller name is required'
      });
    }

    const listings = await getSellerListings(sellerName);

    return res.json({
      success: true,
      data: listings,
      count: listings.length
    });
  } catch (error) {
    console.error('Get listings error:', error);
    res.status(500).json({
      success: false,
      error: 'Server error'
    });
  }
});

/**
 * Get Claims Data Route
 * GET /api/claims
 * Returns: Object mapping ASINs to claim data
 */
app.get('/api/claims', async (req, res) => {
  try {
    const claimsData = await getClaimsData();

    return res.json({
      success: true,
      data: claimsData
    });
  } catch (error) {
    console.error('Get claims error:', error);
    res.status(500).json({
      success: false,
      error: 'Server error'
    });
  }
});

/**
 * Claim a Listing Route
 * POST /api/claims
 * Body: { asin, email, storeName, listingId, itemName }
 * Returns: { success: true/false, message }
 */
app.post('/api/claims', async (req, res) => {
  try {
    const { asin, email, storeName, listingId, itemName } = req.body;

    if (!asin || !email) {
      return res.status(400).json({
        success: false,
        error: 'ASIN and email are required'
      });
    }

    const result = await claimListing(asin, email, {
      storeName,
      listingId,
      itemName
    });

    if (result.success) {
      return res.json(result);
    } else {
      return res.status(400).json(result);
    }
  } catch (error) {
    console.error('Claim listing error:', error);
    res.status(500).json({
      success: false,
      error: 'Server error'
    });
  }
});

/**
 * Release a Claim Route
 * DELETE /api/claims/:asin
 * Body: { email }
 * Returns: { success: true/false, message }
 */
app.delete('/api/claims/:asin', async (req, res) => {
  try {
    const { asin } = req.params;
    const { email } = req.body;

    if (!asin || !email) {
      return res.status(400).json({
        success: false,
        error: 'ASIN and email are required'
      });
    }

    const result = await releaseClaim(asin, email);

    if (result.success) {
      return res.json(result);
    } else {
      return res.status(400).json(result);
    }
  } catch (error) {
    console.error('Release claim error:', error);
    res.status(500).json({
      success: false,
      error: 'Server error'
    });
  }
});

app.listen(PORT, () => {
  console.log(`🟦 Listro Imagen Backend running on http://localhost:${PORT}`);
  console.log(`   - POST   /auth/login                         → Validate credentials`);
  console.log(`   - GET    /api/sellers                        → Get all sellers`);
  console.log(`   - GET    /api/sellers/:sellerName/listings   → Get seller listings`);
  console.log(`   - GET    /api/claims                         → Get all claims data`);
  console.log(`   - POST   /api/claims                         → Claim a listing`);
  console.log(`   - DELETE /api/claims/:asin                   → Release a claim`);
});

export default app;
