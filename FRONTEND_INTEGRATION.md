# Frontend API Integration Guide

This guide explains how to integrate the new API endpoints with the Seller Allocation Page frontend.

## Current Implementation

The `SellerAllocationPage.jsx` currently uses **mock data** for demonstration purposes. To integrate with the real backend API, follow these steps:

---

## Step 1: Import API Functions

At the top of `SellerAllocationPage.jsx`, add:

```javascript
import { 
  getSellerListings, 
  getClaimsData, 
  claimListing, 
  releaseClaim 
} from '../api/listingsApi';
```

---

## Step 2: Replace Mock Data with API Calls

### A. Load Listings When Seller is Selected

Replace the `handleSellerChange` function:

```javascript
const handleSellerChange = async (e) => {
  const seller = e.target.value;
  setSelectedSeller(seller);
  setSelectedAsins([]);
  
  if (seller) {
    // Fetch real data from API
    const listingsResult = await getSellerListings(seller);
    const claimsResult = await getClaimsData();
    
    if (listingsResult.success) {
      setFullListingData(listingsResult.listings);
    }
    
    if (claimsResult.success) {
      setClaimsData(claimsResult.claims);
    }
  }
};
```

### B. Add State Management

Add these state variables at the top of the component:

```javascript
const [fullListingData, setFullListingData] = useState([]);
const [claimsData, setClaimsData] = useState({});
const [loading, setLoading] = useState(false);
```

### C. Update the Current Data Reference

Replace:
```javascript
const currentFullData = selectedSeller ? (fullListingDataBySellerName[selectedSeller] || []) : [];
```

With:
```javascript
const currentFullData = fullListingData;
```

---

## Step 3: Implement Claim Functionality

### A. Handle Checkbox Selection with Claiming

Update `handleAsinToggle` to actually claim/release ASINs:

```javascript
const handleAsinToggle = async (asin) => {
  if (selectedAsins.includes(asin)) {
    // Unclaim the ASIN
    const result = await releaseClaim(asin, email);
    if (result.success) {
      setSelectedAsins(selectedAsins.filter(a => a !== asin));
      // Refresh claims data
      const claimsResult = await getClaimsData();
      if (claimsResult.success) {
        setClaimsData(claimsResult.claims);
      }
    } else {
      alert('Failed to release claim: ' + result.error);
    }
  } else {
    // Claim the ASIN
    const result = await claimListing(asin, email);
    if (result.success) {
      setSelectedAsins([...selectedAsins, asin]);
      // Refresh claims data
      const claimsResult = await getClaimsData();
      if (claimsResult.success) {
        setClaimsData(claimsResult.claims);
      }
    } else {
      alert('Failed to claim listing: ' + result.error);
    }
  }
};
```

### B. Get Claim Info Dynamically

In the render section where you map over listings:

```javascript
const claimInfo = claimsData[item.asin1] || {
  claimedStatus: 'Unclaimed',
  claimedBy: '-',
  lastClaim: '-',
  startTime: '-',
  endTime: '-'
};
```

---

## Step 4: Add Loading States

Add loading indicators while fetching data:

```javascript
{loading && (
  <div style={styles.loadingOverlay}>
    <div style={styles.spinner}>Loading...</div>
  </div>
)}
```

Add to styles:
```javascript
loadingOverlay: {
  position: 'fixed',
  top: 0,
  left: 0,
  right: 0,
  bottom: 0,
  background: 'rgba(0, 0, 0, 0.7)',
  display: 'flex',
  alignItems: 'center',
  justifyContent: 'center',
  zIndex: 9999
},
spinner: {
  color: '#00ffc8',
  fontSize: '1.5rem',
  fontWeight: '700'
}
```

---

## Step 5: Environment Configuration

Create a `.env` file in the `frontend` folder:

```env
VITE_API_URL=http://localhost:7000
```

For production:
```env
VITE_API_URL=https://your-production-api.com
```

---

## Step 6: Error Handling

Add comprehensive error handling:

```javascript
const handleSellerChange = async (e) => {
  const seller = e.target.value;
  setSelectedSeller(seller);
  setSelectedAsins([]);
  
  if (seller) {
    setLoading(true);
    try {
      const [listingsResult, claimsResult] = await Promise.all([
        getSellerListings(seller),
        getClaimsData()
      ]);
      
      if (listingsResult.success) {
        setFullListingData(listingsResult.listings);
      } else {
        alert('Failed to load listings: ' + listingsResult.error);
      }
      
      if (claimsResult.success) {
        setClaimsData(claimsResult.claims);
      } else {
        console.error('Failed to load claims:', claimsResult.error);
      }
    } catch (error) {
      console.error('Error loading data:', error);
      alert('An error occurred while loading data');
    } finally {
      setLoading(false);
    }
  }
};
```

---

## Step 7: Testing

### Test Backend API
1. Start the backend: `cd backend && npm run dev`
2. Test endpoints using curl or Postman:

```bash
# Test login
curl -X POST http://localhost:7000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"test123"}'

# Test get listings
curl http://localhost:7000/api/sellers/CARETRY%20BEAUTY/listings

# Test get claims
curl http://localhost:7000/api/claims

# Test claim listing
curl -X POST http://localhost:7000/api/claims \
  -H "Content-Type: application/json" \
  -d '{"asin":"B0FBJBQH9W","email":"test@example.com"}'
```

### Test Frontend Integration
1. Start frontend: `cd frontend && npm run dev`
2. Login with a valid user
3. Select a seller
4. Verify listings load from API
5. Try selecting/claiming ASINs
6. Check that claims are updated in Google Sheets

---

## Migration Checklist

- [ ] Set up Google Sheets with required structure (see GOOGLE_SHEETS_SETUP.md)
- [ ] Share sheet with service account
- [ ] Update backend .env with GOOGLE_SHEET_ID
- [ ] Test backend endpoints
- [ ] Create frontend .env with VITE_API_URL
- [ ] Import API functions in SellerAllocationPage.jsx
- [ ] Replace mock data with API calls
- [ ] Add state management for listings and claims
- [ ] Implement claim/unclaim functionality
- [ ] Add loading states
- [ ] Add error handling
- [ ] Test full flow end-to-end
- [ ] Remove mock data constants (optional)

---

## Notes

- Keep mock data commented out for easy fallback during development
- Consider adding a "Refresh" button to manually reload data
- Implement optimistic UI updates for better UX
- Add debouncing for rapid checkbox clicks
- Consider websockets for real-time claim updates in the future

---

## Optional Enhancements

1. **Auto-refresh**: Periodically fetch claims data to show real-time updates
   ```javascript
   useEffect(() => {
     const interval = setInterval(async () => {
       if (selectedSeller) {
         const result = await getClaimsData();
         if (result.success) setClaimsData(result.claims);
       }
     }, 30000); // Every 30 seconds
     
     return () => clearInterval(interval);
   }, [selectedSeller]);
   ```

2. **Batch Operations**: Allow claiming multiple ASINs at once
3. **Conflict Detection**: Warn if trying to claim an already-claimed ASIN
4. **History View**: Show claim history for each ASIN
5. **Export Claims**: Download claims report as CSV
