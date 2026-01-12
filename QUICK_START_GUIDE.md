# Quick Start Guide - Testing New Features

## ✅ Features Enabled - What's Next?

### Step 1: Create or Load a Loan Workspace

**Option A: Load Sample Data (Fastest)**
1. Go to http://localhost:3005
2. Click "⚡ Load Sample Deal Set"
3. This creates a pre-populated loan with sample data

**Option B: Create New Loan**
1. Enter a loan name (e.g., "Test Credit Agreement")
2. Click "Create Deal Workspace"

### Step 2: Upload & Process Documents (If using Option B)

1. **Upload PDF**: Drag & drop a loan agreement PDF
2. **Process**: Click "Generate Digital Deal Twin"
3. Wait for AI extraction to complete

### Step 3: Test Decision Objects

1. Go to **DLR** page (click "DLR" in navigation)
2. Click **"Analysis"** tab
3. Click **"Generate Decisions"** button
4. You'll see 3 decision cards:
   - **Transfer Due Diligence** (with trade-ready score)
   - **Covenant Monitoring** (risk assessment)
   - **Obligation Monitoring** (upcoming deadlines)
5. Review risk levels, blocking issues, and recommended actions

### Step 4: Test Verification Upgrades

1. Still in DLR page, click **"Details"** tab
2. See **Confidence Heatmap** at the top
   - Color-coded confidence levels
   - Items needing review are highlighted
3. Scroll to **AI Evidence Log**
4. Click **"✓ Verify"** buttons on low-confidence items
5. Items with confidence < 90% are auto-flagged

### Step 5: Test Timeline

1. Click **"Timeline"** in navigation (new tab!)
2. View chronological events:
   - Agreement signed date
   - Obligation due dates
   - Decisions needing review
3. Click **"📥 Export JSON"** to download timeline

### Step 6: Test Enhanced Copilot

1. Click the **💬 chat icon** (bottom-right corner)
2. See **suggested questions** at the top
3. Try asking:
   - "What should I do next?"
   - "Show me transferability analysis"
   - "What obligations are due soon?"
4. Notice **action buttons** in AI responses (click to jump to sections)

### Step 7: Test PDF Memos

**Transfer Memo:**
1. Go to **Trade Pack** page
2. Click **"📥 Download Transfer Memo PDF"**
3. PDF includes: trade-ready score, risk items, evidence

**Compliance Snapshot:**
1. Go to **Obligations** page
2. Click **"📥 Compliance Snapshot PDF"**
3. PDF includes: upcoming obligations, covenant status

## 🎯 Complete Testing Workflow

### Full End-to-End Test:

1. **Workspace** → Load Sample Deal Set
2. **DLR** → Analysis tab → Generate Decisions
3. **DLR** → Details tab → View Heatmap → Verify items
4. **Timeline** → View events → Export JSON
5. **Copilot** → Ask questions → Use action buttons
6. **Trade Pack** → Download Transfer Memo PDF
7. **Obligations** → Download Compliance Snapshot PDF

## 🔍 What to Look For

### Decision Objects
- ✅ Trade-ready score (0-100)
- ✅ Risk levels (LOW/MEDIUM/HIGH)
- ✅ Blocking issues list
- ✅ Recommended actions
- ✅ Review status badges

### Verification
- ✅ Confidence heatmap with color coding
- ✅ "Needs Review" warnings
- ✅ Verify buttons on citations
- ✅ Review status updates

### Timeline
- ✅ Chronological event list
- ✅ Event icons and severity
- ✅ Related entities (links to decisions/obligations)
- ✅ Export functionality

### Copilot
- ✅ Context-aware suggestions
- ✅ "What should I do next?" recommendations
- ✅ Action buttons in responses
- ✅ Workflow insights

### Memos
- ✅ Professional PDF formatting
- ✅ Trade-ready assessment
- ✅ Compliance calendar
- ✅ Risk summaries

## 💡 Pro Tips

1. **Start with Sample Data**: Fastest way to see all features
2. **Check Feature Flags**: Verify all are enabled at `/api/features`
3. **Use Copilot**: It suggests what to do next based on context
4. **Export Everything**: Test JSON and PDF exports
5. **Review Confidence**: Low confidence items need human verification

## 🐛 Troubleshooting

**Features not showing?**
- Check feature flags: `curl http://localhost:8005/api/features`
- Refresh browser
- Check browser console for errors

**Decisions not generating?**
- Make sure documents are processed first
- Check DLR has data

**PDFs not downloading?**
- Check backend logs: `docker compose logs api`
- Verify reportlab is installed (should be in Docker)

**Timeline empty?**
- Timeline auto-generates from loan data
- Make sure loan has closing date and obligations

Enjoy testing! 🚀

