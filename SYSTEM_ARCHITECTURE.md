# System Architecture Diagram

## Component Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         FRONTEND (React)                         │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────────────────────────────────────────────┐      │
│  │         SellerAllocationPage.jsx                     │      │
│  │  ┌────────────────────────────────────────────────┐ │      │
│  │  │  Step 1: Select Seller (Dropdown)              │ │      │
│  │  └────────────────────────────────────────────────┘ │      │
│  │                         ↓                            │      │
│  │  ┌────────────────────────────────────────────────┐ │      │
│  │  │  Full Listing Data Table (17 columns)         │ │      │
│  │  │  • seller_id  • store_name  • listing_id      │ │      │
│  │  │  • item_name  • description • seller_sku      │ │      │
│  │  │  • price • quantity • dates • images          │ │      │
│  │  │  • categories • ASINs • status • links        │ │      │
│  │  └────────────────────────────────────────────────┘ │      │
│  │                         ↓                            │      │
│  │  ┌────────────────────────────────────────────────┐ │      │
│  │  │  📥 Download Full Data Sheet Button           │ │      │
│  │  └────────────────────────────────────────────────┘ │      │
│  │                         ↓                            │      │
│  │  ┌────────────────────────────────────────────────┐ │      │
│  │  │  Select Listings to Optimize Table            │ │      │
│  │  │  • Checkboxes for selection                   │ │      │
│  │  │  • Claim Status (Claimed/Unclaimed)           │ │      │
│  │  │  • Claimed By (email)                         │ │      │
│  │  │  • Timestamps (IST)                           │ │      │
│  │  └────────────────────────────────────────────────┘ │      │
│  │                         ↓                            │      │
│  │  ┌────────────────────────────────────────────────┐ │      │
│  │  │  ➕ New Listing  |  Continue Selected →       │ │      │
│  │  └────────────────────────────────────────────────┘ │      │
│  │                         ↓                            │      │
│  │  ┌────────────────────────────────────────────────┐ │      │
│  │  │  Step 3: Work Type Selection                  │ │      │
│  │  │  📊 Infographics  ⭐ A++  🏪 Store  🎯 Special│ │      │
│  │  └────────────────────────────────────────────────┘ │      │
│  │                         ↓                            │      │
│  │  ┌────────────────────────────────────────────────┐ │      │
│  │  │  ❓ How It Works? (6 Step Cards)              │ │      │
│  │  └────────────────────────────────────────────────┘ │      │
│  └──────────────────────────────────────────────────────┘      │
│                                                                  │
│  ┌──────────────────────────────────────────────────────┐      │
│  │         API Client (listingsApi.js)                  │      │
│  │  • getSellerListings()                               │      │
│  │  • getClaimsData()                                   │      │
│  │  • claimListing()                                    │      │
│  │  • releaseClaim()                                    │      │
│  └──────────────────────────────────────────────────────┘      │
└───────────────────────────┬─────────────────────────────────────┘
                            │ HTTP/REST API
                            │ (JSON)
                            ↓
┌─────────────────────────────────────────────────────────────────┐
│                      BACKEND (Express.js)                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────────────────────────────────────────────┐      │
│  │              API Routes (index.js)                   │      │
│  │                                                       │      │
│  │  POST   /auth/login                                  │      │
│  │         → Verify user credentials                    │      │
│  │                                                       │      │
│  │  GET    /api/sellers/:sellerName/listings           │      │
│  │         → Get all listings for seller                │      │
│  │                                                       │      │
│  │  GET    /api/claims                                  │      │
│  │         → Get all claim data                         │      │
│  │                                                       │      │
│  │  POST   /api/claims                                  │      │
│  │         → Claim a listing (ASIN + email)             │      │
│  │                                                       │      │
│  │  DELETE /api/claims/:asin                            │      │
│  │         → Release a claim                            │      │
│  └──────────────────────────────────────────────────────┘      │
│                            ↓                                     │
│  ┌──────────────────────────────────────────────────────┐      │
│  │         Google Sheets API (sheets.js)                │      │
│  │                                                       │      │
│  │  • getUserFromSheet()                                │      │
│  │  • verifyUserCredentials()                           │      │
│  │  • getSellerListings()                               │      │
│  │  • getClaimsData()                                   │      │
│  │  • claimListing()                                    │      │
│  │  • releaseClaim()                                    │      │
│  └──────────────────────────────────────────────────────┘      │
└───────────────────────────┬─────────────────────────────────────┘
                            │ Google Sheets API
                            │ (OAuth2 Service Account)
                            ↓
┌─────────────────────────────────────────────────────────────────┐
│                      GOOGLE SHEETS                               │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────────────────────────────────────────────┐      │
│  │  📄 Sheet 1: Users                                   │      │
│  │  ┌──────────┬──────────┬────────┐                   │      │
│  │  │  Email   │ Password │ Active │                   │      │
│  │  ├──────────┼──────────┼────────┤                   │      │
│  │  │ user@... │ pass123  │  TRUE  │                   │      │
│  │  └──────────┴──────────┴────────┘                   │      │
│  └──────────────────────────────────────────────────────┘      │
│                                                                  │
│  ┌──────────────────────────────────────────────────────┐      │
│  │  📄 Sheet 2: Listings (17 columns)                   │      │
│  │  ┌────────┬────────┬────────┬──────┬─────┬───────┐  │      │
│  │  │ sel_id │ store  │ list_id│ name │ ... │ link  │  │      │
│  │  ├────────┼────────┼────────┼──────┼─────┼───────┤  │      │
│  │  │ SEL001 │ CARETRY│ 0513FK │ App..│ ... │ http..│  │      │
│  │  │ SEL001 │ CARETRY│ 0514FO │ 2in1.│ ... │ http..│  │      │
│  │  └────────┴────────┴────────┴──────┴─────┴───────┘  │      │
│  └──────────────────────────────────────────────────────┘      │
│                                                                  │
│  ┌──────────────────────────────────────────────────────┐      │
│  │  📄 Sheet 3: Claims                                   │      │
│  │  ┌──────┬────────┬──────────┬──────────┬───────┬────┐│      │
│  │  │ ASIN │ Status │ Claimedby│LastClaim │ Start │ End││      │
│  │  ├──────┼────────┼──────────┼──────────┼───────┼────┤│      │
│  │  │B0FB..│Claimed │john@...  │2026-02-04│14:30  │ -  ││      │
│  │  │B0FBP.│Unclaim.│    -     │    -     │  -    │ -  ││      │
│  │  └──────┴────────┴──────────┴──────────┴───────┴────┘│      │
│  └──────────────────────────────────────────────────────┘      │
└─────────────────────────────────────────────────────────────────┘
```

---

## Data Flow Diagrams

### 1. User Login Flow
```
┌──────────┐      ┌──────────┐      ┌──────────┐      ┌──────────┐
│  User    │──1──→│ Frontend │──2──→│ Backend  │──3──→│  Sheets  │
│  (Login) │      │  (Form)  │      │(Validate)│      │ (Users)  │
└──────────┘      └──────────┘      └──────────┘      └──────────┘
                        ↑                  │
                        └────────4─────────┘
                        (Success/Failure)
```

### 2. Load Listings Flow
```
┌──────────┐      ┌──────────┐      ┌──────────┐      ┌──────────┐
│  User    │──1──→│ Frontend │──2──→│ Backend  │──3──→│  Sheets  │
│ (Select  │      │ (Seller  │      │   GET    │      │(Listings)│
│  Seller) │      │ Change)  │      │          │      │          │
└──────────┘      └──────────┘      └──────────┘      └──────────┘
                        ↑                  │
                        └────────4─────────┘
                        (Listing Data Array)
                        
                  ┌──────────┐      ┌──────────┐      ┌──────────┐
                  │ Frontend │──5──→│ Backend  │──6──→│  Sheets  │
                  │ (Parallel│      │   GET    │      │ (Claims) │
                  │  Call)   │      │          │      │          │
                  └──────────┘      └──────────┘      └──────────┘
                        ↑                  │
                        └────────7─────────┘
                        (Claims Data Map)
```

### 3. Claim Listing Flow
```
┌──────────┐      ┌──────────┐      ┌──────────┐      ┌──────────┐
│  User    │──1──→│ Frontend │──2──→│ Backend  │──3──→│  Sheets  │
│ (Select  │      │(Checkbox)│      │   POST   │      │ (Claims) │
│  ASIN)   │      │          │      │ /claims  │      │  INSERT/ │
│          │      │          │      │          │      │  UPDATE  │
└──────────┘      └──────────┘      └──────────┘      └──────────┘
                        ↑                  │
                        └────────4─────────┘
                        (Success + Updated Claims)
                        │
                        ↓
                  ┌──────────┐
                  │ Frontend │
                  │ (Refresh │
                  │  Claims) │
                  └──────────┘
```

### 4. Release Claim Flow
```
┌──────────┐      ┌──────────┐      ┌──────────┐      ┌──────────┐
│  User    │──1──→│ Frontend │──2──→│ Backend  │──3──→│  Sheets  │
│(Unselect │      │(Checkbox)│      │  DELETE  │      │ (Claims) │
│  ASIN)   │      │          │      │ /claims  │      │  UPDATE  │
│          │      │          │      │          │      │ end_time │
└──────────┘      └──────────┘      └──────────┘      └──────────┘
                        ↑                  │
                        └────────4─────────┘
                        (Success + Updated Claims)
```

### 5. Download Data Flow
```
┌──────────┐      ┌──────────┐      ┌──────────┐
│  User    │──1──→│ Frontend │──2──→│ Browser  │
│ (Click   │      │(Generate │      │(Download)│
│ Download)│      │   CSV)   │      │          │
└──────────┘      └──────────┘      └──────────┘
                        │
                        │ (Client-side only,
                        │  no backend call)
                        ↓
                  ┌──────────┐
                  │   File   │
                  │  System  │
                  │ (Saved)  │
                  └──────────┘
```

---

## Technology Stack

```
┌─────────────────────────────────────────────────────┐
│                    FRONTEND                          │
├─────────────────────────────────────────────────────┤
│  • React 18.x                                        │
│  • React Router (Navigation)                         │
│  • Vite (Build Tool)                                 │
│  • CSS-in-JS (Inline Styles)                         │
│  • Fetch API (HTTP Client)                           │
└─────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────┐
│                    BACKEND                           │
├─────────────────────────────────────────────────────┤
│  • Node.js 18+                                       │
│  • Express.js (Web Framework)                        │
│  • googleapis (Google Sheets API)                    │
│  • CORS (Cross-Origin Resource Sharing)              │
│  • dotenv (Environment Variables)                    │
└─────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────┐
│                 DATA STORAGE                         │
├─────────────────────────────────────────────────────┤
│  • Google Sheets (Database)                          │
│  • Service Account Authentication                    │
│  • IST Timezone for Timestamps                       │
└─────────────────────────────────────────────────────┘
```

---

## File Structure

```
listro-imagen/
│
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   │   └── SellerAllocationPage.jsx  ← Main component
│   │   ├── api/
│   │   │   └── listingsApi.js            ← API client
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── .env                               ← VITE_API_URL
│   └── package.json
│
├── backend/
│   ├── index.js                           ← Express server + routes
│   ├── sheets.js                          ← Google Sheets integration
│   ├── service-account.json               ← Google credentials
│   ├── .env                               ← GOOGLE_SHEET_ID, PORT
│   └── package.json
│
├── GOOGLE_SHEETS_SETUP.md                 ← Setup instructions
├── FRONTEND_INTEGRATION.md                ← Integration guide
├── SELLER_ALLOCATION_SUMMARY.md           ← Feature overview
├── SYSTEM_ARCHITECTURE.md                 ← This file
└── README.md
```

---

## Security Architecture

```
┌─────────────────────────────────────────────────────┐
│              SECURITY LAYERS                         │
├─────────────────────────────────────────────────────┤
│                                                      │
│  Layer 1: Frontend Validation                       │
│  • Email format validation                          │
│  • Required field checks                            │
│  • Client-side input sanitization                   │
│                                                      │
│  Layer 2: Backend Validation                        │
│  • Request body validation                          │
│  • Email/password verification                      │
│  • CORS policy enforcement                          │
│                                                      │
│  Layer 3: Google Sheets API                         │
│  • Service account authentication                   │
│  • OAuth2 token management                          │
│  • Scoped API permissions                           │
│                                                      │
│  Layer 4: Data Protection                           │
│  • Environment variables for secrets                │
│  • .gitignore for sensitive files                   │
│  • HTTPS for production (recommended)               │
│                                                      │
└─────────────────────────────────────────────────────┘

⚠️  CURRENT LIMITATIONS:
   • Passwords stored in plain text (NOT FOR PRODUCTION)
   • No JWT/session management
   • No rate limiting
   • No request logging
   • No input sanitization for XSS
```

---

## Deployment Architecture (Recommended)

```
                    ┌───────────────────┐
                    │   Users/Browsers   │
                    └─────────┬─────────┘
                              │ HTTPS
                              ↓
                    ┌───────────────────┐
                    │  Load Balancer /  │
                    │   CDN (optional)  │
                    └─────────┬─────────┘
                              │
              ┌───────────────┴───────────────┐
              │                               │
              ↓                               ↓
    ┌─────────────────┐           ┌─────────────────┐
    │  Frontend       │           │  Backend        │
    │  (Static Host)  │           │  (Node Server)  │
    │  • Vercel       │           │  • Railway      │
    │  • Netlify      │           │  • Render       │
    │  • Cloudflare   │           │  • Heroku       │
    └─────────────────┘           └────────┬────────┘
                                           │
                                           │ API
                                           ↓
                                  ┌─────────────────┐
                                  │ Google Sheets   │
                                  │     API         │
                                  └─────────────────┘
```

---

## Scalability Considerations

### Current Limitations
- **Google Sheets API**: 60 requests/minute/user
- **Sheet Size**: Max 5 million cells per sheet
- **Response Time**: ~500-2000ms per API call
- **Concurrent Users**: Limited by API quotas

### Future Improvements
```
Phase 1 (Current):
- Google Sheets as database
- Synchronous API calls
- Client-side data processing

Phase 2 (Scale):
- Add Redis for caching
- Implement WebSockets for real-time updates
- Database replication

Phase 3 (Enterprise):
- Migrate to PostgreSQL/MongoDB
- Microservices architecture
- Message queues (RabbitMQ/Kafka)
- Container orchestration (Kubernetes)
```

---

## Monitoring & Observability

### Recommended Tools
```
┌─────────────────────────────────────────┐
│  Frontend Monitoring                    │
│  • Google Analytics                     │
│  • Sentry (Error tracking)              │
│  • LogRocket (Session replay)           │
└─────────────────────────────────────────┘

┌─────────────────────────────────────────┐
│  Backend Monitoring                     │
│  • PM2 (Process management)             │
│  • Winston/Morgan (Logging)             │
│  • New Relic / DataDog (APM)            │
└─────────────────────────────────────────┘

┌─────────────────────────────────────────┐
│  Infrastructure                         │
│  • Uptime monitoring                    │
│  • API latency tracking                 │
│  • Google Sheets quota monitoring       │
└─────────────────────────────────────────┘
```

---

This architecture provides a clear, scalable foundation for the Listro Imagen Seller Allocation system while maintaining flexibility for future enhancements.
