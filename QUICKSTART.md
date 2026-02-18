# 🚀 Quick Start Guide - Seller Allocation Page

Get up and running with the new Seller Allocation Page in minutes!

---

## 📋 Prerequisites

- Node.js 18+ installed
- Google account with access to Google Sheets
- A Google Cloud project with Sheets API enabled
- Service account credentials (JSON file)

---

## ⚡ Quick Setup (5 Minutes)

### Step 1: Set Up Google Sheets (2 mins)

1. **Create a new Google Sheet**
   - Go to [sheets.google.com](https://sheets.google.com)
   - Create a new spreadsheet

2. **Create 3 sheets** with these exact names:
   - `Users`
   - `Listings`
   - `Claims`

3. **Add headers to each sheet:**

**Users** (Row 1):
```
Email | Password | Active
```

**Listings** (Row 1):
```
seller_id | store_name | listing_id | item_name | item_description | seller_sku | price | quantity | open_date | image_url | category | subcategory | asin1 | asin2 | asin3 | status | listing_link
```

**Claims** (Row 1):
```
asin | claimed_status | claimed_by | last_claim | start_time | end_time
```

4. **Share the sheet**
   - Click "Share" button
   - Add your service account email (from `service-account.json`)
   - Give "Editor" permission
   - Done!

### Step 2: Configure Backend (1 min)

1. **Create `.env` file** in `backend/` folder:
```env
GOOGLE_SHEET_ID=your-sheet-id-here
PORT=7000
```

2. **Get your Sheet ID** from the URL:
```
https://docs.google.com/spreadsheets/d/[THIS-IS-YOUR-SHEET-ID]/edit
```

3. **Install dependencies:**
```bash
cd backend
npm install
```

### Step 3: Configure Frontend (1 min)

1. **Create `.env` file** in `frontend/` folder:
```env
VITE_API_URL=http://localhost:7000
```

2. **Install dependencies:**
```bash
cd frontend
npm install
```

### Step 4: Test It! (1 min)

1. **Start backend:**
```bash
cd backend
npm run dev
```

2. **Start frontend** (in a new terminal):
```bash
cd frontend
npm run dev
```

3. **Visit:** http://localhost:5173

---

## 🎯 Test with Sample Data

### Add a Test User
In the **Users** sheet, add (row 2):
```
test@example.com | test123 | TRUE
```

### Add Sample Listings
In the **Listings** sheet, add (row 2):
```
SEL001 | CARETRY BEAUTY | 0513FKME4YL | Apple Shape Fruit Basket | Premium quality basket | SKU-001 | ₹899 | 50 | 2024-01-15 | https://example.com/img.jpg | Home & Kitchen | Kitchen Storage | B0FBJBQH9W | | | Active | https://amazon.in/dp/B0FBJBQH9W
```

### Test the Flow

1. **Login:**
   - Email: `test@example.com`
   - Password: `test123`

2. **Select Seller:**
   - Choose "CARETRY BEAUTY"

3. **View Data:**
   - See the full listing table
   - Download the CSV

4. **Claim a Listing:**
   - Check a checkbox
   - Verify it updates in Claims sheet

---

## 📖 What You Get

### 1. Full Listing Data Table
Shows all 17 columns of product information with:
- Scrollable horizontal view
- Clean, organized layout
- Clickable links

### 2. Download Button
Click to download all listings as CSV file

### 3. Claims Management
- Select listings to work on
- See who's working on what
- Track start/end times
- Prevent duplicate work

### 4. Work Type Selection
Choose between:
- 📊 Infographics
- ⭐ A++ Content
- 🏪 Brand Store
- 🎯 A++ Special

### 5. How It Works Guide
Six clear steps explaining the workflow

---

## 🔧 Quick Troubleshooting

### Backend won't start
```bash
# Check if port 7000 is in use
lsof -i :7000

# Kill the process if needed
kill -9 [PID]

# Try a different port
PORT=8000 npm run dev
```

### Frontend can't connect to backend
1. Check backend is running
2. Verify `VITE_API_URL` in `.env`
3. Check browser console for errors
4. Try: `http://localhost:7000/auth/login` (should return 400)

### Google Sheets errors
1. Verify service account email is correct
2. Check sheet is shared with "Editor" access
3. Verify Sheet ID in `.env`
4. Check sheet names match exactly (case-sensitive)

### No listings showing
1. Check Listings sheet has data
2. Verify `store_name` matches exactly
3. Check data starts from row 2 (row 1 = headers)
4. Look at browser DevTools Console for errors

---

## 📁 Project Structure

```
listro-imagen/
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   │   └── SellerAllocationPage.jsx    ← Main page
│   │   └── api/
│   │       └── listingsApi.js              ← API calls
│   └── .env                                 ← VITE_API_URL
│
├── backend/
│   ├── index.js                             ← Server & routes
│   ├── sheets.js                            ← Sheets API
│   ├── service-account.json                 ← Credentials
│   └── .env                                 ← Config
│
└── Documentation files (you're reading one!)
```

---

## 🎨 Key Features

### ✅ Currently Working (Mock Data)
- [x] Beautiful UI with gradient design
- [x] Full listing data table (17 columns)
- [x] CSV download functionality
- [x] Claim status display
- [x] Work type selection
- [x] How It Works guide
- [x] Responsive design

### 🔄 Ready for Integration
- [ ] Load real data from Google Sheets
- [ ] Live claim/unclaim functionality
- [ ] Real-time status updates
- [ ] Multi-user collaboration

---

## 📝 Next Steps

### For Development
1. Populate Google Sheets with real data
2. Test all API endpoints
3. Integrate frontend with backend (see [FRONTEND_INTEGRATION.md](./FRONTEND_INTEGRATION.md))
4. Add error handling and loading states
5. Test with multiple users

### For Production
1. Set up proper authentication (JWT)
2. Hash passwords (bcrypt)
3. Add HTTPS
4. Implement rate limiting
5. Set up monitoring
6. Deploy to hosting service

---

## 📚 Documentation

- **[GOOGLE_SHEETS_SETUP.md](./GOOGLE_SHEETS_SETUP.md)** - Detailed sheets setup
- **[FRONTEND_INTEGRATION.md](./FRONTEND_INTEGRATION.md)** - Connect frontend to backend
- **[SELLER_ALLOCATION_SUMMARY.md](./SELLER_ALLOCATION_SUMMARY.md)** - Complete feature list
- **[SYSTEM_ARCHITECTURE.md](./SYSTEM_ARCHITECTURE.md)** - System design & architecture

---

## 🆘 Need Help?

### Check the logs
**Backend:**
```bash
cd backend
npm run dev
# Watch for errors in terminal
```

**Frontend:**
```bash
# Open browser DevTools (F12)
# Check Console and Network tabs
```

### Test API directly
```bash
# Test login
curl -X POST http://localhost:7000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"test123"}'

# Test listings
curl http://localhost:7000/api/sellers/CARETRY%20BEAUTY/listings

# Test claims
curl http://localhost:7000/api/claims
```

### Common Issues

**"Failed to fetch"**
- Backend not running
- Wrong URL in `.env`
- CORS issue (check backend logs)

**"Sheet not found"**
- Wrong Sheet ID
- Service account not shared
- Sheet name mismatch

**"Credentials invalid"**
- User not in Users sheet
- Wrong password
- Active = FALSE

---

## 🎉 Success!

If you can:
1. ✅ Login
2. ✅ See a seller in dropdown
3. ✅ View listings (even if mock data)
4. ✅ Download CSV

**You're ready to go!** 🚀

Next step: Follow [FRONTEND_INTEGRATION.md](./FRONTEND_INTEGRATION.md) to connect to real data.

---

## 💡 Tips

- Start with a small dataset (5-10 listings) for testing
- Keep mock data commented out for easy fallback
- Use browser DevTools Network tab to debug API calls
- Check Google Sheets directly to verify updates
- Test with multiple browser tabs to simulate multiple users

---

## 🏆 You're All Set!

The Seller Allocation Page is now ready to use. It provides a clean, professional interface for managing seller listings and team collaboration.

Happy coding! 🎨✨
