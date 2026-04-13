# Fix Events & Gallery Fetching Issues

## ✅ Issues Fixed:

### Issue 1: Events Not Fetching Properly
**Problem:**
- Home page was only fetching 3 events (`page_size: 3`)
- Gallery page was only fetching 3 featured + 6 recent events
- Many events were not being displayed

**Fix Applied:**
- ✅ Home page: Increased `page_size` from 3 to 20
- ✅ Gallery page: Increased featured events from 3 to 20, recent events from 6 to 50

### Issue 2: Gallery Images Not Fetching (25+ images missing)
**Problem:**
- EventGallery component was fetching events with `page_size: 100`
- If there were more than 100 events, images from events beyond page 1 were not fetched
- This caused many gallery images to be missing

**Fix Applied:**
- ✅ EventGallery now fetches with `page_size: 1000` initially
- ✅ If there are more events, it automatically fetches remaining pages
- ✅ All events (and their images) are now fetched regardless of total count

## 📝 Changes Made:

### 1. `frontend/src/pages/Home.tsx`
```typescript
// Before
page_size: 3

// After
page_size: 20
```

### 2. `frontend/src/pages/Gallery.tsx`
```typescript
// Before
featuredEvents: page_size: 3
recentEvents: page_size: 6

// After
featuredEvents: page_size: 20
recentEvents: page_size: 50
```

### 3. `frontend/src/components/gallery/EventGallery.tsx`
```typescript
// Before
page_size: 100  // Limited to 100 events

// After
page_size: 1000  // Fetch up to 1000 per page
// + Automatic pagination to fetch ALL remaining events
```

## 🧪 Test:

1. **Refresh the frontend:**
   ```powershell
   # If frontend is running, it should auto-reload
   # Or restart:
   cd frontend
   npm run dev
   ```

2. **Check Home page:**
   - Should show up to 20 events (instead of 3)

3. **Check Gallery page:**
   - Should show more featured events (up to 20)
   - Should show more recent events (up to 50)
   - Gallery images section should show ALL images from ALL events

4. **Verify in browser console:**
   - Check Network tab to see API calls
   - Should see requests with larger `page_size` values
   - EventGallery should fetch multiple pages if needed

## ✅ Expected Results:

- ✅ **Home page:** Shows up to 20 events
- ✅ **Gallery page:** Shows more events (20 featured + 50 recent)
- ✅ **Gallery images:** All 25+ images should now be visible
- ✅ **No missing events:** All published events are fetched

## 🔍 If Still Missing Images:

1. **Check backend logs:**
   - Verify events are being returned
   - Check if images are attached to events

2. **Check browser console:**
   - Look for any API errors
   - Check if events have `images` array populated

3. **Verify database:**
   - Ensure events have images in `event_images` table
   - Check if images have valid `image_url` values

## 📋 Summary:

**All fetching limits have been increased!**

- Events: Now fetch 20-50 per page (instead of 3-6)
- Gallery images: Now fetch ALL events and their images (no limit)
- Automatic pagination: EventGallery fetches all pages if needed

**Your 25+ gallery images should now all be visible!** ✅
