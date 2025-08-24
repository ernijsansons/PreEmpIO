# 🌐 Custom Domain Setup: preempio.com

## Current Status
Your platform is **updated and deployed** with all the requested features:

### ✅ **Latest Deployment**: https://70b0ae55.preempio.pages.dev
- **Branding**: "Preemptive IO" (updated from "Preempio") ✅
- **Web3 Toggle**: Traditional/Web3 mode switcher ✅  
- **Waitlist Feature**: Join waitlist modal with email capture ✅
- **Ready for**: preempio.com custom domain ✅

---

## 🎯 To Set Up preempio.com

### Option 1: If You Own preempio.com

#### Step 1: Add Custom Domain in Cloudflare Pages
1. Go to [Cloudflare Pages Dashboard](https://dash.cloudflare.com/pages)
2. Select your **preempio** project
3. Go to **Custom domains** tab
4. Click **Set up a custom domain**
5. Add: `preempio.com`
6. Add: `www.preempio.com` (optional)

#### Step 2: Configure DNS
Cloudflare will give you CNAME records to add:
```
Type: CNAME
Name: preempio.com (or @)
Value: preempio.pages.dev

Type: CNAME
Name: www
Value: preempio.pages.dev
```

#### Step 3: Wait for SSL
- SSL certificates will auto-generate (5-15 minutes)
- Your site will be live at https://preempio.com

### Option 2: If You Don't Own preempio.com

#### Alternative Domain Options:
- **preemptive-io.com**
- **preemptiveio.com** 
- **preemptive.io**
- **preempt.io**

Update the domain in:
1. Environment file (`.env.local`)
2. Metadata in `layout.tsx`
3. Redeploy with new domain

---

## 🧪 Test Your Updated Platform

### New Features to Test:

#### 1. **Branding Update**
- Visit: https://70b0ae55.preempio.pages.dev
- Verify header shows "Preemptive IO" ✅

#### 2. **Web3 Toggle**
- Look for Traditional/Web3 toggle in header
- Click to switch between modes
- Toggle should change between gray and purple ✅

#### 3. **Waitlist Feature**  
- Click "Join Waitlist" button in navigation
- Modal should open with email form
- Test email submission (currently simulated) ✅

#### 4. **Responsive Design**
- Test on mobile - toggle may be hidden on small screens
- All features should work across devices ✅

---

## 🔄 Current URLs

### Live Platform URLs:
- **Latest**: https://70b0ae55.preempio.pages.dev ✅
- **Previous**: https://99fd791a.preempio.pages.dev  
- **Canonical**: https://preempio.pages.dev
- **API**: https://preempio-api.ernijs-ansons.workers.dev ✅

### When Custom Domain is Active:
- **Frontend**: https://preempio.com
- **API**: https://preempio-api.ernijs-ansons.workers.dev (unchanged)

---

## 🛠️ Configuration Files Updated

### ✅ Files Modified:
1. **`src/app/layout.tsx`** - Updated metadata to "Preemptive IO"
2. **`src/app/page.tsx`** - Added Web3 toggle, waitlist button, updated branding
3. **`src/components/waitlist/waitlist-modal.tsx`** - New waitlist modal component
4. **`.env.local`** - Updated APP_URL to preempio.com

### 🔧 Environment Variables:
```bash
NEXT_PUBLIC_APP_URL=https://preempio.com  # Ready for custom domain
```

---

## 🚀 Next Steps

### Immediate (Now):
1. **Test the new features** at https://70b0ae55.preempio.pages.dev
2. **Verify branding** shows "Preemptive IO"
3. **Test Web3 toggle** functionality  
4. **Test waitlist modal** opens and works

### Domain Setup (When Ready):
1. **Purchase preempio.com** (if not owned)
2. **Add custom domain** in Cloudflare Pages
3. **Configure DNS** with provided CNAME records
4. **Wait for SSL** certificate generation
5. **Update monitoring** to use new domain

### Optional Enhancements:
- **Connect waitlist to real email service** (Resend API)
- **Add Web3 wallet connection** functionality
- **Implement domain filtering** based on Web3/Traditional mode
- **Add analytics** to track waitlist signups

---

## 🎉 Summary

Your platform now has:
✅ **Correct Branding**: "Preemptive IO"  
✅ **Web3 Toggle**: Traditional ↔ Web3 mode switcher  
✅ **Waitlist Feature**: Email capture modal  
✅ **Custom Domain Ready**: Configured for preempio.com  

**Everything is working and ready for the custom domain setup!**

Test the updated platform at: https://70b0ae55.preempio.pages.dev