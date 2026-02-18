# Google Sheets Setup for Listro Imagen

This document describes the required Google Sheets structure for the Listro Imagen application.

## Required Sheets

### 1. Users Sheet
**Sheet Name:** `Users`

**Columns (A-C):**
- **A: Email** - User's email address
- **B: Password** - User's password (plain text for now)
- **C: Active** - TRUE/FALSE or 1/0 to indicate if user is active

**Example Data:**
```
Email                    | Password    | Active
john.doe@example.com     | pass123     | TRUE
jane.smith@example.com   | pass456     | TRUE
```

---

### 2. Listings Sheet
**Sheet Name:** `Listings`

**Columns (A-Q):**
- **A: seller_id** - Unique seller identifier
- **B: store_name** - Name of the store/seller
- **C: listing_id** - Amazon listing ID
- **D: item_name** - Full product name
- **E: item_description** - Product description
- **F: seller_sku** - Seller's SKU
- **G: price** - Product price (e.g., ₹899)
- **H: quantity** - Available quantity
- **I: open_date** - Date listing was created (YYYY-MM-DD)
- **J: image_url** - URL to product image
- **K: category** - Main product category
- **L: subcategory** - Product subcategory
- **M: asin1** - Primary ASIN
- **N: asin2** - Secondary ASIN (optional)
- **O: asin3** - Tertiary ASIN (optional)
- **P: status** - Listing status (Active, Inactive, etc.)
- **Q: listing_link** - Amazon product page URL

**Example Data:**
```
seller_id | store_name     | listing_id   | item_name                      | item_description           | seller_sku | price | quantity | open_date  | image_url                    | category      | subcategory      | asin1        | asin2 | asin3 | status | listing_link
SEL001    | CARETRY BEAUTY | 0513FKME4YL  | Apple Shape Fruit Basket...    | Premium quality fruit...   | SKU-CB-001 | ₹899  | 50       | 2024-01-15 | https://example.com/img.jpg  | Home & Kitchen| Kitchen Storage  | B0FBJBQH9W   |       |       | Active | https://amazon.in/dp/B0FBJBQH9W
```

---

### 3. Claims Sheet
**Sheet Name:** `Claims`

**Columns (A-F):**
- **A: asin** - The ASIN being claimed
- **B: claimed_status** - "Claimed" or "Unclaimed"
- **C: claimed_by** - Email of the person who claimed it
- **D: last_claim** - Timestamp of last claim (IST format: YYYY-MM-DD HH:MM:SS)
- **E: start_time** - When the claim started (IST)
- **F: end_time** - When the claim was released (IST), or "-" if still claimed

**Example Data:**
```
asin         | claimed_status | claimed_by              | last_claim           | start_time           | end_time
B0FBJBQH9W   | Claimed       | john.doe@example.com    | 2026-02-04 14:30:00  | 2026-02-04 14:30:00  | -
B0FBP4YFXJ   | Unclaimed     | -                       | -                    | -                    | -
```

---

## Setup Instructions

### 1. Create the Google Sheet

1. Go to [Google Sheets](https://sheets.google.com)
2. Create a new spreadsheet
3. Name it something like "Listro Imagen Database"
4. Create three sheets: `Users`, `Listings`, and `Claims`

### 2. Set Up Each Sheet

For each sheet:
1. Add the column headers in row 1 (as specified above)
2. Add your data starting from row 2

### 3. Share with Service Account

1. Get your service account email from `backend/service-account.json`
   - Look for the `client_email` field
2. Click "Share" in your Google Sheet
3. Add the service account email
4. Give it "Editor" permissions
5. Uncheck "Notify people"
6. Click "Done"

### 4. Get Sheet ID

1. Look at your Google Sheet URL
2. The Sheet ID is the long string between `/d/` and `/edit`
3. Example: `https://docs.google.com/spreadsheets/d/1tpM-uO3dG-YmvK2uHBYiZaIXsrkEhJP1pxZC-WRoguo/edit`
4. Sheet ID: `1tpM-uO3dG-YmvK2uHBYiZaIXsrkEhJP1pxZC-WRoguo`

### 5. Update Environment Variables

Add the Sheet ID to your `.env` file in the backend folder:

```env
GOOGLE_SHEET_ID=your-sheet-id-here
PORT=7000
```

---

## API Endpoints

The backend provides these endpoints to interact with the sheets:

### Authentication
- `POST /auth/login` - Verify user credentials against Users sheet

### Listings
- `GET /api/sellers/:sellerName/listings` - Get all listings for a seller

### Claims
- `GET /api/claims` - Get all claims data
- `POST /api/claims` - Claim a listing
  ```json
  {
    "asin": "B0FBJBQH9W",
    "email": "user@example.com"
  }
  ```
- `DELETE /api/claims/:asin` - Release a claim
  ```json
  {
    "email": "user@example.com"
  }
  ```

---

## Data Flow

1. **User Login**: Frontend → `/auth/login` → Users Sheet
2. **Select Seller**: Frontend fetches seller list (hardcoded for now)
3. **Load Listings**: Frontend → `/api/sellers/:sellerName/listings` → Listings Sheet
4. **Load Claims**: Frontend → `/api/claims` → Claims Sheet
5. **Claim ASIN**: User selects listings → `/api/claims` (POST) → Claims Sheet updated
6. **Release Claim**: User finishes work → `/api/claims/:asin` (DELETE) → Claims Sheet updated with end time

---

## Notes

- All timestamps are stored in IST (Indian Standard Time) format
- The Claims sheet tracks both active and completed claims
- When a listing is claimed, the `claimed_status` is set to "Claimed"
- When released, the status changes to "Unclaimed" and `end_time` is recorded
- Multiple ASINs can be claimed by different users simultaneously
- The same ASIN cannot be claimed by multiple users at the same time

---

## Security Recommendations

⚠️ **Important**: For production use:
1. Don't store passwords in plain text
2. Use proper authentication tokens (JWT)
3. Implement rate limiting
4. Add input validation and sanitization
5. Use HTTPS for all API calls
6. Implement proper error handling
7. Add logging and monitoring
