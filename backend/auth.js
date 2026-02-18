import jwt from 'jsonwebtoken';
import { getUserFromSheet } from './sheets.js';

const JWT_SECRET = process.env.JWT_SECRET || 'your-secret-key-change-this';
const JWT_EXPIRY = process.env.JWT_EXPIRY || '2h';

/**
 * Authenticate user by checking credentials against Google Sheets
 * @param {string} email - User email
 * @param {string} password - User password
 * @returns {Promise<{success: boolean, token?: string, email?: string, error?: string}>}
 */
export async function loginUser(email, password) {
  try {
    // Fetch user data from Google Sheets
    const user = await getUserFromSheet(email);

    if (!user) {
      return {
        success: false,
        error: 'Invalid credentials'
      };
    }

    // Verify password matches exactly
    if (user.password !== password) {
      return {
        success: false,
        error: 'Invalid credentials'
      };
    }

    // Check if user is active (must be "TRUE" or "1" as string)
    const isActive = user.active === 'TRUE' || user.active === '1' || user.active === true;
    if (!isActive) {
      return {
        success: false,
        error: 'Account is not active'
      };
    }

    // Generate JWT token
    const token = jwt.sign(
      { email: user.email },
      JWT_SECRET,
      { expiresIn: JWT_EXPIRY }
    );

    return {
      success: true,
      token,
      email: user.email
    };
  } catch (error) {
    console.error('Login error:', error);
    return {
      success: false,
      error: 'Authentication failed'
    };
  }
}

/**
 * Verify JWT token
 * @param {string} token - JWT token to verify
 * @returns {{valid: boolean, email?: string, error?: string}}
 */
export function verifyToken(token) {
  try {
    const decoded = jwt.verify(token, JWT_SECRET);
    return {
      valid: true,
      email: decoded.email
    };
  } catch (error) {
    return {
      valid: false,
      error: error.message
    };
  }
}
