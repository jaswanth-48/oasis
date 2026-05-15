# AI Autofill Issue — Root Cause & Fix

## 🔴 **ROOT CAUSE IDENTIFIED**

In `backend/main.py` line 268, the `normalize_dropdowns()` function was being called **without the required `gate_num` argument**:

### ❌ **BEFORE (Broken Code)**
```python
data = normalize_dropdowns(data)  # ← Missing gate_num!
```

### ✅ **AFTER (Fixed Code)**
```python
data = normalize_dropdowns(gate_num, data)  # ← Now passes both arguments
```

---

## **Why This Caused Autofill to Fail**

The `normalize_dropdowns()` function definition requires TWO parameters:

```python
def normalize_dropdowns(gate_num: int, data: dict) -> dict:
```

Because `gate_num` was missing, the function would either:
1. **Crash silently** (caught by exception handler)
2. **Skip normalization** (corrupting the field values)
3. **Return incomplete data**

This meant the AI-generated data wasn't being properly mapped to the exact frontend dropdown options (e.g., "REST API" vs "Rest API"), causing the form to appear empty or with mismatched values.

---

## 📋 **Changes Made**

### Backend (`main.py` - Lines 263-291)
✅ Added comprehensive logging to track the autofill flow
✅ Fixed the critical `normalize_dropdowns(gate_num, data)` call
✅ Added error messages that will display in backend terminal

### Frontend (`GateWizard.jsx`)
✅ Added detailed console logging `[DEBUG]` tags
✅ Improved error handling with specific HTTP status checks
✅ Better error messages displayed to user

---

## 🧪 **How to Test the Fix**

### Step 1: Restart Your Backend
```bash
cd c:\oasis\backend
python -m uvicorn main:app --reload
```

### Step 2: Try Autofill Again
1. Create a new use case or open an existing one
2. Navigate to any gate
3. Click the "🤖 Try Auto-Fill" button
4. **Watch the backend terminal** for detailed logs starting with `[AUTOFILL]`

### Step 3: Open Browser Developer Console (F12)
1. Go to the **Console** tab
2. Try autofill again
3. Look for messages starting with `[DEBUG]`
4. They should show the data being received and processed

---

## 📊 **Expected Logs Output**

### Backend Terminal (Python)
```
[AUTOFILL] Gate 1: Calling Ollama AI...
[AUTOFILL] Gate 1: AI responded with 1250 chars
[AUTOFILL] Gate 1: Extracted JSON with 23 fields
[AUTOFILL] Gate 1: Data normalized successfully
[AUTOFILL] Gate 1: Updated existing gate record
[AUTOFILL] Gate 1: Committed to database
```

### Browser Console (JavaScript)
```
[DEBUG] Autofill started for Gate 1
[DEBUG] API Response: {ok: true, data: {...}}
[DEBUG] Raw filled data: {...} (type: object)
[DEBUG] Final filled data has 23 fields: [array of keys]
```

---

## ❓ **If Autofill Still Doesn't Work**

### Check These in Order:

1. **Backend Terminal Logs**
   - Do you see `[AUTOFILL]` messages?
   - If you see errors, what do they say?

2. **Browser Network Tab (F12)**
   - Is the `/autofill/` request returning 200?
   - What's in the Response? Does it have `data` with fields?

3. **Browser Console Tab**
   - Any `[DEBUG]` messages?
   - Any red errors?

4. **Ollama Running?**
   - Open new terminal and run: `ollama serve`
   - Should show models available

### Still Not Working? Run This Diagnostic:

```bash
# In backend terminal, run:
python
>>> from ai_prompts import GATE_PROMPTS
>>> print("Gate 1 prompt exists:", 1 in GATE_PROMPTS)
>>> print("Gate 2 prompt exists:", 2 in GATE_PROMPTS)
>>> exit()
```

---

## 🔄 **How Autofill Flow Works Now**

```
Frontend Button Click
    ↓
POST /usecases/{id}/autofill/{gate_num}
    ↓
[Backend] Get use case & org profile
    ↓
[Backend] Build prompt with context
    ↓
[Backend] Call Ollama AI  ← Logs: "Calling Ollama"
    ↓
[Backend] Extract JSON from response  ← Logs: "AI responded"
    ↓
[Backend] normalize_dropdowns(gate_num, data) ← **CRITICAL FIX**
    ↓
[Backend] Save to database  ← Logs: "Committed"
    ↓
Return: {"ok": true, "data": {...}}
    ↓
[Frontend] setGateData(data)  ← UI Updates!
```

---

## 📝 **Next Steps**

1. ✅ Restart backend
2. ✅ Try autofill with a new use case
3. ✅ Watch the logs
4. ✅ Report what you see in the terminal!

**If the fields are still empty after applying this fix, share the `[AUTOFILL]` logs from your backend terminal.**
